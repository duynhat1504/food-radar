# Mô hình đe dọa bảo mật và kế hoạch kiểm chứng

Trạng thái: **Accepted** cho mô hình đe dọa ngày 04-12-2026; bản rà soát lập ngày 01-12-2026. [OWASP API Top 10](https://owasp.org/API-Security/editions/2023/en/0x11-t10/) là khung rà soát, không chứng minh đã được chứng nhận bảo mật. Tài sản cần bảo vệ: credential/phiên/preferences riêng tư, tính toàn vẹn DB, quyền dataset hợp pháp, ngân sách provider và quyền truy cập artifact của operator. Ranh giới tin cậy: trình duyệt/proxy/API, API/DB/Redis, API/Google, operator/artifact/worker, triển khai/giám sát/backup.

| Đe dọa / cách tấn công | Kiểm soát và rủi ro còn lại | Test / cổng chặn |
|---|---|---|
| BOLA: xóa favorite người khác hoặc xem job không sở hữu | Predicate theo user hiện tại; trả 404 cho tài nguyên người khác; không lấy creator từ body; vai trò operator kiểm tra DB | T-FAV-01/T-JOB-01/T-SEC-01; P0 |
| Xác thực sai hoặc thay JWT | Cố định algorithm/issuer/aud/time/kid và kiểm tra family đang hoạt động trong DB | T-AUTH-01; P0 |
| Exception replay làm rollback thu hồi | Trả kết quả replay có kiểu và commit trước 401 | T-AUTH-02 kiểm tra DB cuối; P0 |
| CSRF/login CSRF/cookie từ origin khác | SameSiteStrict, Origin chính xác, double submit có chữ ký gắn family; chính sách client triển khai rõ ràng | T-SEC-01 cho trình duyệt/native; P0 |
| Nhồi credential/làm cạn tài nguyên hash | Giới hạn theo HMAC của IP+tài khoản, giới hạn Argon2 song song; register 409 vẫn có thể tiết lộ email tồn tại | T-AUTH-01/T-REDIS-02; P0 |
| Giả IP để vượt giới hạn | Chỉ tin CIDR proxy trực tiếp, proxy ghi đè chuỗi chuyển tiếp | T-REDIS-02; P0 |
| Mass assignment cấp OPERATOR/quyền nguồn | Allowlist DTO tường minh; cấp vai trò/nguồn qua thao tác chủ dự án được kiểm soát | T-SEC-01; P0 |
| Injection qua query/cursor/PlaceID | SQL có tham số, escape mẫu LIKE, cursor có chữ ký/giới hạn, mã hóa path segment và cố định host Google | T-API-02/T-GEO-02; P0 |
| SSRF/đi xuyên thư mục/artifact độc hại | Không nhận URL/upload tùy ý; NDJSON đã đăng ký và bất biến, giam trong thư mục gốc/không symlink, giới hạn/hash | T-DATA-01; P0 |
| Lạm dụng chi phí/reset bộ đếm | Redis chặn burst + reservation DB theo DAY/MONTH, mỗi lượt trả phí một lần thử, key bị hạn chế | T-COST-01; P0 |
| Hợp thức hóa dữ liệu sai nguồn | DTO theo nguồn và quyền dataset; không nhập Google/làm seed giả lập; kiểm tra có thẩm quyền | T-DATA-01/T-ARCH-01; P0 |
| Đầu độc cache/quyền nguồn cũ | Key bất biến + kiểm tra metadata DB, schema/kích thước JSON/ACL; rút quyền chặn cache hit | T-REDIS-01/04; P0 |
| Worker trùng/cũ làm hỏng dataset | Fencing theo thế hệ/giao dịch chunk/định danh duy nhất/checkpoint/công bố nguyên tử | T-JOB-02/03; P0 |
| Telemetry lộ dữ liệu nhạy cảm | Che body/header, không dùng GPS/query/user làm nhãn, trường log có ngưỡng | T-OBS-01/T-SEC-01; P0 |
| Search/import/favorite không giới hạn | Ngưỡng bán kính/ứng viên/trang/body/file/queue, deadline truy vấn/backpressure | T-API-02/T-PERF-01/T-JOB-01; P0 |
| Dependency/chuỗi cung ứng bị xâm phạm | Pin BOM/image, scan, CI ít secret, review bản cập nhật và nguồn gốc | P0.03/P11.01; lỗi critical/high khai thác được chặn phát hành |
| Lộ endpoint quản trị/cổng Redis | Mạng riêng/ACL/xác thực, liveness tối thiểu, không mở Actuator/env vô hạn | T-SEC-01/T-OPS-01; P0 |
| Restore đưa lại user đã xóa hoặc reset ngân sách | Restore cô lập và đối chiếu xóa/chi phí theo nguồn có thẩm quyền; thiếu bằng chứng bao phủ thì không mở lại | T-OPS-01; P0 |

Không xét thanh toán/đặt chỗ/kiểm duyệt xã hội vì chưa có chức năng đó. Không thêm endpoint admin thiếu xác thực để tiện vận hành. Quyền riêng tư của mật khẩu/dữ liệu ăn kiêng được ghi riêng. Test bảo mật phải chạy trên filter/DB/Redis thật; unit mock không chứng minh CSRF, thứ tự khóa hay thu hồi. Rủi ro còn lại: một host/DB lỗi, thao tác sai của chủ dự án, dữ kiện đối tác không chính xác và chưa có pentest độc lập. Phát hành công khai cần review các rủi ro này cùng nghĩa vụ theo khu vực áp dụng, không dựa vào nhãn tuân thủ chung chung.
