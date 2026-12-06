# Mức sẵn sàng phát hành — thiết kế v1 hiện hành và hồ sơ ban đầu

**Rà soát 06-12-2026:** amendment admission/taxonomy/cleanup và metadata API đã được chủ dự án phê duyệt ngày 06-12-2026; Phase 0 chưa GO vì technical spike/schema execution NOT_RUN. Static docs validation không thay thế bất cứ cổng runtime nào bên dưới. Xem [báo cáo cuối](../architecture/final-design-review.md).

**Trạng thái hiện tại, 2026-12-04:** chủ dự án đã chấp thuận bộ tài liệu thiết kế v1; bằng chứng runtime, migration, benchmark, khôi phục, Google thật và bộ dữ liệu thật có quyền sử dụng đều **NOT_RUN**. Chưa có phê duyệt phát hành. [Lộ trình](../planning/implementation-roadmap.md), [danh mục kiểm thử](../architecture/lld/11-testing-strategy.md), [kế hoạch benchmark](../engineering/performance-benchmark-plan.md) và [runbook](deployment-runbook.md) xác định công việc cùng cổng bằng chứng.

| Cổng | Bằng chứng bắt buộc | Kết quả hiện tại |
|---|---|---|
| Quyết định kiến trúc của chủ dự án | Chấp thuận ADR-010..015 và bản thiết kế lại API v1; quyền sử dụng nguồn dữ liệu cần duyệt riêng | ACCEPTED 2026-12-04 |
| Triển khai | Ứng dụng Spring, Flyway/PostGIS/Redis, nhập dữ liệu bất biến và xác thực | NOT_RUN |
| Hợp đồng/bảo mật | Tích hợp HTTP thật, đồng thời, CSRF/BOLA, tách biệt nguồn dữ liệu | NOT_RUN |
| Quyền dữ liệu | Rà soát cấp phép/giấy phép/ghi nguồn/độ mới cho từng bộ dữ liệu công khai | OPEN |
| Hiệu năng/khôi phục | Tải B1, 3 lần chạy, sao lưu/khôi phục và đối soát xóa dữ liệu | NOT_RUN |
| Nhà cung cấp/công khai | Smoke test thật có giới hạn, trần thanh toán, quy tắc hiển thị Google, Điều khoản/Quyền riêng tư | OPEN |

Toàn bộ phần dưới ghi lại **lịch sử Giai đoạn 0 của bản thiết kế v1 ban đầu**, không chứng minh v1 đã được triển khai.

## Kết luận các vấn đề của bản thiết kế v1 ban đầu

**Phê duyệt ADR:** 2026-11-20. Chủ dự án đã chấp thuận ADR-001..009 theo [danh mục ADR](../architecture/adr/README.md). Các cổng triển khai/phát hành dưới đây độc lập với trạng thái ADR và vẫn cần hoàn tất.

