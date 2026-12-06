# Runbook triển khai và khôi phục (thiết kế)

Cleanup đề xuất (đã được duyệt ngày 06-12-2026) dùng batch tối đa 100 hàng, transaction ngắn; theo dõi backlog và file deletion đã xác minh. Restore chỉ mở mạng sau khi receipt bao phủ mọi xóa kể từ backup; receipt giữ tới khi backup cuối bị ảnh hưởng hết hạn/đối soát, tối thiểu 8 ngày nếu backup thực sự 7 ngày. Lệnh chạy thật, SQL compatibility và bài diễn tập vẫn NOT_RUN. Xem [ma trận retention](../data/data-and-privacy.md).

Trạng thái: **Accepted** cho quy trình thiết kế ngày 04-12-2026, ADR-014. Chưa tạo host/tài nguyên cloud hay triển khai. Đây là danh sách công việc ở P11, không chứng minh lệnh tương ứng đã tồn tại trong repo.

## Trách nhiệm, topology và cấu hình

Một chủ dự án vận hành môi trường portfolio. Cùng artifact chạy vai trò API, worker hoặc kết hợp; Docker Compose cục bộ trước, có thể thêm một VM được kiểm soát về sau. Phát hành công khai/tài khoản cloud/nhà cung cấp/khu vực/chi phí tháng chờ chủ dự án chọn. Hai replica API dùng chung PostgreSQL/PostGIS và hai vai trò Redis limiter/cache; worker có pool/tài nguyên riêng có ngưỡng. Cùng một VM là một điểm lỗi, không phải HA. Chưa thêm Kubernetes/service mesh/Terraform tới khi nhu cầu dựng lại/drift/workload có thật.

Các giao diện ứng dụng: REST v1 công khai qua TLS reverse proxy; Actuator/Prometheus scrape riêng tư; vai trò operator cho nhập liệu; không mở cổng SQL/Redis/quản trị công khai. Cấu hình API gồm URL/credential DB, khóa JWT/kid/issuer/audience, khóa HMAC, Origin frontend chính xác, CIDR proxy đáng tin, cờ môi trường nguồn, profile trường/cap/key provider và pool/deadline có ngưỡng. Worker thêm thư mục artifact allowlist và pool DB riêng. Secret lấy từ kho/file host theo quyền tối thiểu; cấu hình ví dụ chỉ có placeholder. Không lộ secret qua dump env, trang health/lỗi hoặc log CI. Model dữ liệu/migration ở [LLD DB](../architecture/lld/08-database-design.md).

```mermaid
sequenceDiagram
    participant O as Chủ dự án/người phát hành
    participant M as Một migration runner
    participant DB as PostgreSQL
    participant A as Các API replica
    participant W as Worker
    O->>O: kiểm tra artifact/config/backup/cổng
    O->>M: chạy migration schema tương thích một lần
    M->>DB: Flyway validate/migrate
    M-->>O: schema sẵn sàng hoặc dừng
    O->>A: thay một instance; readiness và smoke
    O->>W: thay worker sau khi schema tương thích
    O->>O: quan sát lỗi/độ trễ/job và ghi bằng chứng
```

## Quy trình triển khai và cổng GO

1. Kiểm tra commit ứng viên, ADR đã review, image/BOM/digest pin cố định, test tích hợp/bảo mật/hợp đồng và cổng nguồn/pháp lý cho mode đã chọn. Demo SYNTHETIC cục bộ không cần billing provider thật; cờ Google thật mặc định OFF.
2. Build image tái lập được, chạy non-root, scan dependency/container, giới hạn CPU/RAM/heap, filesystem chỉ đọc trừ temp/artifact và health check. Xác minh proxy bỏ header forwarded giả và không retry route trả phí.
3. Kiểm tra config/secret mà không in giá trị. Tạo backup mã hóa và xác nhận gần đây đã diễn tập restore; ghi schema/config/app version dự kiến và artifact rollback.
4. Một runner Flyway kiểm checksum rồi áp dụng thay đổi tương thích; API replica chờ. Lỗi thì dừng rollout; kiểm tra chỉ mục nontransactional tạo dở, không `repair` checksum mù. Không đảo DB migration bằng cách xóa file migration.
5. Thay một API, kiểm readiness/schema và smoke HTTP gồm auth/search/favorites/deletion trên tài khoản/dataset test cô lập; sau đó thay API thứ hai. Không smoke trả phí live nếu chưa được phép tường minh. Thay worker khi claim tạm dừng, chờ 20 giây, rồi tiếp tục; lease khôi phục việc còn lại.
6. Quan sát 10 phút lỗi/p95/pool/queue/limiter; ghi cờ nguồn/schema/app version. Nếu ngưỡng/bất biến lỗi và binary cũ hỗ trợ schema mới thì rollback binary. Với schema không tương thích, sửa tiến về trước hoặc restore cô lập theo đánh đổi mất dữ liệu được chủ dự án duyệt, không rollback phá dữ liệu tự động.

