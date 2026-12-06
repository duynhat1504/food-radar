# LLD 14 — Nhập dữ liệu bền vững và worker nền

Trạng thái: **Accepted v1** ngày 04-12-2026, ADR-013. Trách nhiệm: nhận lệnh nhập được phép, khôi phục công việc và công bố snapshot hợp pháp hoàn chỉnh. Search vẫn đồng bộ. Interface: `ImportService.create/poll/retry`, `ArtifactResolver`, `JobClaimer`, `ChunkProcessor`, catalog.contract.CatalogWriter, ImportPersonalDataRemoval. Worker là một vai trò trong cùng artifact.

## Đầu vào/đầu ra, phân quyền và model

Giới hạn 50.000 dòng là của **functional import**; benchmark 100.000/1.000.000 địa điểm dùng seeder chỉ trong môi trường benchmark cô lập với constraints/provenance/version hợp lệ, không qua endpoint này. Thông lượng seeder và worker phải đo/tường thuật riêng.

POST `/api/v1/import-jobs` nhận datasetId, artifactId, expectedSha256 và Idempotency-Key bắt buộc (16..128 ký tự). Cần vai trò OPERATOR kiểm tra từ DB và quyền sở hữu artifact. Nguồn được review sẵn qua cấu hình/sổ của chủ dự án; API không cho nộp giấy phép mới đã duyệt hoặc URL/path tùy ý. Artifact được đăng ký qua lệnh staging operator có kiểm soát (task P3.01), byte/hash/storage key bất biến, có hạn, kích thước≤100 MiB, chỉ NDJSON_V1, tối đa 50.000 dòng, mỗi dòng≤16 KiB. Worker tìm storage root allowlist theo key đã đăng ký, cấm symlink/đi xuyên thư mục và xác minh hash/kích thước trước xử lý; không lấy mạng, archive, giải nén, executable hay macro spreadsheet. Không có bề mặt SSRF; nhập qua URL về sau cần threat model riêng.

Khi tạo, xác thực operator rồi kiểm tra artifact/dataset/quyền nguồn/môi trường/hạn, ghi digest request và một phiên bản dataset STAGING cùng job PENDING trong một giao dịch, trả 202 Location và biểu diễn job sau commit. Unique(operator,idempotencyKey): cùng command chuẩn trả resource hiện có (202 kể cả đã kết thúc); digest khác trả 409 IDEMPOTENCY_CONFLICT. Mỗi dataset một job non-terminal; toàn hệ thống có tối đa 100 job `PENDING+RUNNING+RETRYING`; xung đột dataset trả 409 DATASET_IMPORT_IN_PROGRESS, đầy trả 503 IMPORT_QUEUE_FULL. Idempotency lưu cùng job 30 ngày; client không tái dùng key sau hạn. GET/retry chỉ cho creator; operator khác 404, người không phải operator 403; chủ dự án có quy trình phục hồi offline có kiểm toán, không có endpoint công khai xem mọi job.

Admission nguyên tử: chọn advisory lock giao dịch PostgreSQL cố định `pg_advisory_xact_lock(1179798084,1)` cho **mọi transition tăng số job non-terminal** (create và FAILED→RETRYING); không dùng session lock. Giao dịch `READ COMMITTED`; sau khi lấy lock, một câu lệnh mới đếm `state IN ('PENDING','RUNNING','RETRYING')`, từ chối nếu đã có 100. Giữ lock qua insert/update và commit, không giữ khi parse artifact hoặc I/O ngoài DB. Thứ tự khóa: admission → user nếu cần → dataset → artifact → job; đường retry đọc dataset_id không khóa trước, sau đó khóa dataset rồi job và kiểm tra lại state/quyền. Gọi create với Idempotency-Key cũ được tra cứu trước admission và kiểm tra lại dưới lock; payload trùng trả 202 kể cả queue đầy hoặc job đã terminal, payload khác trả 409. Nếu lock timeout/DB lỗi, trả 503; không trả 202 trước commit.

