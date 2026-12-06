# ADR-015: Phạm vi v1 và hợp đồng module

- Trạng thái: **Accepted** — chủ dự án chấp thuận ngày 04-12-2026; đề xuất lập ngày 01-12-2026.
- Liên hệ: bổ sung ADR-001/002; sửa bản thiết kế v1 cũ từ 13 lên 17 operation trước khi có mã triển khai. ADR-001..009 giữ làm hồ sơ quyết định ban đầu; các điểm điều chỉnh được ghi ở danh mục ADR.

## 1. Bối cảnh
Yêu cầu mới cần tìm kiếm dữ liệu sở hữu, Redis và nhập liệu bền vững. Checkout này chưa có ứng dụng/client đã triển khai để di chuyển.
## 2. Vấn đề
Đổi mặc định, confidence, phân trang và ngữ nghĩa xóa trên bản thiết kế v1 mà không ghi rõ sẽ che mất những khác biệt so với bản đã được chấp thuận trước đây.
## 3. Yếu tố quyết định
Ranh giới review tường minh, API nhỏ nhưng hữu ích, quyền sở hữu kiểm soát được và abstraction tối thiểu.
## 4. Phương án đã xét
Chỉ thêm trường vào bản thiết kế cũ; sửa hợp đồng v1 hiện hành và lưu bản cũ; tạo phiên bản API mới dù v1 chưa triển khai.
## 5. So sánh
Chỉ thêm trường không thể hiện đầy đủ việc bắt buộc chọn nguồn hay phân trang yêu thích. Sửa tài liệu v1 và lưu bản cũ cho phép rà soát diff; chưa có server/client v1 chạy nên không cần tạo phiên bản API mới hoặc kế hoạch di chuyển client.
## 6. Quyết định
Dùng `/api/v1` với 17 operation: giữ 13 trường hợp sử dụng, thêm danh sách danh mục và tạo/xem/thử lại job nhập liệu. Không có endpoint gợi ý riêng: ranking thuộc search owned. Lưu bản thiết kế OpenAPI v1 trước khi sửa trong [bản lịch sử](../../history/openapi-v1.yaml). [OpenAPI hiện hành](../../openapi.yaml) là hợp đồng thiết kế v1 đã chấp thuận, chưa được triển khai. Bắt buộc `sourceMode`; schema Google/catalog riêng; truy hồi owned chính xác, dataset/cá nhân hóa tường minh; yêu thích phân trang keyset; preferences dùng ETag/If-Match để cập nhật lạc quan. Metric vận hành là endpoint hạ tầng riêng, ngoài hợp đồng công khai.
## 7. Lý do
Mỗi endpoint có người gọi và hành vi kiểm thử được. Đồ thị module chỉ thêm catalog/ingestion, dùng API `contract` và không truy cập repository xuyên module. Spring Modulith kiểm tra module; ArchUnit kiểm tra tầng và cô lập nhà cung cấp.
## 8. Hệ quả
Chưa có client/server v1 đã triển khai, nên không có đường di chuyển runtime hoặc đổi path. Khi xây client lần đầu, dùng schema hiện hành, xử lý enum và gửi ETag. Bản lưu là tài liệu lịch sử, không phải dịch vụ đang chạy.
## 9. Đánh đổi
Xử lý xung đột ETag thêm việc cho client nhưng tránh ghi đè preference âm thầm. Bắt buộc nguồn/dataset làm lựa chọn quyền riêng tư và billing rõ ràng. Endpoint job catalog thêm yêu cầu phân quyền/lưu giữ cho operator.
## 10. Lưu ý triển khai
Xem [LLD module](../lld/01-module-design.md), [LLD API](../lld/09-api-error-contracts.md), [đánh giá công nghệ](../../engineering/technology-and-source-review.md). Giữ `shared` chỉ cho kỹ thuật. Dùng BOM Spring Boot và bước kiểm chứng tương thích tối thiểu; stack ứng viên không phải bằng chứng biên dịch.
## 11. Tiêu chí kiểm chứng
T-API-01/02 và T-ARCH-01: operation duy nhất, hợp đồng auth/lỗi/phân trang/idempotency đầy đủ, test ví dụ/schema HTTP, không có chu trình phụ thuộc, không có cạnh Google→ranker hay truy cập repository module khác. ADR-010..015 đã được chủ dự án chấp thuận; kiểm thử triển khai vẫn cần thực hiện.
## 12. Điều kiện xét lại
Phát hiện client v1 đang chạy, quyền operator đối tác cần vai trò khác, hoặc endpoint không có người dùng thật. Lập kế hoạch tương thích hoặc giản lược trước khi code; không tăng API chỉ để đạt số lượng tùy ý.
