# ADR-010: Catalog sở hữu, nguồn gốc dữ liệu và tìm kiếm PostGIS

- Trạng thái: **Accepted** — chủ dự án chấp thuận ngày 04-12-2026; đề xuất lập ngày 01-12-2026.
- Liên hệ: bổ sung ADR-003/004; thay việc hoãn truy hồi dữ liệu sở hữu trong ADR-009 cho thiết kế v1. Quy tắc tìm Google của ADR-009 vẫn có hiệu lực.

## 1. Bối cảnh
FoodRadar không thể xây dựng gợi ý độc lập từ nội dung Google bị hạn chế sử dụng. Việc phát triển với dữ liệu giả lập có thể tiếp tục khi chưa có thỏa thuận dữ liệu kinh doanh thật.
## 2. Vấn đề
MVP bốn bảng thiếu nơi nhập liệu, ranh giới công bố và giới hạn tài nguyên cho truy vấn không gian.
## 3. Yếu tố quyết định
Dữ liệu hợp pháp, bán kính đúng, snapshot tái lập được, một người vận hành, bộ nhớ có giới hạn và recall đo được.
## 4. Phương án đã xét
Sao chép dữ liệu từ Google; catalog giả lập/đối tác được tạo độc lập; catalog dẫn xuất từ OSM; công cụ tìm kiếm riêng.
## 5. So sánh
| Phương án | Giá trị | Chi phí / rủi ro |
|---|---|---|
| Sao chép Google | Có địa điểm ngay | Mặc định không có quyền phù hợp; loại |
| Giả lập rồi đối tác | Có luồng kỹ thuật đầy đủ ngay | Giả lập không chứng minh chất lượng gợi ý thực; vẫn cần quyền đối tác |
| Trích xuất OSM | Tập dữ liệu địa lý mở | Nghĩa vụ ODbL về ghi công/chia sẻ tương tự; giá/giờ/rating thiếu |
| Elasticsearch | Tìm kiếm phong phú | Hai hệ chỉ mục, cần đánh giá tiếng Việt và tăng chi phí khôi phục |
## 6. Quyết định
Tạo module `catalog`: mỗi dataset thuộc một nguồn, các phiên bản dataset bất biến. Dùng PostgreSQL/PostGIS `geography(Point,4326)`, GiST, văn bản chuẩn hóa và `pg_trgm`. Dataset giả lập ở môi trường demo riêng với chế độ `SYNTHETIC` tường minh. Người gọi chọn dataset rõ ràng khi tìm kiếm owned/synthetic; không trộn các họ nguồn. OSM nếu dùng sẽ là dataset riêng với giấy phép được xem xét, không tự gộp với dữ liệu đối tác.
## 7. Lý do
Không gian, văn bản và điều kiện lọc phù hợp một kho dữ liệu quan hệ. Kích hoạt toàn bộ snapshot giúp tái lập ranking và dùng key cache theo phiên bản. Chi phí lưu trữ tăng nhưng tránh lộ catalog nhập dở.
## 8. Hệ quả
Thêm quyền sở hữu catalog và thiết kế migration; ghi xuất xứ, quyền dùng, khoảng hiệu lực, thông tin ghi công. Phát hành dữ liệu thật phải chờ bằng chứng quyền và chất lượng. Rút quyền nguồn chặn các lượt đọc mới bằng kiểm tra metadata có thẩm quyền.
## 9. Đánh đổi
Truy hồi chính xác tối đa 5.000 ứng viên đủ điều kiện cộng một bản ghi báo tràn. Quá ngưỡng trả 422 `SEARCH_TOO_BROAD`, không âm thầm lấy 500 địa điểm gần nhất. Truy vấn vùng dày có thể bị từ chối; giảm bán kính hoặc thêm danh mục là cách đầu tiên. Truy hồi xấp xỉ thuộc P2, cần đo recall và thêm metadata vào hợp đồng API.
## 10. Lưu ý triển khai
Xem [LLD catalog](../lld/12-catalog-geospatial.md), [schema](../design/schema.sql), [chiến lược dữ liệu](../../data/data-source-strategy.md). Dùng SQL projection, timeout truy vấn và predicate phiên bản bất biến. Không khai báo `unaccent` là immutable giả để tạo expression index; lưu văn bản chuẩn hóa có phiên bản lúc nhập.
## 11. Tiêu chí kiểm chứng
T-GEO-01..03: ranh giới bán kính/đơn vị mét/thứ tự tọa độ, trường hợp dấu tiếng Việt, bản ghi tràn và đối chiếu top-K chính xác. T-DATA-01/02: chặn nhập nguồn không hợp lệ và công bố dataset nguyên tử. Fixture/catalog không chứa hàng dẫn xuất từ Google.
## 12. Điều kiện xét lại
Truy vấn quá rộng bị từ chối trên 5% tập truy vấn đại diện hợp pháp; DB không đạt mục tiêu sau khi lập chỉ mục; hoặc dataset có giấy phép cần đối soát tăng dần từ nhiều nguồn. Ghi số đo kích hoạt trước khi thêm công cụ tìm kiếm riêng hay truy hồi xấp xỉ.