Advisory lock + đếm được chọn vì tải nhập thấp và không cần bảng counter phải đối soát. Hàng capacity riêng với `SELECT FOR UPDATE` cũng đúng nhưng thêm state; `SERIALIZABLE` cần retry xung đột; reservation slots thêm vòng đời giải phóng. PENDING→RUNNING, RUNNING→RETRYING/COMPLETED/FAILED và reaper không tăng tổng non-terminal nên chỉ khóa job/dataset cần thiết, không chờ admission. FAILED→RETRYING lấy admission trước dataset/job; terminal giải phóng chỗ ngay khi commit. Rollback không chiếm chỗ, restart không đặt lại trạng thái vì đếm từ DB. Account deletion khóa user rồi tách định danh job, không lấy admission; worker publication khóa dataset rồi job, cleanup khóa dataset rồi job; không đường nào giữ job rồi chờ admission. Transaction ghi khác phải theo cùng thứ tự hoặc được kiểm tra deadlock bằng test hai connection. Partial unique index vẫn bảo vệ một job non-terminal/dataset.

Biểu diễn job gồm id/state, processed/accepted/rejected/duplicates, attempt/maxAttempts, thời điểm tạo/cập nhật, datasetVersion, failureCode/retryable an toàn; không có hàng thô, tên file, credential hay văn bản giấy phép. Poll tối thiểu mỗi 2 giây theo Retry-After 2; không webhook/thông báo. HTTP 202 thành công **không** có nghĩa nhập thành công.

## State machine và lịch chạy

```mermaid
stateDiagram-v2
    [*] --> PENDING
    PENDING --> RUNNING: claim đã commit
    RUNNING --> RETRYING: lỗi tạm thời hoặc lease hết hạn
    RETRYING --> RUNNING: đến lịch claim
    RUNNING --> COMPLETED: giao dịch công bố đã commit
    RUNNING --> FAILED: validation sai hoặc hết lần thử
    RETRYING --> FAILED: hết lần thử
    FAILED --> RETRYING: retry tường minh, có quyền, job retryable
    COMPLETED --> [*]
```

Không có trạng thái/API CANCELLED trong phạm vi đã chọn. Rút quyền nguồn ngăn công bố; dừng worker chỉ tạm dừng công việc bền vững. Tự động tối đa 5 lần thử (tăng khi claim); trễ exponential `min(300s,5s*2^(attempt-1))` với full jitter. Lỗi validation/schema/giấy phép/hash/phiên bản chuẩn hóa lạ kết thúc ngay; lỗi DB/storage tạm thời được retry. Chỉ retry FAILED khi retryable=true, artifact còn và không đổi, nguồn còn được phép, không có bản công bố mới hơn; POST retry đặt attempt=0, tăng retry_requests (tối đa 3), xóa lỗi rồi chuyển RETRYING. Gọi retry lặp khi đang PENDING/RETRYING/RUNNING trả 202 job hiện tại mà không reset; COMPLETED hoặc FAILED không retryable trả 409. Các lần retry đồng thời được khóa job tuần tự hóa. Đây là chuyển trạng thái idempotent, không phải lần nhập thứ hai.

## Claim, lease và fencing

```sql
WITH next AS (
 SELECT id FROM import_jobs
 WHERE state IN ('PENDING','RETRYING') AND next_attempt_at<=clock_timestamp() AND attempt<5
 ORDER BY next_attempt_at,created_at,id
 FOR UPDATE SKIP LOCKED LIMIT 1
)
UPDATE import_jobs j SET state='RUNNING',lease_owner=:worker,
 lease_generation=lease_generation+1,lease_until=clock_timestamp()+interval '30 seconds',
 attempt=attempt+1,updated_at=clock_timestamp()
FROM next WHERE j.id=next.id RETURNING j.*;
```

