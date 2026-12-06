# Dữ liệu, quyền riêng tư và thời hạn lưu

> Bản rà soát 06-12-2026: ma trận và thuật toán cleanup bên dưới là **đề xuất đã được chủ dự án phê duyệt ngày 06-12-2026** vì chúng chốt thêm bất biến lưu/xóa. Các hạn ngắn hơn do quyền nguồn hoặc yêu cầu xóa hợp lệ luôn được ưu tiên; không coi việc xóa trong backup là tức thời.

Trạng thái: **Accepted v1** cho thiết kế kỹ thuật, 04-12-2026; đây chưa phải Chính sách quyền riêng tư công khai được duyệt. Nguồn/quyền: [chiến lược dataset](data-source-strategy.md). Schema/quyền sở hữu: [LLD cơ sở dữ liệu](../architecture/lld/08-database-design.md). Khu vực pháp lý, liên hệ bên kiểm soát dữ liệu và điều khoản công khai vẫn cần rà soát riêng trước khi dùng công khai.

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

### Ma trận vòng đời cleanup (đề xuất ngày 06-12-2026)

| Đối tượng | Mốc bắt đầu và hạn mặc định | Hành động / điều kiện |
|---|---|---|
| Refresh sessions, session families | Token tới `expires_at`; family tới `expires_at + 24h`, tối đa 30 ngày family | Xóa token con hết hạn rồi family, theo batch; xóa tài khoản xử lý trong giao dịch riêng |
| Deletion receipts | `deleted_at`; **không sớm hơn** backup bị ảnh hưởng cuối cùng hết hạn và có đối soát export | 8 ngày chỉ là sàn khi backup thực tế 7 ngày; gia hạn nếu backup/restore bị giữ lâu hơn; thiếu receipt bao phủ thì restore NO-GO |
| Job diagnostics đã làm sạch | Lần cuối job terminal | Xóa sau 7 ngày; không ghi hàng thô; nếu lưu trong log thì TTL log áp dụng |
| Artifact file vật lý | Job terminal và không còn retryable; mặc định sau 7 ngày, hoặc hạn quyền sớm hơn | FAILED retryable chỉ tới `expires_at`/7 ngày sau terminal, tùy mốc nào trước; hết cửa sổ thì `retryable=false` trước khi xóa file; không xóa khi job non-terminal |
| Import job metadata | Job terminal cuối cùng; 30 ngày | Xóa job sau khi quyền retry hết; giữ idempotency cùng tuổi job; các FK version/base/artifact được nhả sau DELETE |
| Artifact metadata | Sau khi file đã xác minh vắng và không job tham chiếu | Xóa sau job cuối cùng, có thể muộn hơn file; giữ tombstone `storage_key` tới khi an toàn chống tái dùng key |
| FAILED/STAGING version | Job terminal và lease đã giải phóng | Xóa payload khi không còn worker có thể ghi; giữ metadata tối thiểu nếu job còn FK; xóa row sau job purge và không là active/base của job khác |
| RETIRED version | `retired_at` do transaction công bố ghi lại | Xóa payload sau 7 ngày mặc định và grace đọc 4 giây + biên độ; metadata giữ tới khi không còn `base_version_id`/job; hạn quyền ngắn hơn ưu tiên, lượt đọc cũ phải bị hủy theo quyền |
| Owned places, categories, hours, exceptions | Theo version cha | Xóa bảng con categories/hours/exceptions trước hoặc cùng owned place bằng FK đã kiểm chứng; không xóa ACTIVE |
| Stable place source references | Sau mọi payload version dùng ID đã xóa | Giữ ID mờ khi quyền cho phép để favorites có thể khôi phục sau bản nhập mới; nếu quyền yêu cầu xóa thì xóa sau version/job, favorite giữ tham chiếu mờ nhưng resolve 404/không tự gộp nguồn |
| Provider budgets | Kỳ DAY/MONTH đóng và đối soát hoàn thành | Dọn theo kỳ, không xóa kỳ còn có reservation hoặc cần audit; policy vận hành đề xuất 30 ngày, không suy từ TTL Redis |
| Redis cached versions | TTL tối đa 330 giây từ ghi | Key version cũ hết TTL; mọi hit phải xác minh nguồn còn quyền và version còn phục vụ được; rút quyền chặn ngay qua DB, không chờ TTL |
| Revoked source | Ngay khi `status=REVOKED` commit | Chặn mọi lượt đọc/công bố mới, vô hiệu retry; dọn nội dung theo hạn quyền, có thể ngay; giữ metadata/hash tối thiểu chỉ nếu quyền cho phép |

`retired_at` là mốc lifecycle cần thêm vào migration trước khi triển khai (schema thiết kế có trường này); không suy từ `published_at` của bản mới khi cleanup sau nhiều lần rollback. Hạn xóa sớm vì quyền nguồn thắng hạn mặc định; nếu không thể bảo đảm request đang đọc đã dừng, chặn nguồn và ngừng phục vụ cho tới khi purge xong. File metadata và job metadata được giữ sau file vật lý là hai loại dữ liệu khác nhau.

### Worker cleanup và race

