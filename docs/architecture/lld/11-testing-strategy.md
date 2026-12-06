# LLD 11 — Chiến lược kiểm thử và danh mục nghiệm thu

Trạng thái: **Accepted v1** ngày 04-12-2026. Các test dưới đây là yêu cầu triển khai, chưa phải kết quả đã chạy. Bằng chứng tĩnh hiện có ở [Phase 0](../../operations/phase0-validation.md); [ma trận truy vết](../../requirements/requirements-traceability-matrix.md) nối yêu cầu với danh mục này.

## Trách nhiệm, dữ liệu test và các tầng

JUnit kiểm tra chính sách/ranker thuần với đồng hồ cố định; Mockito chỉ mô phỏng cộng tác ngoài khi hành vi không phải ngữ nghĩa DB. Modulith/ArchUnit kiểm tra quy tắc package cùng fixture sai có chủ ý. PostGIS/Redis Testcontainers dùng cùng nhánh phiên bản/extension đã pin như triển khai. WireMock trả fixture do dự án tự tạo theo dạng provider, không sao chép nội dung Google. Test HTTP tích hợp chạy ứng dụng Spring thật, kiểm tra OpenAPI và chuỗi filter bảo mật. Demo xuyên suốt: HTTP→DB/job→search→favorite→delete. Test broker là N/A vì không chọn broker, không tự ghi PASS khi không có test.

Dùng barrier/latch, connection DB riêng và hook lỗi xác định để mở cửa sổ race; Awaitility có deadline cho tiến độ worker, không sleep tùy ý. Kiểm tra hàng/constraint/thế hệ lease/bộ đếm/phản hồi và số cuộc gọi ra ngoài cuối cùng, không chỉ invocation mock. Seed ID/cấu hình/thời điểm synthetic xác định; dọn schema/container cô lập từng suite. Điểm tiêm nguồn/admission/đồng hồ phục vụ test không được lộ qua HTTP production công khai.

## Danh mục tình huống

**Cấp và phase thực thi:** T-API-01 chỉ là static docs ở đợt này. P0 technical spike kiểm chứng toolchain/extension/Flyway DDL trên DB thử và behavior mapper Jackson 400/422 ở mẫu tối thiểu; chưa phải PASS của T-DB-01/T-API-02 toàn bộ. T-ARCH-01/T-DB-01/T-GEO-01 bắt đầu khi có ứng dụng ở P1; T-AUTH/PREF/FAV/DELETE ở P2; T-DATA/JOB ở P3/P8; T-REDIS/COST ở P6; T-GOOGLE ở P7; T-PERF ở P10; T-OPS ở P11. Mọi assertion runtime hiện **NOT_RUN** và được chuyển phase, dù cột rủi ro bên dưới ghi P0. Không tạo phụ thuộc P0→ứng dụng chưa tồn tại.

Mở rộng case bắt buộc: T-API-02 bao gồm malformed, duplicate/unknown key, sai type/null/range 400, known nhưng sai source 422, cả hai lỗi ưu tiên 400, credential sai 401, source disable 503 và empty 200; xác nhận 0 provider call/reservation cho từ chối. T-JOB-01/04 gồm 101 create đồng thời, retry FAILED khi queue đầy, replay idempotent khi đầy, rollback và restart. T-DATA-02/JOB-04 gồm cleanup/retry/publication race, FK RESTRICT, xóa file crash, request REPEATABLE READ/cache loader, quyền nguồn rút ngay và receipt restore. T-RANK-03/GEO-02 gồm taxonomy mismatch và requestTime so visitTime, hạn rating/giá, lịch qua đêm/ngoại lệ/DST. Seeder benchmark không chứng minh worker throughput.

