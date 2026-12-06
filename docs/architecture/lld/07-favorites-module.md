# LLD 07 — Yêu thích và phân trang keyset

Trạng thái: **Accepted v1** ngày 04-12-2026, ADR-015. Module chỉ lưu tham chiếu và kiểm tra quyền sở hữu, không tự lấy nội dung địa điểm. Interface dọn công khai `FavoritesDataRemoval.removeAllForUser(userId)` chỉ dành cho điều phối profile.

## Đầu vào/đầu ra, dữ liệu và thuật toán

POST chỉ nhận provider và providerPlaceId mờ (1..255 ký tự). Các provider: GOOGLE_PLACES, FOODRADAR_OWNED, SYNTHETIC; loại cuối chỉ ở demo cô lập. Không hỏi provider lúc insert; ID mồ côi có thể trả 404 khi mở Details sau này. Constraint unique(user_id,provider,provider_place_id) quyết định trùng: một request 201, request sau 409. Tối đa 1000 mục/user (kiểm tra dưới khóa vòng đời); vượt ngưỡng trả 422 FAVORITE_LIMIT_REACHED. `Location` của insert thành công là ID tài nguyên, không phải một operation GET mới.

GET trả `{items,nextCursor}`, limit mặc định 20/tối đa 100, sắp xếp `created_at DESC,id DESC`. Cursor chứa cặp cuối và user phát hành, chữ ký HMAC, phiên bản và hạn 24 giờ; base64url mờ, không chứa email/token. Cursor sai/hết hạn/khác user trả 400. Predicate SQL `(created_at,id)<(:createdAt,:id)` cùng điều kiện user; lấy limit+1 để tạo nextCursor. Không dùng offset hoặc gọi Google Details hàng loạt. Bản thêm đồng thời có thể chỉ xuất hiện ở lần liệt kê mới; xóa làm trang ngắn hơn. Không hứa snapshot ổn định qua nhiều trang.

## Cấu trúc, trình tự và giao dịch

Controller → FavoritesUseCase → repository của chính module; identity cung cấp user hiện tại và mutation guard. Model gồm Reference/FavoritePage/CursorPayload, không có trường hiển thị Google.

```mermaid
sequenceDiagram
    participant U as Người dùng
    participant F as Favorites
    participant I as Identity
    participant DB as PostgreSQL
    U->>F: POST reference
    F->>I: khóa user đang hoạt động trong giao dịch chung
    F->>DB: kiểm tra ngưỡng rồi insert tham chiếu unique
    DB-->>F: commit hoặc xung đột constraint
    F-->>U: 201 / 409 / 422
```

DELETE dùng ID **và** user hiện tại; 204 nếu đã xóa, 404 nếu không có/thuộc người khác. Mọi mutation khóa user trước, giao dịch ngắn, việc dọn tham gia giao dịch profile. Lượt đọc dùng projection/chỉ mục `ix_favorite_page`, thường O(log N + kích thước trang), không có N+1 lấy Details. Không cần cache.

## Lỗi, cấu hình và nghiệm thu test

400 tham chiếu/cursor sai, 401 phiên sai, 404 khi xóa để che quyền sở hữu, 409 chỉ cho constraint unique có tên đúng, 422 vượt ngưỡng, 429 giới hạn, 503 DB. Không ánh xạ mọi SQLSTATE23505 thành xung đột favorite. T-FAV-01: race trùng, hai user cùng ID provider, timestamp bằng nhau, sửa cursor/cô lập user/hết hạn, thêm/xóa khi phân trang, ngưỡng 1000 và rollback xóa; xác nhận mọi operation favorite gọi Google 0 lần.