Giao dịch claim commit trước khi parse file. Heartbeat mỗi 10 giây gia hạn lease 30 giây chỉ khi owner/generation khớp và RUNNING chưa hết hạn. Reaper khóa hàng RUNNING hết hạn, xóa lease, chuyển RETRYING (hoặc FAILED khi hết lượt), đặt backoff. Reclaim/heartbeat cạnh tranh dùng đồng hồ/khóa hàng DB, không tin đồng hồ ứng dụng. Mỗi chunk/lần công bố cuối bắt đầu bằng khóa job và kiểm tra owner/generation/lease chưa hết; cập nhật trạng thái/checkpoint cuối cũng kiểm tra lease còn hiệu lực bằng `clock_timestamp`. Mất/hết lease thì rollback toàn chunk. Worker cũ không được tiếp tục ghi catalog sau khi fencing thất bại. Không giữ khóa claim khi parse file bên ngoài.

## Thuật toán chunk và công bố

Chuẩn hóa/kiểm tra hàng ngoài giao dịch, mỗi chunk 250 dòng, mục tiêu bộ nhớ buffer parser≤32 MiB. Khóa tự nhiên (datasetId,externalId) cho placeId ổn định. Lần xuất hiện đầu trong snapshot xác định hash hàng chuẩn; bản trùng giống hệt được đếm duplicate; bản trùng mâu thuẫn bị từ chối, không last-write-wins. Retry chunk đã commit tiếp tục tại checkpoint_line; bộ đếm không tăng riêng khỏi dữ liệu. Chunk hợp lệ một phần vẫn ẩn trong STAGING; nếu có bản ghi bị từ chối thì toàn snapshot FAILED khi hoàn tất. Chẩn đoán giữ số dòng/mã lỗi và ít ví dụ đã bỏ PII, không trả hàng thô trong job response.

Trong một giao dịch chunk: khóa dataset → fencing job → catalog contract tìm ID/ghi địa điểm/danh mục/giờ/provenance → cập nhật bộ đếm/checkpoint → kiểm tra fencing lại → commit. INSERT ON CONFLICT bảo vệ định danh ổn định; hash hàng staging hiện có khác là lỗi validation, không tự ghi đè. Crash trước commit phát lại chunk; crash sau commit tiếp tục sau checkpoint. Đầu vào bất biến và checksum đã xác minh làm checkpoint theo dòng có ý nghĩa. Byte offset là tối ưu tương lai với ranh giới encoding an toàn.

Giao dịch cuối: đọc ID nguồn/dataset không khóa → khóa nguồn → dataset → job; kiểm tra lại fencing, quyền nguồn/môi trường/hạn, không hàng bị từ chối, bộ đếm+hash+chuẩn hóa, `base_version_id` dự kiến còn bằng `active_version_id`. Cho bản cũ RETIRED và ghi `retired_at`; đặt bản mới ACTIVE/published_at; cập nhật con trỏ dataset; đánh dấu job COMPLETED và xóa lease. Dùng cùng transaction manager qua CatalogWriter, không SQL xuyên module. Một commit. `base_version_id` ngăn snapshot cũ đến muộn ghi đè bản mới; nếu đổi thì FAILED STALE_DATASET_VERSION, phải gửi lệnh nhập mới. Key cache chứa version nên không cần event invalidation tin cậy. Lỗi trước commit giữ catalog cũ active. Mặc định từ chối snapshot rỗng để tránh xóa toàn bộ do nhầm; nhập để xóa trong tương lai cần hợp đồng riêng đã review.

```mermaid
sequenceDiagram
    participant W as Worker
    participant J as Job repository
    participant A as Artifact reader
    participant C as Catalog contract
    W->>J: claim, commit thế hệ lease G
    W->>A: xác minh đầu vào bất biến và parse chunk
    W->>J: khóa/fence G
    W->>C: ghi chunk chuẩn hóa vào staging trong cùng giao dịch
    W->>J: checkpoint/bộ đếm/fence, commit
    W->>J: giao dịch cuối và fence
    W->>C: xác minh nguồn và kích hoạt version nguyên tử
    W->>J: COMPLETED trong cùng giao dịch
```

## Tranh chấp, backpressure và lỗi