| Test ID | Tầng | Tình huống | Kết quả mong đợi | Rủi ro |
|---|---|---|---|---|
| T-API-01 | Tĩnh/hợp đồng | Ref/ví dụ/status/danh mục operation và link OpenAPI | Schema hợp lệ, 17 operation duy nhất; không suy ra runtime | P0 |
| T-API-02 | HTTP tích hợp | Request sai so với nguồn không tương thích, auth tùy chọn, rò trường nguồn | Đúng 400/422/401, không gọi trả phí trước admission hợp lệ | P0 |
| T-ARCH-01 | Kiến trúc | Chu trình/import nội bộ cố ý sai và review SQL xuyên module | Modulith/ArchUnit thất bại với fixture sai, đồ thị hợp lệ đạt | P0 |
| T-DB-01 | PostGIS tích hợp | Migration rỗng/nâng cấp, CHECK/FK/unique, projection | DDL chạy được, không ghi bảng module khác, số query có ngưỡng | P0 |
| T-AUTH-01 | Bảo mật/HTTP/DB | Mật khẩu/JWT/vai trò/race đăng ký/phiên login | Chính sách được áp dụng, không leo quyền, chỉ một tài khoản unique | P0 |
| T-AUTH-02 | Tranh chấp | Refresh đôi/replay/logout/delete/lỗi commit | Một lần xoay rồi family thu hồi vẫn tồn tại sau 401; không token mồ côi | P0 |
| T-PREF-01 | Tranh chấp/HTTP | Hai PUT cùng ETag, header thiếu/sai, đọc riêng tư | Một 200/một 412; thiếu trả 428; không mất cập nhật/rò user | P0 |
| T-FAV-01 | DB/HTTP | Tham chiếu trùng/khác user, sửa cursor, hòa thời điểm, ngưỡng, race phân trang | Unique 201/409, khác user 404, trang có ngưỡng, 0 cuộc gọi provider | P0 |
| T-DELETE-01 | Tranh chấp/khôi phục | Tiêm lỗi từng module dọn; mutation đồng thời | Toàn bộ rollback hoặc toàn bộ hàng cá nhân DB chính bị xóa; 204 chỉ sau commit | P0 |
| T-GEO-01 | PostGIS tích hợp | Ranh giới bán kính, thứ tự lon/lat, mét, kinh tuyến ngày/cực | Predicate chính xác trước làm tròn; nêu khác biệt Haversine | P0 |
| T-GEO-02 | Văn bản/dữ liệu tích hợp | Dấu/alias/lỗi gõ/múi giờ/dữ kiện chưa biết tiếng Việt | Corpus độc lập khớp dự kiến; không biết không vượt điều kiện cứng | P1 |
| T-GEO-03 | Oracle truy hồi | 5000/5001 ứng viên, đối thủ xa nhưng phù hợp | Top-K đầy đủ hoặc 422 tường minh, không mất quán vì cắt nearest-N | P0 |
| T-RANK-01 | Unit/property | Giới hạn, khoảng cách đơn điệu, Bayes, thiếu dữ kiện, NaN, hòa | Điểm/thứ tự hợp lệ, fixture có phiên bản | P1 |
| T-RANK-02 | Unit/HTTP | Khách và preferences rỗng, lý do đã biết/thiếu | Cold start tường minh, 100% lý do khớp dữ kiện | P1 |
| T-RANK-03 | Tính xác định | Lặp cùng snapshot/ngữ cảnh/cấu hình/thời điểm | Thứ tự/điểm giống nhau, chỉ làm tròn phản hồi | P1 |
| T-EVAL-01 | Đánh giá offline | Nhãn mù độc lập, baseline/ablation/độ nhạy | Metric tập giữ lại/độ bao phủ/giới hạn chưa chấm; không bịa chất lượng | P1 |
| T-DATA-01 | Bảo mật/dữ liệu | Quyền/môi trường/trường/artifact sai/cổng nguồn | Không public synthetic hoặc catalog Google; file không an toàn bị từ chối | P0 |
| T-DATA-02 | DB tích hợp | Kích hoạt/rút quyền nguyên tử/ánh xạ cache phiên bản | Không lộ snapshot một phần; lượt đọc mới chặn nguồn đã rút | P0 |
| T-JOB-01 | HTTP/DB | Không có worker, key/body trùng hoặc xung đột, poll riêng tư | 202 đã commit sống sau restart; cùng job; khác user 404 | P0 |
| T-JOB-02 | Tranh chấp | Hai claimer, lease hết hạn, worker cũ, shutdown | Writer cũ bị fencing, nhận lại≤45 giây trong môi trường quy định | P0 |
| T-JOB-03 | Crash/khôi phục | Trước/sau commit chunk và công bố | Checkpoint/bộ đếm chính xác, một snapshot active | P0 |
| T-JOB-04 | Lỗi/retry | Poison/tạm thời/hết số lần/thử tay/nguồn cũ | Chuyển trạng thái có ngưỡng, lỗi an toàn, không retry vô tận | P0 |
| T-REDIS-01 | Tranh chấp Redis/DB | TTL/cache hit/miss/reader cũ điền lại khi công bố | Cô lập phiên bản và kiểm tra nguồn có thẩm quyền | P0 |
| T-REDIS-02 | Nhiều instance | Bucket chung, đồng hồ/reset/giả IP proxy | Tổng admission≤giới hạn bucket, Retry-After hợp lệ | P0 |
| T-REDIS-03 | Lỗi/tải | Stampede/outage/OOM/key nóng/restart | Fallback DB có ngưỡng, không admission vô hạn | P0 |
| T-REDIS-04 | Bảo mật | ACL/cô lập riêng tư/nguồn và nội dung cấm | Không rò Google/token/cache riêng tư | P0 |
| T-COST-01 | Tranh chấp DB/Redis | Cap ngày/tháng, reset, crash sau reserve | Số lần gọi ra≤reservation bền vững≤cap | P0 |
| T-GOOGLE-01 | WireMock/HTTP | Ánh xạ/trường/thứ tự/rỗng/lỗi/không retry | 0 lần với request sai hoặc 1 lần đã admission, ghi công/status đúng | P0 |
| T-RELIABLE-01 | Tiêm lỗi | Bão provider trong lúc owned/auth chạy | Deadline/pool có ngưỡng, không gây outage toàn hệ thống | P0 |
| T-SEC-01 | Bảo mật tích hợp | BOLA/CSRF/Origin/mass assignment/SSRF/log | Thao tác trái quyền thất bại; không lộ secret/PII | P0 |
| T-OBS-01 | Telemetry/lỗi | Thu log/span/metric và cảnh báo | Nhãn hữu hạn/che dữ liệu/tương quan/khôi phục có hành động | P0 |
| T-PERF-01 | SQL/tải | Baseline không gian/chỉ mục/phương án tính điểm | EXPLAIN và tính đúng trước/sau tái lập được | P1 |
| T-PERF-02 | Redis/tải | So cache OFF/ON khi nóng/lạnh/lệch | Metric DB/độ trễ/RAM/độ cũ, không mặc định cache có lợi | P1 |
| T-PERF-03 | Lỗi/tải | Cô lập provider trước/sau bảo vệ | Không tăng số lần thử vì retry; lượng hóa tác động lên request khác | P1 |
| T-PERF-04 | Async/tải | Baseline sync có kiểm soát so với chunk bền vững/khôi phục | Tách 202 khỏi thông lượng; không đếm trùng/lộ dữ liệu dở | P1 |
| T-OPS-01 | Triển khai/khôi phục | Checkout sạch, migration, backup restore, replica | RPO/RTO đo được, đối chiếu xóa, không mở auth cũ | P0 |

