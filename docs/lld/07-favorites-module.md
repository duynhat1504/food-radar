# FoodRadar — LLD 07: Favorites

> **Trạng thái:** Được chủ dự án chấp thuận · Giai đoạn 1B · Theo [OpenAPI](../openapi.yaml), [ADR-003](../adr/0003-postgresql-primary-database.md), [08-database-design.md](08-database-design.md).

## 1. Quyền sở hữu và dữ liệu

`favorites.api` sở hữu `GET/POST /favorites`, `DELETE /favorites/{favoriteId}`; `favorites.contract.FavoritesDataRemoval` chỉ cho bộ điều phối xóa tài khoản. Bảng `favorite_places` chứa `id,user_id,provider,provider_place_id,created_at`. Với Google, ID là opaque; tuyệt đối không lưu displayName, rating, review, tọa độ, ảnh hoặc payload. `FOODRADAR_OWNED` là tham chiếu ID nội bộ nhưng không biến dữ liệu Google thành owned. Listing không hydrate chi tiết Google; client gọi endpoint Details khi người dùng mở mục.

```java
// com.foodradar.favorites.contract; public trong tệp Java riêng khi triển khai.
interface FavoritesDataRemoval { void removeAllForUser(UUID userId); }
```

## 2. Ca sử dụng

| Thao tác | Hành vi | Kết quả |
|---|---|---|
| GET | Lấy `userId` từ identity; `WHERE user_id=:currentUser`, sắp `created_at DESC,id DESC` | 200 mảng tham chiếu, 401 nếu chưa xác thực |
| POST | Validate provider enum và ID 1–255; khóa user ACTIVE, chèn `(userId,provider,providerPlaceId)` | 201 `Favorite` + Location; trùng 409; 400/401 |
| DELETE | Khóa user, `DELETE WHERE id=:id AND user_id=:currentUser` | 204 nếu xóa một dòng; 404 nếu không có hoặc thuộc người khác; 401 |
| `removeAllForUser` | Gọi trong giao dịch xóa tài khoản, xóa theo user ID | Không tạo endpoint HTTP; lặp lại an toàn khi dọn dẹp |

Không gọi Google để kiểm Place ID khi lưu; tham chiếu có thể hết hạn và Details sau này trả 404. Không trả thông tin sở hữu của user khác qua khác biệt lỗi. `Location` chỉ trỏ tới favorite vừa tạo, không tới Google URL.

## 3. Concurrency và lỗi

Unique `(user_id,provider,provider_place_id)` ở DB là nguồn quyết định. Hai POST trùng đồng thời: một 201, một 409 từ constraint `uq_favorite_reference`; không phụ thuộc pre-check. Khóa `users` trước mutation bảo đảm không chen thêm sau xóa tài khoản, theo thứ tự khóa ở [08](08-database-design.md). DELETE đồng thời cùng ID: một 204, một 404. Lỗi SQL constraint khác không bị ánh xạ chung thành 409. Giao dịch cleanup tham gia transaction profile, không commit riêng.

## 4. Kiểm thử nghiệm thu

Testcontainers kiểm unique race, hai user cùng lưu một Place ID, ownership GET/DELETE, delete đồng thời, rollback xóa tài khoản và schema không có trường Google payload. Contract test xác nhận 201/204/400/401/404/409, Location, thứ tự list và không gọi Google lúc list/save.
