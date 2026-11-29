# FoodRadar — LLD 05: Identity và bảo mật phiên

> **Trạng thái:** Được chủ dự án chấp thuận · Giai đoạn 1B · Theo [OpenAPI](../openapi.yaml), [ADR-001](../adr/0001-modular-monolith.md) và [08-database-design.md](08-database-design.md). Các thời hạn/chính sách vận hành cần được cấu hình theo môi trường trước production.

## 1. Ranh giới và endpoint

`identity.api` sở hữu register/login/refresh/logout. `identity.contract.CurrentUserProvider` cung cấp user ID cho profile/favorites; `CurrentAccountReader` cung cấp `id,email,createdAt` cho `GET /users/me`; `AccountDeletionOperations` chỉ phục vụ bộ điều phối xóa của profile. Không trả entity JPA, refresh token hoặc Spring `Authentication` qua contract. Google Search/Details cho khách không cần identity.

```java
// Các kiểu public nằm trong các tệp riêng thuộc com.foodradar.identity.contract.
interface CurrentUserProvider { UUID requireUserId(); }
interface CurrentAccountReader { AccountSummary requireCurrentAccount(); }
record AccountSummary(UUID id, String email, Instant createdAt) {}
interface AccountDeletionOperations { void deleteAuthenticatedAccount(UUID userId); }
```

| Endpoint | Kiểm tra | Kết quả |
|---|---|---|
| POST `/auth/register` | email hợp lệ, mật khẩu 15–128, normalized unique, không nằm trong blocklist | 201 `UserProfile`; unique race → 409; mật khẩu bị chặn → 400 |
| POST `/auth/login` | mật khẩu so với adaptive hash, trạng thái ACTIVE | 200 access JWT + refresh/CSRF cookies; thông báo 401 chung |
| POST `/auth/refresh` | cookie, Origin, CSRF, hash token, expiry và replay | 200 JWT mới + cookie xoay vòng; lỗi 401/403 theo OpenAPI |
| POST `/auth/logout` | cookie, Origin, CSRF | 204 sau thu hồi họ phiên và xóa cookies; lỗi 401/403 theo OpenAPI |

Mật khẩu đăng ký dài 15–128 ký tự; giới hạn 128 là mức tối đa hiện tại của OpenAPI và vượt mức tối thiểu 64 ký tự cần hỗ trợ cho passphrase. Đếm Unicode code point nhất quán giữa client/server; chấp nhận ký tự ASCII in được, dấu cách và Unicode sau NFC normalization. Không trim, lowercase hoặc thay đổi password trước khi xác thực/hash. Không áp quy tắc bắt buộc phải có chữ hoa, chữ thường, số hay ký tự đặc biệt. Server so toàn bộ mật khẩu mới với blocklist gồm mật khẩu phổ biến/dễ đoán, giá trị bị lộ đã biết và biến thể theo ngữ cảnh như tên dịch vụ/email; nếu bị chặn trả lỗi validation an toàn, không ghi password vào log. Blocklist là danh sách hữu hạn/nguồn được cập nhật có kiểm soát; không gửi password chưa hash tới dịch vụ bên thứ ba.

