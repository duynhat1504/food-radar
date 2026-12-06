# LLD 05 — Định danh, bảo mật phiên và tranh chấp

Trạng thái: **Accepted v1** ngày 04-12-2026, giữ ý định bảo mật v1 đã chấp thuận nhưng làm rõ trạng thái family và kết quả replay đã commit. [Schema](../design/schema.sql) và [API](../../openapi.yaml) là nguồn chuẩn.

## Trách nhiệm, interface và dữ liệu

Identity sở hữu register/login/refresh/logout và các bảng users/session_families/refresh_sessions. Contract gồm CurrentUserProvider, CurrentAccountReader, AccountMutationGuard và AccountDeletionOperations. Chỉ trả tóm tắt/ID bất biến, không đưa JPA entity, hash mật khẩu/token hay Spring Authentication ra ngoài. Các lớp: IdentityUseCases, TokenIssuer/Verifier, PasswordHasher, FamilyRepository, RefreshRotationService, CsrfPolicy. Vai trò mặc định USER; chỉ cấp OPERATOR qua thao tác chủ dự án được review, không lấy từ body đăng ký.

Mật khẩu 15..128 ký tự Unicode; chuẩn hóa NFC nhất quán lúc đăng ký/đăng nhập, không trim/chuyển chữ thường, không bắt buộc kết hợp loại ký tự. Từ chối mật khẩu phổ biến/đã lộ/gắn ngữ cảnh bằng blocklist cục bộ có giới hạn và cập nhật; không gửi plaintext cho bên thứ ba. Hỗ trợ passphrase, paste và trình quản lý mật khẩu. Argon2id ban đầu tối thiểu 19 MiB, t=2,p=1 theo [OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html); benchmark CPU/RAM rồi tăng tham số nếu đủ tài nguyên, semaphore cố định 4 khi test. Lưu thuật toán/phiên bản/salt và rehash sau đăng nhập thành công khi chính sách đổi. Không buộc đổi mật khẩu định kỳ khi chưa có sự cố. Đăng nhập sai trả 401 chung; đăng ký email trùng trả 409 vẫn có rủi ro dò email, được giảm bằng giới hạn, không tuyên bố hết rò rỉ.

## Hợp đồng token và request

Access JWT RS256, danh sách cho phép của kid/issuer/audience/algorithm; kiểm tra sub/sid/iat/nbf/exp/jti, TTL 15 phút, lệch đồng hồ≤60 giây. Khóa ký nằm trong kho bí mật, duy trì chồng lấn tới hết TTL token; không tin `alg` từ header không đáng tin. Mọi request đã xác thực kiểm tra user đang hoạt động và family chưa bị thu hồi/hết hạn từ PostgreSQL chính qua join có chỉ mục; vai trò cũng kiểm tra tại đó. Không cache xác minh phiên trong Redis để bảo đảm request kế sau khi đăng xuất bị từ chối ngay, dù tốn thêm truy vấn DB. Authorization tùy chọn nhưng sai trên route cho khách trả 401. Lượt đọc đã được cấp phép trước khi thu hồi có thể kết thúc; không hứa hủy ngược thời gian.

Refresh token là 256 bit ngẫu nhiên mờ; lưu hash HMAC-SHA256 và hash_key_id, key ring có ngưỡng dùng cho xoay khóa trong tối đa 30 ngày family. Hạn family là tuyệt đối, không kéo dài khi refresh. Hàng family riêng là nguồn thu hồi có thẩm quyền cho mọi thế hệ. Giữ hash token đã tiêu thụ tới hết hạn family+24 giờ để phát hiện replay; chỉ xóa family sau khi dọn hàng con. Hash refresh không phải hash mật khẩu.

