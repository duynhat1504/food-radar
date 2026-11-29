# FoodRadar — LLD 06: Profile và xóa tài khoản

> **Trạng thái:** Được chủ dự án chấp thuận · Giai đoạn 1B · Theo [OpenAPI](../openapi.yaml), [05-identity-security.md](05-identity-security.md), [08-database-design.md](08-database-design.md).

## 1. Ca sử dụng và dữ liệu

`profile.api` sở hữu `GET /users/me`, `DELETE /users/me`, `GET/PUT /users/me/preferences`; module sở hữu duy nhất `user_preferences`. `GET /me` gọi `identity.contract.CurrentAccountReader` để lấy `id,email,createdAt`, ánh xạ `UserProfile`, không đọc `users` bằng repository profile. Preferences lấy `userId` từ `CurrentUserProvider`, không từ body/path. Tìm kiếm v1 không tự đọc tùy chọn đã lưu; thêm cá nhân hóa sau này cần contract và thay đổi được duyệt.

`PUT` là **thay thế** toàn bộ tùy chọn theo OpenAPI; trường bỏ qua trở thành giá trị mặc định rỗng/null theo mô hình đã chốt khi implement. Chỉ nhận `favoriteCuisines` và `dietaryPreferences` tối đa 20 giá trị duy nhất, mỗi chuỗi tối đa 40 ký tự, `maxBudgetVnd` 0–10.000.000 nếu có. Trim/normalize và từ chối trùng sau normalize; không lưu thuộc tính Google hoặc GPS. GET khi chưa có dòng trả object tùy chọn rỗng theo contract, không 404.

## 2. Giao dịch xóa

```text
DELETE /api/v1/users/me {confirmation: DELETE_MY_ACCOUNT}
  -> xác thực bearer, kiểm body (sai -> 400)
  -> @Transactional, khóa users(id) FOR UPDATE; xác nhận ACTIVE
  -> favorites.contract.FavoritesDataRemoval.removeAllForUser(userId)
  -> xóa user_preferences do profile sở hữu
  -> identity.contract.AccountDeletionOperations.deleteAuthenticatedAccount(userId)
       thu hồi/xóa refresh_sessions, xóa users
  -> commit, rồi HTTP 204 và xóa auth cookies nếu có
```

Không gọi Google/HTTP trong giao dịch. Các module tham gia cùng transaction manager; không `REQUIRES_NEW`, không gọi repository module khác. FK `ON DELETE RESTRICT` giúp bắt lỗi thiếu cleanup. Lỗi giữa chừng rollback tất cả. Các mutation khác cùng user khóa dòng `users` trước nên không tạo favorite/preferences/session mới sau khi xóa. JWT cũ không qua kiểm user/family còn hoạt động. 204 xác nhận xóa trên DB chính; backup/audit kỹ thuật tuân chính sách retention công khai chưa chốt, không tuyên bố mọi bản sao biến mất tức thì.

## 3. Lỗi và kiểm thử

Thiếu/sai token hoặc user không còn hợp lệ → 401; body xác nhận sai → 400; thành công → 204 theo OpenAPI. Lỗi DB → rollback và 5xx chung, không trả 204. `AccountDeletionOperations` tự kiểm caller/current user; ArchUnit giới hạn phụ thuộc tĩnh vào `profile.application`, kiểm thử runtime bảo vệ thêm.

Testcontainers kiểm xóa đủ users/sessions/preferences/favorites, rollback khi lỗi ở từng bước, concurrent favorite/refresh/PUT so với delete, FK RESTRICT, JWT cũ 401. Kiểm PUT replacement, allowlist, duplicate, budget bounds và hai user tách biệt. Chính sách backup/retention và xử lý yêu cầu pháp lý cần chủ dự án phê duyệt trước public release.
