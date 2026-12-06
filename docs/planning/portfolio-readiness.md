# Mức sẵn sàng và sức cạnh tranh của portfolio

Các mốc M1/M1.5/M2/M2.5/M3/M4 và giờ mới nằm trong [roadmap](implementation-roadmap.md) (rà soát 06-12-2026, đã được phê duyệt). Không mốc nào đã đạt bằng chứng triển khai chỉ nhờ tài liệu hoặc static validation.

Trạng thái: **Đánh giá thiết kế**, 01-12-2026. Không tuyên bố thứ hạng thị trường tuyển dụng, JD hiện hành hay phân vị ứng viên. Thang điểm này đánh giá kỹ thuật có thể chứng minh, không đếm công nghệ. Checkout đã kiểm tra chưa có ứng dụng Java.

## Thang điểm (mỗi hạng mục tối đa 10)

Thiết kế: 0 chưa có; 2 liệt kê chủ đề; 4 có interface/luồng dữ liệu; 6 có thiết kế lỗi/giao dịch/test; 8 hợp đồng, truy vết và đánh đổi nhất quán; 10 được review độc lập và kiểm chứng bản tối thiểu, rủi ro mở đã xử lý. Triển khai: 0 chưa có runtime; 2 biên dịch; 4 luồng chạy được; 6 test tích hợp/bảo mật có ý nghĩa; 8 có số đo lỗi/hiệu năng/khôi phục; 10 có bằng chứng vận hành lặp lại với người dùng thật và kết quả giải thích được. Điểm ở giữa phản ánh phần bằng chứng còn thiếu. Mục tiêu tiềm năng chỉ có điều kiện, không phải thành tích đã đạt hoặc dự báo chắc chắn.

| Hạng mục | Thiết kế đã chấp thuận | Triển khai đã xác minh | Mục tiêu Cấp 2/3 có điều kiện | Bằng chứng cần có |
|---|---:|---:|---:|---|
| Độ phức tạp nghiệp vụ lõi | 8 | 0 | 8 | Luồng nhập→tìm→cá nhân hóa thực |
| Kỹ thuật backend Java | 7 | 0 | 8 | JVM/build/mã đúng và test |
| Kiến trúc phần mềm | 8 | 0 | 8 | Ranh giới và quyền sở hữu được cưỡng chế |
| Kỹ thuật cơ sở dữ liệu | 8 | 0 | 9 | Constraint/tranh chấp/SQL/kế hoạch truy vấn/migration |
| Kỹ thuật Redis | 8 | 0 | 8 | Đo limiter/cache dùng chung, race/lỗi/lợi ích |
| Xử lý bất đồng bộ | 8 | 0 | 8 | Bằng chứng crash/retry/fencing/checkpoint |
| Bảo mật | 8 | 0 | 8 | Test filter/DB/CSRF/vai trò/admission thật và review |
| Kiểm thử | 8 | 0 | 9 | Test có ý nghĩa, thất bại khi bất biến bị phá |
| Kỹ thuật hiệu năng | 8 | 0 | 8 | Số liệu trước/sau tái lập được và giới hạn |
| Độ tin cậy | 7 | 0 | 8 | Kết quả bão lỗi phụ thuộc/khôi phục |
| Quan sát hệ thống | 8 | 0 | 8 | Dashboard/cảnh báo/che dữ liệu đã kiểm thử |
| DevOps | 7 | 0 | 8 | Bằng chứng deploy/migration/restore/CI từ checkout sạch |
| Tài liệu | 8 | 0 | 9 | Kiểm tra tĩnh hiện có và bằng chứng gắn runtime; chưa có điểm tài liệu runtime |
| Khả năng bảo trì | 8 | 0 | 8 | Thay đổi nhỏ an toàn khi refactor và kỷ luật phiên bản |
| Khác biệt sản phẩm | 6 | 0 | 8 | Dữ liệu địa phương hợp pháp và nhãn relevance độc lập |

Điểm trung bình thiết kế không phải xác suất được tuyển. Điểm 7 so với 8 phản ánh stack/build/lỗi/vận hành còn chờ kiểm chứng; điểm khác biệt 6 phản ánh chưa có độ bao phủ và nhãn thật. Thiết kế tốt cũng không thay thế mã chạy được. Kiểm tra tĩnh tài liệu được ghi riêng ở Phase 0; không phải backend đã triển khai.

## Mốc có thể công bố

| Cấp | Bằng chứng cần thiết | Hiện trạng |
|---|---|---|
| 1 Backend chạy được | HTTP/DB/bảo mật lõi, nhập/tìm/yêu thích, test tích hợp, CI và demo giả lập tái lập được | CHƯA TRIỂN KHAI; có thể ứng tuyển khi có bằng chứng theo phạm vi |
| 2 Backend nâng cao | PostGIS/ranking/Redis/job bền vững/SQL/giao dịch/lỗi, tình huống benchmark, quan sát và chứng minh nhiều instance cục bộ | Mục tiêu chính, CHƯA TRIỂN KHAI |
| 3 Hướng production | Demo cloud có kiểm soát, dataset thật dùng riêng có quyền, migration/backup/restore, CI/CD/review bảo mật và bằng chứng vận hành | Mở rộng có điều kiện, chưa tuyên bố sẵn sàng production |
| 4 Sản phẩm công khai | Cổng quyền/riêng tư/ghi công/chi phí, người dùng/feedback/bằng chứng vận hành thật | Phát hành riêng, không bắt buộc để portfolio hữu ích |

Khi phỏng vấn, cần giải thích vì sao chưa cần broker/outbox, vì sao dùng geography và ngưỡng chính xác, cách cô lập cache cũ, vì sao replay phải commit trước 401, 202 thực sự bảo đảm điều gì, đánh giá giả lập không thể chứng minh điều gì và nút thắt đo được nào thúc đẩy từng thay đổi. Tự diễn giải mã/kế hoạch truy vấn/test; mã do agent tạo không thay thế hiểu biết của chủ dự án.

Cách ghi CV hiện tại: “Thiết kế kiến trúc backend cùng hợp đồng API/dữ liệu có phiên bản cho FoodRadar; bộ thiết kế được chủ dự án chấp thuận.” Sau khi triển khai, nêu operation/test/dataset/workload đã đo cùng link báo cáo. Không tự nhận production-ready, hiệu năng cao, độ chính xác cá nhân hóa ngoài đời hoặc thuộc top-X% ứng viên khi chưa có bằng chứng. Sáu tình huống kỹ thuật mới là [kế hoạch](../engineering/performance-case-studies.md), chưa phải thành tích.