## Các tầng CI và xử lý lỗi

PR phản hồi nhanh: kiểm tra Python spec/tài liệu, Java compile/unit/kiến trúc; tiếp theo là job PostgreSQL/PostGIS/Redis/HTTP/WireMock tích hợp cô lập. Scan secret/dependency/container và cổng review dependency có chính sách mức độ đã duyệt; lỗi critical/high khai thác được chặn phát hành. Rà soát mọi thay đổi schema/API cùng test, kể cả thay đổi hợp đồng trước khi có client. CI mới là kế hoạch tới khi có source; chưa đặt badge runtime xanh.

Smoke hiệu năng ban đêm/thủ công có kiểm soát: k6 tải thấp với stub và môi trường được ghi. Stress/soak/dataset 1 triệu/khôi phục đầy đủ trên môi trường chuyên dụng đã được phép và commit ứng viên, không chạy mọi PR. Không load test Google thật. Smoke live có giới hạn là cổng riêng do operator cho phép với bằng chứng đã che. Tính đúng synthetic không chứng minh relevance; người chấm tập giữ lại độc lập với triển khai điểm.

Mỗi bản ghi test có yêu cầu, operation/quy tắc, fixture/seed, cấu hình/commit, lệnh, quan sát và pass/fail. Thiếu Docker/runtime/dependency nghĩa là NOT_RUN, không phải đạt hoặc bỏ qua nhưng vẫn thành công. Lỗi giữ artifact tối thiểu đã khử nhạy cảm và cách tái lập xác định. Nghiệm thu cần mọi bất biến P0 áp dụng đều đạt; metric P1 có thể phải điều chỉnh phạm vi nhưng không báo đã đạt khi thiếu bằng chứng. Tỷ lệ coverage hoặc số test đơn lẻ không phải cổng phát hành.

## Kiểm chứng trình tự và giao dịch

```mermaid
sequenceDiagram
    participant H as Bộ kiểm thử
    participant A as App instance A
    participant B as App instance B
    participant DB as PostgreSQL/Redis thật
    H->>A: giữ tại hook giao dịch xác định
    H->>B: request cạnh tranh
    H->>A: thả barrier / tiêm lỗi
    A->>DB: commit hoặc rollback
    B->>DB: kiểm tra bất biến cạnh tranh
    H->>DB: xem trạng thái cuối
    H-->>H: xác nhận HTTP + dữ liệu + số lần gọi ra
```

Cấu hình test: timeout hữu hạn, phiên bản image cụ thể, fixture không có credential, báo giới hạn host/Docker. Validator tĩnh chỉ kiểm tra artifact thiết kế, không chứng minh giao dịch Spring hoặc chạy SQL thật. [Kế hoạch benchmark](../../engineering/performance-benchmark-plan.md) quy định nghiệm thu hiệu năng riêng.