Giao diện hỗ trợ password manager, autofill và paste; không chặn paste. Có thể hiển thị password-strength meter để hướng dẫn, nhưng không thay blocklist hoặc áp thêm composition rules. Không bắt đổi password định kỳ; buộc đổi khi có bằng chứng compromise. Login có rate limit và thông báo lỗi chung để tránh dò email. Chọn `DelegatingPasswordEncoder` với Argon2id cho mật khẩu mới, salt ngẫu nhiên và tham số bộ nhớ/thời gian được benchmark trên máy triển khai khi bootstrap; lưu mã thuật toán cùng hash để nâng cấp sau này. Kiểm tính tương thích thư viện theo phiên bản Spring Security được chọn, không dùng hash SHA-256 đơn thuần cho mật khẩu. Không ghi email tồn tại/không tồn tại khác nhau trong thông báo đăng nhập; rate limit theo IP/tài khoản dạng băm, không log mật khẩu. Xem [Password Storage của Spring Security](https://docs.spring.io/spring-security/reference/features/authentication/password-storage.html).

## 2. Access JWT

Chọn RS256 với key ID `kid`, khóa riêng trong secret store và khóa công khai cho verifier; không dùng `alg=none` hoặc tin thuật toán từ token. Claims tối thiểu: `iss`, `aud`, `sub` (UUID user), `sid` (UUID family), `iat`, `nbf`, `exp`, `jti`. Đề xuất TTL 15 phút; clock skew tối đa 60 giây. Verifier cố định issuer/audience/algorithm, kiểm chữ ký/thời gian, sau đó kiểm `users.status` và họ phiên còn hoạt động cho endpoint cần xác thực. Bước DB này làm logout/xóa tài khoản có hiệu lực ngay cả khi JWT chưa hết hạn; chi phí truy vấn cần đo và index. Giữ access token trong bộ nhớ client, không lưu ở localStorage theo thiết kế này. Xem [Spring Security JWT Resource Server](https://docs.spring.io/spring-security/reference/servlet/oauth2/resource-server/jwt.html).

Khóa ký luân chuyển có overlap kiểm chứng token cũ đến hết TTL; mất khóa/không xác thực được trả 401. Chỉ public endpoint của Google discovery được phép bỏ kiểm tra auth. Tầng application vẫn kiểm tra ownership cho favorites/preferences, không suy ra quyền từ khả năng inject bean.

## 3. Refresh token, cookie và CSRF

Refresh token opaque 256 bit từ CSPRNG; DB chỉ lưu HMAC-SHA-256 của token bằng khóa server, so sánh không làm lộ token. Đề xuất phiên tối đa 30 ngày tính từ lần login, `expires_at` không kéo dài vô hạn khi rotate. `family_id` cố định; mỗi lần refresh thêm generation và tiêu thụ token cũ trong cùng giao dịch theo [08](08-database-design.md). Token cũ dùng lại → thu hồi cả family, trả 401; hai refresh đồng thời có thể khiến client phải đăng nhập lại, không trả cùng token hai lần.

Cookie production: `fr_refresh` có `Secure`, `HttpOnly`, `SameSite=Strict`, `Path=/api/v1/auth`; `fr_csrf` có `Secure`, JavaScript đọc được, `Path=/` để SPA ở trang gốc đọc và chép vào header. Triển khai frontend/backend cùng origin; nếu topology khác, phải quyết định lại SameSite, CORS, cookie domain và CSRF trước deploy. Refresh/logout bắt buộc Origin nằm trong allowlist chính xác và `X-CSRF-Token` trùng cookie CSRF, đồng thời token CSRF được HMAC gắn với `family_id` và secret server. Thiếu/sai Origin hoặc CSRF → 403; refresh cookie thiếu/sai/hết hạn → 401. Xóa từng cookie với đúng Path/SameSite/Secure đã đặt khi logout. Không đặt refresh token trong JSON, URL, log hay metric label.

## 4. Concurrency và lỗi

Mọi mutation của user lấy khóa dòng `users` trước session theo thứ tự chung. Login kiểm trạng thái lại dưới khóa trước tạo family; refresh lấy user rồi session, thu hồi family khi phát lại; logout khóa user rồi thu hồi family; xóa tài khoản khóa user trước dọn dữ liệu. Nếu user bị xóa trong khi refresh, một giao dịch thắng khóa, giao dịch sau trả 401; không tạo session mồ côi. Cookie chỉ được phát hành sau commit; lỗi DB không trả token/cookie như một phiên đã tồn tại.

`401` cho thiếu/sai token, tài khoản không hoạt động hoặc replay. `403` cho CSRF/Origin của refresh/logout. `409` cho email trùng khi register, không dùng thông báo login để tiết lộ email. Lỗi DB ngoài các conflict đã biết là 5xx có request ID, không trả chi tiết SQL. JWT không thay thế kiểm tra quyền sở hữu của use case.

## 5. Kiểm thử và nghiệm thu

- Register: biên 14/15/128/129 ký tự, Unicode/NFC, password manager paste, không composition rules, blocklist phổ biến/compromised/contextual, không ghi password; login: chuẩn hóa email, unique race, thông báo chung, hash không phải plaintext.
- JWT: chữ ký, `kid`, `iss/aud`, thời gian, `sid`, revoked family, user disabled/deleted.
- Refresh: xoay vòng một lần, replay, hai request đồng thời, expiry, logout và xóa tài khoản chạy đồng thời; DB không lưu token gốc.
- CSRF/Origin/cookie flags: 401/403 đúng contract; logout xóa cookie và vô hiệu JWT cũ qua `sid`.
- Kết quả chỉ là tiêu chí thiết kế; chưa có Spring Boot code hoặc kiểm thử chạy thực tế.