Kế hoạch CI/CD: PR chạy build/unit/kiến trúc/tài liệu + tích hợp + scan secret/dependency; merge tạo image có chữ ký/digest; triển khai staging với quyền tối thiểu/secret theo môi trường, smoke rồi review. Public deploy là hành động riêng về sau. Repo hiện chưa có CI runtime nên không thể đặt badge build xanh trung thực.

## Cẩm nang xử lý lỗi

| Triệu chứng | Hành động ngay | Khôi phục / kiểm tra |
|---|---|---|
| Google 429/5xx/timeout | Tắt provider nếu cần; xác nhận một lần thử và bulkhead/circuit | Giữ owned/auth chạy; kiểm quota/ngân sách trước khi mở; không tạo bão tải live |
| Limiter Redis hỏng/OOM | Xác nhận admission nhạy chi phí đóng; giữ đường logout/delete khẩn cấp cục bộ | Khôi phục capacity/TTL/ACL; ngân sách DB vẫn còn; không chuyển sang unlimited |
| Cache Redis hỏng/eviction | Giữ fallback DB có ngưỡng, giảm admission đọc nếu DB áp lực | Làm ấm qua traffic người dùng với single-flight/jitter; kiểm cổng metadata nguồn |
| Cạn pool DB/khóa | Giảm worker, xem giao dịch dài/chủ khóa | Chỉ hủy công việc runaway đã xác định khi chủ dự án có quyền; xem query/thứ tự khóa |
| Worker crash/lease cũ | Dừng claim mới gây vấn đề, xem mã lỗi an toàn/checkpoint | Lease nhận lại; không tự đánh dấu COMPLETED hoặc xóa checkpoint; retry endpoint có ngưỡng khi đủ điều kiện |
| Nguồn bị rút/hết hạn | Chặn nguồn/công bố; lượt đọc cache mới đã bị DB chặn | Xóa dữ liệu theo quyền, kiểm ghi công/lưu giữ, cần duyệt mới trước khi bật |
| Migration lỗi | Dừng rollout, giữ log/backup | Xem giao dịch/drift schema; migration tiến tương thích/kế hoạch rollback |
| Secret bị lộ | Tắt credential/provider bị ảnh hưởng, xoay khóa và thu hồi phiên tùy trường hợp | Kiểm toán dùng qua log đã làm sạch, triển khai secret mới, xác nhận token cũ vô hiệu |

## Backup, restore và đối chiếu xóa

Đề xuất backup PostgreSQL mã hóa hằng ngày giữ 7 ngày; backup artifact/bằng chứng nguồn riêng với checksum/quyền. Backup PostgreSQL gồm yêu cầu schema/extension PostGIS; giữ version/digest và xác nhận đích restore tải được extension. Mục tiêu demo private ban đầu RPO≤24 giờ, RTO≤2 giờ chỉ là ngưỡng cần đo khi diễn tập, không bảo đảm dịch vụ. Dữ liệu/lưu lượng công khai có thể cần WAL/PITR hoặc managed DB; đánh giá lại trước khi hứa RPO thấp.

Restore trong môi trường cô lập; xác minh hash/giải mã/phiên bản extension, khôi phục schema/dữ liệu và chạy Flyway validate. Lấy biên nhận xóa mới nhất bao phủ mọi lần xóa từ thời điểm backup ở DB có thẩm quyền còn sống hoặc bản export đã xác minh; dọn qua module sở hữu, tách metadata định danh trong job và thu hồi phiên khôi phục. Nếu sau mất toàn bộ không rõ phạm vi xóa gần đây, không mở công khai. Đây là giới hạn minh bạch của topology backup đơn giản. Kiểm con trỏ dataset active/hạn quyền, bộ đếm job/checkpoint chính xác, không cho RUNNING cũ chạy tiếp (reaper xử lý lease), bộ đếm ngân sách provider không chi quá: tắt Google đến khi đối chiếu reservation với bộ đếm mới nhất/báo cáo provider có thẩm quyền, không reset cap như chưa chi.

Đo thời gian restore/đối chiếu/smoke, ghi khoảng dữ liệu mất và trạng thái nguồn/job. Diễn tập hằng tháng gồm user đã xóa vẫn vắng, nguồn bị rút vẫn chặn, claim job trùng an toàn, cache rỗng được điền lại, giới hạn trên hai instance và migration. Chỉ có backup chưa qua cổng khôi phục. Theo dõi tuổi backup/đĩa trống/tuổi lần diễn tập.

## Nghiệm thu và giới hạn

T-OPS-01: tái lập từ checkout sạch, migration một runner, binary rollback tương thích, restore/RPO/RTO, đối chiếu xóa/ngân sách, hai API+worker phối hợp và restart êm. T-SEC-01: TLS/secret/quản trị riêng tư/non-root/proxy/ACL. Ghi chi phí cloud/lưu trữ/traffic thật và giả định; không gắn nhãn “production-ready” chỉ vì có runbook. Chủ dự án chỉ duyệt đánh đổi vận hành sau khi có bằng chứng để review.