Cookie production: host-only `fr_refresh` Secure/HttpOnly/SameSite=Strict/Path=/api/v1/auth; `fr_csrf` Secure/SameSite=Strict/Path=/, JavaScript đọc được. CSRF double-submit có chữ ký gắn family và khóa server. Refresh/logout yêu cầu Origin khớp danh sách cho phép, header/cookie bằng nhau và HMAC hợp lệ. CSRF/Origin thiếu/sai trả 403; refresh thiếu/sai/hết hạn trả 401. Login/register cũng dùng chính sách Origin cùng nguồn cho trình duyệt; client không phải trình duyệt thiếu Origin chỉ được phép theo cấu hình API-client và phải test khi triển khai. CORS chỉ cho origin cụ thể, không wildcard credential. Endpoint nghiệp vụ khác chỉ nhận bearer, không nhận cookie-auth. Client chỉ giữ access token trong bộ nhớ. Phản hồi auth/riêng tư dùng `Cache-Control: no-store`.

## Thuật toán giao dịch và trình tự

Hash/kiểm tra mật khẩu ngoài giao dịch; khi login, khóa user rồi kiểm tra lại trạng thái hoạt động và hash hiện tại trước khi tạo family/token. Refresh tra sơ bộ hash token, sau đó khóa user → family → token và kiểm tra lại mọi trạng thái. Token hợp lệ: tiêu thụ token cũ, thêm thế hệ+1, commit, cấp cookie/JWT. Token đã tiêu thụ: đánh dấu family bị thu hồi, trả kết quả REPLAY có kiểu mà không throw trong transactional service; commit rồi API ánh xạ thành 401. Commit DB thất bại thì không gửi cookie mới dùng được. Mất phản hồi thành công có thể khiến lần refresh sau thu hồi family: client tuần tự hóa refresh giữa các tab và đăng nhập lại khi kết quả không chắc chắn. Không có grace window trả lại token xoay cũ.

```mermaid
sequenceDiagram
    participant C as Client
    participant A as Identity API
    participant T as Transaction service
    participant DB as PostgreSQL
    C->>A: refresh cookie + Origin/CSRF
    A->>T: request đã xác minh
    T->>DB: khóa user/family/token
    alt token đã tiêu thụ
        T->>DB: thu hồi family rồi commit
        T-->>A: REPLAY
        A-->>C: 401 và xóa cookie
    else token mới
        T->>DB: tiêu thụ + thế hệ tiếp theo, commit
        T-->>A: kết quả token đã commit
        A-->>C: 200 + cookie mới
    end
```

Logout khóa user/family, thu hồi rồi xóa cookie đúng Path sau commit. Family hợp lệ nhưng đã thu hồi có thể trả 204; cookie mờ sai trả 401. Xóa tài khoản theo thứ tự user trước và xóa token/family/user qua contract identity. Mặc định READ COMMITTED; FK/unique là phòng tuyến cuối; không REQUIRES_NEW/tự gọi transactional; không I/O ngoài trong giao dịch. Đo sự tranh chấp khóa khi một user phát sinh nhiều việc trước khi nới ngữ nghĩa xóa để giảm độ trễ.

## Lỗi, cấu hình và nghiệm thu test

400 cho cấu trúc/mật khẩu, 401 cho auth/replay, 403 cho Origin/CSRF/quyền operator, 409 cho email trùng, 429 cho giới hạn client, 503 cho DB/limiter. Lỗi không chứa SQL/mật khẩu/email/token. Bộ đếm replay có nhãn hữu hạn. T-AUTH-01 kiểm tra độ dài 14/15/128/129, NFC/blocklist, race unique, claim/chữ ký/kid và leo quyền; T-AUTH-02 dùng các connection PostgreSQL độc lập/barrier cho refresh đôi, refresh/logout/delete và lỗi commit. Xác nhận family trong DB đã thu hồi sau HTTP 401. T-DELETE-01 bảo đảm không còn token/yêu thích/preference sau xóa đã commit. Các test bảo mật/giao dịch mới là kế hoạch, chưa chạy trong công việc tài liệu này.