| Vấn đề trước đây | Thay đổi đã áp dụng | Kết quả |
|---|---|---|
| P0-01 Quyền chấm điểm Google | Google Discovery không chấm điểm phái sinh/lọc địa lý; xếp hạng nguồn sở hữu tách biệt | **Rủi ro thiết kế đã giảm; chấp thuận pháp lý/nhà cung cấp vẫn OPEN** |
| P0-02 Ngân sách/quota | Tối đa 1 lượt gọi Search; cấu hình FieldMask; quy trình quota/ngân sách | **Rủi ro thiết kế đã giảm; cấu hình phía tài khoản vẫn OPEN** |
| P0-03 Ghi nguồn | Yêu cầu giao diện trong SRS/ADR và quy tắc danh sách/bản đồ | **Đã ghi yêu cầu; triển khai giao diện OPEN** |
| P0-04 API thật | Script PowerShell có giới hạn; không phát tán thông tin xác thực | **Script sẵn sàng; chạy thật vẫn OPEN** |
| P0-05 Thiếu Auth/Profile | 4 operation xác thực, GET/DELETE người dùng, GET/PUT tùy chọn trong OpenAPI | **Bản nháp hợp đồng DONE; kiểm thử/triển khai OPEN** |
| P1-01 query+placeType | Google trả 422; nguồn sở hữu chấp nhận khi có dữ liệu hợp lệ | **Bản nháp hợp đồng DONE** |
| P1-02 Làm tròn minRating=4.3 | Google trả 422; nguồn sở hữu lọc cứng đúng giá trị | **Không vô ý làm tròn điểm Google lên** |
| P1-03 openNow Google so với Nearby | Google trả 422; nguồn sở hữu lọc nghiêm ngặt khi có trường | **Bản nháp hợp đồng DONE** |
| P1-04 Điểm Google thô so với điểm điều chỉnh | Google giữ thứ tự nhà cung cấp; nguồn sở hữu có chế độ RATING điều chỉnh và gắn nhãn | **Bản nháp hợp đồng DONE** |
| P1-05 Khả năng null của score | Google null; nguồn sở hữu phụ thuộc chế độ | **Bản nháp hợp đồng DONE** |
| P1-06 Nhầm lẫn 429 | Giới hạn nội bộ trả 429, quota nhà cung cấp trả 503 | **Bản nháp hợp đồng DONE** |
| P1-07 Nhập địa chỉ thủ công | Chỉ GPS hoặc ghim vị trí thủ công trên bản đồ; geocode chuỗi để sau | **Đã giới hạn phạm vi rõ ràng** |
| P1-10 Feedback quá sớm | Bỏ endpoint feedback khỏi MVP v1 (sau MVP) | **Bản nháp hợp đồng DONE** |
| P1-11 Mục tiêu tải | Mục tiêu p95/50 RPS với stub nhà cung cấp; không tuyên bố đã đạt | **Kiểm thử NOT_YET_RUN** |
| P1-12 Ví dụ ADR-008 dùng điểm Google | Thay bằng phản hồi nguồn sở hữu/mô phỏng; tách luồng Google và nguồn sở hữu | **Đã sửa tài liệu DONE; triển khai OPEN** |
| P1-13 Ngân sách một lượt gọi so với retry 5xx | Bỏ retry Search tự động từ ADR-004/006, SRS và kiến trúc | **Quyết định hợp đồng đã soạn; triển khai OPEN** |
| P1-14 Phạm vi AI trong MVP | Bộ phân tích NLP đặt sau MVP; cần ADR/hợp đồng API riêng trước khi bật | **Phạm vi ACCEPTED; triển khai vẫn sau MVP** |
| P1-15 Cam kết sản phẩm so với dữ liệu công khai | Đặt cổng dữ liệu địa điểm thật hợp pháp trước gợi ý tùy chỉnh công khai | **Bằng chứng dữ liệu và chất lượng OPEN** |

## Chấp thuận ADR được ghi nhận (2026-11-20)

- ADR-001/002/003/006/007: đã chấp thuận. ADR-007 có nghĩa là **không dùng Redis trong MVP**.
- ADR-004: chấp thuận dưới dạng thiết kế tích hợp có điều kiện; đây không phải chấp thuận pháp lý.
- ADR-005: chấp thuận làm cơ sở xếp hạng dữ liệu sở hữu, không xử lý phái sinh từ Google.
- ADR-009: chấp thuận với Text Search chỉ xem bán kính là **gợi ý ưu tiên**.
- ADR-008: chấp thuận luồng Google/nguồn sở hữu tách biệt và bộ phân tích AI **sau MVP**.

**Cổng bên ngoài còn mở:** bằng chứng API Google thật, cấu hình quota thanh toán, cấp phép pháp lý/nhà cung cấp, nhãn hiệu/ghi nguồn trên giao diện, Điều khoản/Quyền riêng tư, kết quả kiểm thử/benchmark thật, dữ liệu địa điểm thật có giấy phép và đánh giá gợi ý tùy chỉnh trước khi công khai.
