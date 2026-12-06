# ADR-011: Cá nhân hóa theo quy tắc có phiên bản và trình bày dữ liệu thiếu

- Trạng thái: **Accepted** — chủ dự án chấp thuận ngày 04-12-2026; đề xuất lập ngày 01-12-2026.
- Liên hệ: thay cơ sở điểm/confidence của ADR-005 cho thiết kế v1, bổ sung ADR-008; Strategy Pattern và ranh giới Google không đổi.

## 1. Bối cảnh
Ba chiến lược owned hiện chỉ có trong thiết kế; preferences đã lưu chưa được dùng. Fixture giả lập không thể xác nhận sở thích thật.
## 2. Vấn đề
Giá trị trung tính cố định và nhãn confidence theo số review che giấu tín hiệu thiếu; giới hạn truy hồi có thể làm lệch mọi phép đo ranking.
## 3. Yếu tố quyết định
Tính xác định, khả năng giải thích, người dùng chủ động bật cá nhân hóa, công việc có giới hạn và mức phù hợp được đánh giá độc lập.
## 4. Phương án đã xét
Chỉ khoảng cách; rating Bayesian; relevance có trọng số; ghép preference theo nội dung; quy tắc ngữ cảnh; mô hình cộng tác/ML kết hợp.
## 5. So sánh
Khoảng cách là baseline hữu ích cho người dùng mới nhưng bỏ qua ý định. Rating Bayesian giảm thiên lệch từ ít review nhưng cần dữ liệu rating hợp pháp và so sánh được. Quy tắc có trọng số thể hiện đánh đổi; preference theo nội dung tạo giá trị mà không thu thập hành vi. Mô hình cộng tác/kết hợp cần dữ liệu tương tác và nhãn độc lập hiện chưa có.
## 6. Quyết định
Giữ DISTANCE/RATING/RELEVANCE; chỉ hỗ trợ `personalize=true` tường minh cho RELEVANCE trên nguồn owned/synthetic. Đọc tùy chọn qua `profile.contract`. Công thức, điều kiện dùng đặc trưng, mức đầy đủ dữ liệu và quy tắc hòa điểm theo [LLD ranking](../lld/04-recommendation-module.md). Thay `confidence` bằng số đặc trưng đã biết/đủ điều kiện và tên đặc trưng thiếu. Không gọi điểm hay mức đầy đủ là xác suất hài lòng.
## 7. Lý do
Tạo một phần cá nhân hóa hữu ích mà không bịa dữ liệu hành vi hoặc lợi ích ML. Ngân sách, ăn kiêng và giờ mở cửa cần dữ kiện xác minh; điều kiện cứng vẫn là điều kiện cứng.
## 8. Hệ quả
Đặt phiên bản độc lập cho thuật toán, trọng số, chuẩn hóa, taxonomy và dataset; đưa phiên bản vào kết quả. Chưa tạo bảng tương tác người dùng hay endpoint feedback tới khi có đồng thuận và trường hợp sử dụng đánh giá.
## 9. Đánh đổi
Giá trị trung tính khi thiếu dữ liệu vẫn là heuristic được công khai; mức đầy đủ là chỉ số riêng. Chuẩn hóa cố định ổn định giữa các tập ứng viên, khác min-max; trọng số chỉ là tạm thời. Xếp hạng lại để đa dạng hóa vẫn là thử nghiệm và tắt tới khi đánh giá độc lập chứng minh lợi ích.
## 10. Lưu ý triển khai
Ranker Java thuần chỉ nhận ứng viên catalog và ngữ cảnh bất biến, không nhận Google DTO hay repository. Dùng heap top-K sau khi tính đặc trưng; chỉ làm tròn điểm khi tuần tự hóa, sau so sánh xác định. Đổi phiên bản cần review kết quả mẫu chuẩn.
## 11. Tiêu chí kiểm chứng
T-RANK-01..03: cùng snapshot/ngữ cảnh/cấu hình cho thứ tự giống nhau; điểm và đặc trưng trong giới hạn, tính đơn điệu; bộ lọc cứng đúng; lý do khớp dữ kiện đã biết. Nhãn độc lập, ablation và phân tích độ nhạy theo [kế hoạch đánh giá](../../engineering/recommendation-evaluation.md); không bịa độ chính xác.
## 12. Điều kiện xét lại
Nhãn hợp pháp cho thấy quy tắc sai có hệ thống, preference quá thưa, hoặc kho feedback hợp pháp hỗ trợ mô hình vượt mọi baseline trên tập giữ lại với độ trễ chấp nhận được.
