# Dữ liệu, quyền riêng tư và thời hạn lưu

Trạng thái: **Accepted v1** cho thiết kế kỹ thuật, 04-12-2026; đây chưa phải Chính sách quyền riêng tư công khai được duyệt. Nguồn/quyền: [chiến lược dataset](data-source-strategy.md). Schema/quyền sở hữu: [LLD cơ sở dữ liệu](lld/08-database-design.md). Khu vực pháp lý, liên hệ bên kiểm soát dữ liệu và điều khoản công khai vẫn cần rà soát riêng trước khi dùng công khai.

## Danh mục dữ liệu và thời hạn lưu đề xuất

| Dữ liệu | Mục đích / module sở hữu | Nơi lưu và thời hạn | Xóa / truy cập |
|---|---|---|---|
| Email/hash mật khẩu | Identity/truy cập tài khoản | PostgreSQL khi tài khoản hoạt động; chỉ hash có salt và tham số thích ứng | Xóa cá nhân nguyên tử; không ghi mật khẩu vào log/gọi bên thứ ba |
| Family/hash token | Bảo mật phiên | Family tối đa 30 ngày; giữ hash token đã tiêu thụ tới hết hạn family+24 giờ | Logout thu hồi; xóa tài khoản dọn token/family |
| Preferences/favorites | Chức năng người dùng chủ động | PostgreSQL khi tài khoản hoạt động; không có thuộc tính Google | Chỉ user truy cập; dọn trong cùng giao dịch xóa |
| GPS/query tìm kiếm | Xử lý request tạm thời | Mặc định không lưu lịch sử/log/metric/cache; request tối đa 4 giây rồi giải phóng bộ nhớ thông thường | GPS tùy chọn/có thể ghim tọa độ; không tự suy ra đồng thuận analytics |
| Nội dung Google | Hiển thị provider | Chỉ trong request; không DB/Redis/fixture/ranking/ML/seed giả lập | Ngoại lệ lưu Place ID mờ làm tham chiếu; ghi công bắt buộc |
| Catalog owned/partner/OSM | Tìm kiếm/xếp hạng | Theo quyền nguồn/hạn từng trường; snapshot active, bản retired mặc định đề xuất 7 ngày (quyền ngắn hơn được ưu tiên) | Rút quyền qua cổng nguồn có thẩm quyền; không mặc định lưu vô hạn |
| Dữ liệu synthetic | Kỹ thuật tái lập được | Code/seed/config; demo/test cô lập | Ghi rõ giả lập/nguồn, không hứa quán thật |
| Artifact/bằng chứng nguồn | Kiểm toán nhập liệu/quyền | Kho hạn chế; artifact 7 ngày sau job kết thúc hoặc sớm hơn theo hạn quyền | Không tải hàng thô công khai; chủ dự án truy cập; loại PII không cần |
| Job/tiến độ nhập | Phục hồi/idempotency | Metadata 30 ngày; không giữ hàng bị từ chối thô; chẩn đoán đã làm sạch 7 ngày | Chỉ creator poll; tách ID creator/owner khi xóa cá nhân |
| Định danh Redis | Chặn lạm dụng | HMAC giả danh; TTL thời gian nạp bucket+60 giây, scope auth tối đa 1 giờ | Không IP/email thô; hạn chế ACL/namespace; giả danh vẫn là dữ liệu cá nhân |
| Chi tiết Redis | Tăng tốc hợp pháp | Key catalog bất biến TTL 300±30 giây, negative≤15 giây | Kiểm tra quyền/phiên bản DB trước mọi hit; không cache session/preferences riêng tư |
| Log/trace/metric | Chẩn đoán/công suất | Log/trace đã che 7 ngày; metric 7 ngày; báo cáo benchmark tổng hợp đã làm sạch lưu cùng phiên bản | Chỉ vận hành riêng tư; nhãn không có định danh cá nhân |
| Backup DB mã hóa | Khôi phục | Backup hằng ngày giữ 7 ngày, diễn tập restore hằng tháng; hạn chế truy cập | DB restore cô lập tới khi đối chiếu xóa mới nhất; không hứa xóa backup ngay |
| Biên nhận xóa | Ngăn backup cũ hồi sinh dữ liệu | Chỉ UUID user giả danh/thời điểm, 8 ngày; không FK/email/nội dung | Cùng giao dịch xóa; export hạn chế cho restore, hết hạn sau backup cũ nhất |

Chưa có bảng `user_interactions` hay analytics opt-in; thêm mới cần thiết kế đồng thuận/mục đích/lưu giữ/xóa và phê duyệt API. Tag ăn kiêng có thể tiết lộ thói quen nhạy cảm: phải tùy chọn, tối thiểu, riêng tư, xóa được; không suy ra bệnh lý hoặc công bố trong telemetry.

## Xóa và khôi phục

DELETE cần bearer hiện tại và xác nhận tường minh, khóa user và điều phối từng module sở hữu. Thêm biên nhận xóa tối thiểu rồi dọn favorites/preferences/token/family/account; tách ID operator trong job/artifact; commit trước 204. Use case không chờ Redis; không cache dữ liệu riêng tư. Request đã được xác thực đang chạy có thể hoàn thành, nhưng kiểm tra phiên sau đó thất bại. 204 chỉ xác nhận xóa ở DB chính.

Export biên nhận xóa được mã hóa qua quy trình backup hạn chế; DB commit không tự bảo đảm bản export ngoài host đã bền vững nguyên tử. Restore trong mạng cô lập, lấy receipt mới nhất có thẩm quyền từ DB còn sống hoặc bản export đã xác minh bao phủ mọi lần xóa sau backup, áp dụng dọn qua module sở hữu và thu hồi phiên được khôi phục, rồi đối chiếu trước khi mở lại. Nếu sau mất toàn bộ không chứng minh được bao phủ xóa gần đây, **NO-GO** mở công khai tới khi giải quyết hoặc mọi backup bị ảnh hưởng hết hạn; không âm thầm hồi sinh tài khoản dưới ngoại lệ RPO. Đây là giới hạn của cổng khôi phục, không hứa không mất dữ liệu.

## Cưỡng chế chính sách và cổng công khai

Bản ghi nguồn gồm giấy phép/bằng chứng, mục đích từng trường, quyền và hạn. Kiểm tra lúc nhập/công bố và trước khi phục vụ nội dung catalog/cache. Dataset OSM riêng và có ghi công; tách nguồn không tự miễn nghĩa vụ ODbL. Quy tắc Google dựa trên [chính sách Places](https://developers.google.com/maps/documentation/places/web-service/policies) và [điều khoản Maps](https://cloud.google.com/maps-platform/terms); ranh giới xử lý được chọn theo hướng thận trọng. Cần review điều kiện chính xác theo tài khoản/khu vực.

API riêng tư dùng `Cache-Control:no-store`; chính sách same-origin/CORS/CSRF trong LLD identity. Secret từ kho server, không lấy từ dump repo/env vào log. Che dữ liệu cả trong exception/debug/trace. Trước công khai, chủ dự án ghi phiên bản chính sách/đầu mối/cơ sở pháp lý/vị trí dữ liệu/đơn vị xử lý phụ/cookie, thời hạn thật, SLA xóa, quyền/ghi công và luồng đồng thuận. Thời hạn vận hành đề xuất không phải tuyên bố đã tuân thủ pháp luật.
