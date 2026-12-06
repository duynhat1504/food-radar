# ADR-012: Token bucket Redis và cache chi tiết owned theo phiên bản

- Trạng thái: **Accepted** — chủ dự án chấp thuận ngày 04-12-2026; đề xuất lập ngày 01-12-2026.
- Liên hệ: thay quyết định không dùng Redis trong MVP của ADR-007 cho thiết kế v1. Vẫn giữ quy tắc không cache nội dung Google.

## 1. Bối cảnh
Hai replica cần giới hạn lạm dụng dùng chung. Việc dựng chi tiết địa điểm phổ biến có thể lặp nhiều lượt đọc quan hệ.
## 2. Vấn đề
Bộ đếm cục bộ nhân hạn mức theo số replica; vô hiệu hóa cache ngây thơ cho phép lượt đọc cũ điền lại dữ liệu lỗi thời sau cập nhật.
## 3. Yếu tố quyết định
Giới hạn nguyên tử, tài nguyên có ngưỡng, an toàn billing, lợi ích cache chứng minh được và khả năng rút quyền từ nguồn có thẩm quyền.
## 4. Phương án đã xét
Cửa sổ cố định/trượt, token/leaky bucket; giới hạn cục bộ; cache-aside, read-through, write-through, write-behind.
## 5. So sánh
| Phương án | Lợi ích | Hạn chế |
|---|---|---|
| Cửa sổ cố định | O(1), đơn giản | Có thể tăng gấp đôi burst tại ranh giới |
| Log cửa sổ trượt | Đếm chính xác | Bộ nhớ và dọn dẹp O(số yêu cầu) |
| Bộ đếm trượt | Trạng thái nhỏ | Xấp xỉ ở rìa cửa sổ |
| Token bucket | O(1), giới hạn burst và tốc độ trung bình | Cần chính sách reset/đồng hồ |
| Leaky bucket | Đầu ra đều | Xếp hàng tăng độ trễ HTTP |
| Cache-aside | Ứng dụng kiểm soát quyền và phiên bản | Phải tự xử lý stampede |
| Read-through | Loader dùng chung | Thêm abstraction cho một cache |
| Write-through | Đưa vào cache ngay | Nguy cơ dual-write DB/Redis |
| Write-behind | Ghi nhanh | Rủi ro mất dữ liệu/sai thứ tự; loại cho catalog |
## 6. Quyết định
Dùng token bucket nguyên tử bằng Lua cho giới hạn client và admission nhà cung cấp theo giây. Dùng bộ đếm reservation bền vững trong PostgreSQL cho ngân sách nhà cung cấp theo ngày/tháng: Redis không thể bảo đảm trần chi phí sau reset. Chỉ cache projection chi tiết owned bất biến theo phiên bản dataset, sau khi tra nguồn và phiên bản đang hoạt động từ DB có thẩm quyền. PostgreSQL là nguồn sự thật; không cache phiên hay preferences.
## 7. Lý do
Snapshot theo phiên bản loại race điền lại dữ liệu cũ mà không cần outbox. Mất Redis không loại bỏ trần cuộc gọi nhà cung cấp bền vững. Limiter và cache dùng instance hoặc vùng nhớ Redis riêng với chính sách eviction được kiểm chứng riêng.
## 8. Hệ quả
Thiết kế hai vai trò Redis: limiter `noeviction`, cache có thể bỏ `allkeys-lfu`. Redis cần cho Cấp 2, nhưng có thể tắt cache nếu benchmark không chứng minh lợi ích. Google/auth/import từ chối khi limiter lỗi; lượt đọc owned rẻ có fallback cục bộ có ngưỡng. Đăng xuất/xóa vẫn dùng được nhờ limiter khẩn cấp cục bộ.
## 9. Đánh đổi
Cache hit vẫn cần truy vấn metadata có thẩm quyền nhằm bảo vệ việc rút quyền nguồn và chọn phiên bản. Cache giảm các phép join dựng chi tiết, không loại toàn bộ lưu lượng DB. Một Redis vẫn là điểm lỗi chung; trạng thái dùng chung không đồng nghĩa sẵn sàng cao.
## 10. Lưu ý triển khai
[LLD Redis](../lld/13-redis-design.md) quy định key, TTL, thuật toán Lua, ma trận lỗi, proxy đáng tin, bộ nhớ và ngân sách. Không đặt GPS/email/token thô trong key. Định danh user/IP dạng HMAC vẫn là dữ liệu giả danh và có thời hạn.
## 11. Tiêu chí kiểm chứng
T-REDIS-01..04: tiêu thụ token trên hai instance, hết hạn/khởi động lại, reader cũ so với công bố, outage/stampede. T-COST-01: cuộc gọi đồng thời và Redis reset không vượt ngân sách admission bền vững. Đo hit ratio, tải DB, độ trễ và bộ nhớ trước khi nhận là tăng tốc.
## 12. Điều kiện xét lại
Hit ratio dưới 30% trong workload đích, không giảm tải DB đo được, hợp đồng độ mới thay đổi, hoặc số lượng key limiter vượt ngân sách RAM. Xét lại cache, không tự động thêm cluster/sharding.