Maintenance chạy batch tối đa 100 hàng/transaction, transaction ngắn và idempotent; mỗi chu kỳ có số lần retry hữu hạn, thất bại được ghi mã lỗi đã làm sạch và thử lại chu kỳ sau. Metric: số hàng đủ hạn/chậm hạn, byte file còn, lần xóa lỗi, tuổi receipt chưa đối soát, version bị giữ bởi FK/lease. Thứ tự khóa khi đụng nguồn: source → dataset → job → version/payload; admission chỉ dùng khi tăng số job non-terminal, luôn lấy trước các khóa hàng. Job non-terminal/lease còn hiệu lực không bị purge; reaper phải kết thúc/fence trước. Retry khóa admission rồi dataset/job và kiểm tra lại artifact file/hạn. Publication khóa source/dataset/job và kiểm tra lại quyền/base. Cleanup khóa cùng thứ tự, xác minh active pointer, state, lease, quyền và hạn **sau khi khóa**. Không giữ transaction DB trong I/O file.

Đọc catalog dùng REPEATABLE READ ngắn: chọn active version, quyền và projection trong **cùng transaction**; kết thúc trước ranking/I/O ngoài DB. MVCC giữ hàng đã chọn tới cuối transaction, nhưng nếu ứng dụng chọn ID rồi tải projection ở transaction sau, cleanup có thể xóa giữa hai bước; cách này bị cấm. Grace sau retirement lớn hơn deadline request 4 giây cộng biên độ vận hành (đề xuất 30 giây), song vẫn kiểm tra version tồn tại/được phép tại cache loader trước trả kết quả. Khi quyền bị rút, không chờ grace để phục vụ request mới. Nếu request quá deadline, hủy và không trả bản cũ.

File delete có hai bước bền vững: trong DB đánh dấu file đủ hạn/không retryable; ngoài transaction xóa bằng storage key bất biến; xác minh file không còn (NotFound cũng là thành công); rồi ghi trạng thái đã xóa trong DB. Crash ở bất cứ điểm nào thì chu kỳ sau làm lại an toàn; tuyệt đối không ghi đã xóa trước khi xác minh, không cần distributed transaction. Artifact metadata vẫn tồn tại khi job FK còn; storage key không tái sử dụng. Bài test triển khai phải ép crash giữa ba bước, đồng thời retry/cleanup, publication/retirement/cleanup, active pointer và FK RESTRICT, request REPEATABLE READ/cache loader, quyền nguồn rút ngay, cùng việc restore với receipt thiếu/quá hạn.

DELETE cần bearer hiện tại và xác nhận tường minh, khóa user và điều phối từng module sở hữu. Thêm biên nhận xóa tối thiểu rồi dọn favorites/preferences/token/family/account; tách ID operator trong job/artifact; commit trước 204. Use case không chờ Redis; không cache dữ liệu riêng tư. Request đã được xác thực đang chạy có thể hoàn thành, nhưng kiểm tra phiên sau đó thất bại. 204 chỉ xác nhận xóa ở DB chính.

Export biên nhận xóa được mã hóa qua quy trình backup hạn chế; DB commit không tự bảo đảm bản export ngoài host đã bền vững nguyên tử. Restore trong mạng cô lập, lấy receipt mới nhất có thẩm quyền từ DB còn sống hoặc bản export đã xác minh bao phủ mọi lần xóa sau backup, áp dụng dọn qua module sở hữu và thu hồi phiên được khôi phục, rồi đối chiếu trước khi mở lại. Nếu sau mất toàn bộ không chứng minh được bao phủ xóa gần đây, **NO-GO** mở công khai tới khi giải quyết hoặc mọi backup bị ảnh hưởng hết hạn; không âm thầm hồi sinh tài khoản dưới ngoại lệ RPO. Đây là giới hạn của cổng khôi phục, không hứa không mất dữ liệu.

## Cưỡng chế chính sách và cổng công khai

Bản ghi nguồn gồm giấy phép/bằng chứng, mục đích từng trường, quyền và hạn. Kiểm tra lúc nhập/công bố và trước khi phục vụ nội dung catalog/cache. Dataset OSM riêng và có ghi công; tách nguồn không tự miễn nghĩa vụ ODbL. Quy tắc Google dựa trên [chính sách Places](https://developers.google.com/maps/documentation/places/web-service/policies) và [điều khoản Maps](https://cloud.google.com/maps-platform/terms); ranh giới xử lý được chọn theo hướng thận trọng. Cần review điều kiện chính xác theo tài khoản/khu vực.

API riêng tư dùng `Cache-Control:no-store`; chính sách same-origin/CORS/CSRF trong LLD identity. Secret từ kho server, không lấy từ dump repo/env vào log. Che dữ liệu cả trong exception/debug/trace. Trước công khai, chủ dự án ghi phiên bản chính sách/đầu mối/cơ sở pháp lý/vị trí dữ liệu/đơn vị xử lý phụ/cookie, thời hạn thật, SLA xóa, quyền/ghi công và luồng đồng thuận. Thời hạn vận hành đề xuất không phải tuyên bố đã tuân thủ pháp luật.