Ban đầu 2 worker, pool DB 4, poll mỗi 1 giây có jitter, executor hữu hạn và không có hàng đợi async vô hạn. Unique index inflight theo dataset; dataset khác có thể chạy đồng thời. Mục tiêu mỗi giao dịch<1 giây, statement 2 giây/khóa 250 ms; job parse tối đa 30 phút rồi chuyển lỗi kết thúc có thể retry. Tắt êm ngừng claim, đợi tối đa 20 giây cho chunk có ngưỡng hiện tại, sau đó phục hồi bằng lease. Process worker riêng dùng cùng contract/schema, không REST giữa module.

DB lỗi: ngừng claim và backoff, không báo thành công best effort. Redis lỗi: import đã được phép đang chạy vẫn tiếp tục (công bố cần DB/nguồn); admission mới đóng. Worker crash: phục hồi qua checkpoint+lease. Hàng độc/schema không hỗ trợ: lỗi kết thúc, xem chẩn đoán đã làm sạch; không retry vô hạn. Artifact mất: ARTIFACT_UNAVAILABLE kết thúc, artifact bất biến mới cần command mới. Mất HTTP response hoàn tất: poll thấy trạng thái đã commit. Không tuyên bố exactly-once; thực thi ít nhất một lần với trạng thái idempotent trong giao dịch.

Hiện chưa có broker/outbox. Khi thực sự phải công bố ra ngoài, thêm domain write+outbox cùng giao dịch, publisher có lease, retry/backoff/dead-letter review, schema version/eventId và dedupe theo consumer cùng side effect trong giao dịch DB. Gửi rồi crash trước khi đánh dấu tạo trùng; consumer phải chịu được. Broker lỗi giữ backlog. Poison deserialization ngừng retry khi hết ngân sách và cần xem/sửa/redrive có kiểm toán. Không phần nào trong mục này được nhận là đã triển khai.

## Kiểm thử và nghiệm thu

Nếu `expires_at` hoặc quyền nguồn hết hạn khi job còn non-terminal, worker phải fence/chuyển FAILED có kiểu trước khi purge file; cleanup không xóa artifact đang được job hoạt động đọc. Retry FAILED sau hạn trả 409, không đặt lại hạn bằng retry.

Cleanup theo [ma trận retention](../../data/data-and-privacy.md): `expires_at` của artifact là hạn quyền retry tuyệt đối; sau hạn/7 ngày từ terminal, FAILED không còn retryable, file được xóa xác minh rồi mới ghi `file_deleted_at`. Job metadata giữ 30 ngày sau terminal cuối, artifact metadata giữ đến khi mọi job tham chiếu bị purge; staging/failed payload dọn sau khi job terminal và không lease, version metadata tối thiểu giữ tới khi FK job/base được nhả. Worker không đụng version ACTIVE. Đường claim/chunk dùng dataset → job khi cần cả hai; publication dùng source → dataset → job; cleanup dùng cùng thứ tự; retry tăng queue phải lấy admission trước. File I/O nằm ngoài DB transaction; crash giữa delete và xác nhận được chạy lại. Test dự kiến thêm 101 create đồng thời chỉ 100 thành công, retry FAILED lúc queue đầy, idempotent replay khi đầy, crash admission rollback, cleanup/retry và cleanup/publication race, FK RESTRICT và file mất giữa chừng. Các test này chưa chạy.

T-JOB-01 tạo job khi không có worker/restart, quyền sở hữu/xung đột idempotency/ngưỡng queue. T-JOB-02 hai claimer đồng thời, worker cũ sau lease hết, race heartbeat/reaper và shutdown êm. T-JOB-03 crash trước/sau commit chunk và công bố cuối; khẳng định phiên bản active không đổi tới khi hoàn tất, bộ đếm đúng, ID ổn định. T-JOB-04 retry lỗi tạm thời/hết lần/redrive tay/base version cũ/rút quyền nguồn/Redis outage. T-DATA-01 bản ghi sai/độc/quá lớn/archive/path/hash/trùng; tất cả không công bố khi sai. Dùng barrier/latch, đồng hồ tiêm vào và hook lỗi với session PostgreSQL thật; Awaitility có deadline, không Thread.sleep tùy ý. Bằng chứng gồm trạng thái DB cuối và bộ đếm lịch sử job, không chỉ log.
