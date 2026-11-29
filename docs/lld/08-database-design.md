# FoodRadar — LLD 08: PostgreSQL và Flyway

> **Trạng thái:** Được chủ dự án chấp thuận · Giai đoạn 1B · **Nguồn chuẩn:** [ADR-003](../adr/0003-postgresql-primary-database.md), [ADR-004](../adr/0004-google-places-provider.md), [OpenAPI](../openapi.yaml). Đây là DDL thiết kế để đưa vào Flyway khi khởi tạo Spring Boot, chưa phải migration đã chạy.

## 1. Quyền sở hữu và phạm vi

Một PostgreSQL, một transaction manager. `identity` sở hữu `users`, `refresh_sessions`; `profile` sở hữu `user_preferences`; `favorites` sở hữu `favorite_places`. Module khác chỉ truy cập qua `contract`, không dùng repository hoặc SQL của chủ sở hữu. Không có bảng Google payload, lịch sử GPS, interaction hay owned places trong schema mặc định. PostgreSQL dùng UTC `timestamptz`; ứng dụng tự cấp UUID. Flyway quản lý DDL, production đặt Hibernate `ddl-auto=validate`.

## 2. Danh mục migration đề xuất

| Tệp khi bootstrap | Nội dung | Điều kiện |
|---|---|---|
| `src/main/resources/db/migration/V1__identity.sql` | `users`, `refresh_sessions`, index và constraint | MVP |
| `src/main/resources/db/migration/V2__profile.sql` | `user_preferences` | MVP |
| `src/main/resources/db/migration/V3__favorites.sql` | `favorite_places` | MVP |
| `docs/lld/` (phác thảo `V4__owned_places.sql`) | PostGIS, dữ liệu sở hữu và provenance | Chưa đặt trong `db/migration`; chỉ đưa vào Flyway active path sau khi duyệt giấy phép |

Không sửa migration đã phát hành: tạo `Vn+1` để thay đổi. Không dùng repeatable migration cho dữ liệu cá nhân hoặc seed quán giả. Chạy migration từ DB rỗng và từ bản trước trong CI; sao lưu và thử khôi phục trước rollout có dữ liệu thật.

## 3. `V1__identity.sql` — DDL đề xuất

```sql
CREATE TABLE users (
    id UUID PRIMARY KEY,
    email_normalized VARCHAR(254) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    status VARCHAR(16) NOT NULL DEFAULT 'ACTIVE',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_users_email UNIQUE (email_normalized),
    CONSTRAINT ck_users_status CHECK (status IN ('ACTIVE', 'DISABLED')),
    CONSTRAINT ck_users_email_nonblank CHECK (length(btrim(email_normalized)) > 0)
);

CREATE TABLE refresh_sessions (
    id UUID PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
    family_id UUID NOT NULL,
    generation INTEGER NOT NULL CHECK (generation >= 0),
    token_hash BYTEA NOT NULL,
    hash_key_id VARCHAR(32) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    expires_at TIMESTAMPTZ NOT NULL,
    consumed_at TIMESTAMPTZ,
    revoked_at TIMESTAMPTZ,
    CONSTRAINT uq_refresh_token_hash UNIQUE (token_hash),
    CONSTRAINT uq_refresh_family_generation UNIQUE (family_id, generation),
    CONSTRAINT ck_refresh_expiry CHECK (expires_at > created_at)
);
CREATE INDEX ix_refresh_user_family ON refresh_sessions(user_id, family_id);
CREATE INDEX ix_refresh_expiry ON refresh_sessions(expires_at);
```

`token_hash` là HMAC-SHA-256 của token ngẫu nhiên 256 bit với khóa server, không lưu token gốc. `hash_key_id` cho phép xác minh bằng khóa hiện hành và khóa cũ trong cửa sổ chuyển khóa (tối đa tuổi thọ refresh), rồi loại khóa cũ; không thử một tập khóa vô hạn. `family_id` cũng là `sid` trong JWT, cố định qua các lần xoay vòng. Lưu các dòng đã tiêu thụ đến hết cửa sổ phát hiện phát lại; job xóa phiên hết hạn phải dùng thời hạn lưu giữ đã duyệt, không xóa ngay token vừa tiêu thụ. Hash/khóa được quản lý theo [05-identity-security.md](05-identity-security.md). `email_normalized` chuẩn hóa ở ứng dụng rồi dùng unique constraint; không đặt kỳ vọng collation tự làm việc đó.

## 4. `V2__profile.sql` và `V3__favorites.sql`

Nội dung `V2__profile.sql`:

```sql
CREATE TABLE user_preferences (
    user_id UUID PRIMARY KEY REFERENCES users(id) ON DELETE RESTRICT,
    favorite_cuisines TEXT[] NOT NULL DEFAULT '{}',
    dietary_preferences TEXT[] NOT NULL DEFAULT '{}',
    max_budget_vnd INTEGER,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT ck_preferences_budget CHECK
        (max_budget_vnd IS NULL OR max_budget_vnd BETWEEN 0 AND 10000000),
    CONSTRAINT ck_preferences_cuisine_count CHECK (cardinality(favorite_cuisines) <= 20),
    CONSTRAINT ck_preferences_diet_count CHECK (cardinality(dietary_preferences) <= 20)
);
```

Nội dung `V3__favorites.sql`:

```sql
CREATE TABLE favorite_places (
    id UUID PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE RESTRICT,
    provider VARCHAR(32) NOT NULL,
    provider_place_id VARCHAR(255) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT ck_favorite_provider CHECK
        (provider IN ('GOOGLE_PLACES', 'FOODRADAR_OWNED')),
    CONSTRAINT ck_favorite_place_id CHECK (length(btrim(provider_place_id)) > 0),
    CONSTRAINT uq_favorite_reference UNIQUE (user_id, provider, provider_place_id)
);
CREATE INDEX ix_favorite_user_created ON favorite_places(user_id, created_at DESC, id DESC);
```

Mảng tùy chọn được giới hạn độ dài từng phần tử, trim và uniqueness ở tầng application theo OpenAPI; DB chỉ kiểm tra số phần tử. Nếu cần truy vấn từng tùy chọn hoặc ràng buộc mạnh hơn, tạo bảng con qua migration mới. `favorite_places` lưu opaque ID, không lưu tên, rating, tọa độ, ảnh hoặc JSON Google. FK `RESTRICT` buộc use case xóa gọi các module theo thứ tự; tránh cascade âm thầm qua ranh giới sở hữu.

## 5. Giao dịch và concurrency

Mặc định `READ COMMITTED`. Các thao tác thay đổi dữ liệu của một người dùng (tạo/refresh/logout phiên, PUT preferences, thêm/xóa favorites, xóa tài khoản) khóa dòng `users` bằng `SELECT ... FOR UPDATE`, kiểm tra `status='ACTIVE'`, rồi mới sửa bảng thuộc module. Thứ tự khóa toàn hệ thống là **users → refresh_sessions → user_preferences/favorite_places**. Với đăng nhập, xác thực mật khẩu trước giao dịch; sau đó khóa user và xác minh lại trạng thái. Đọc bình thường không giữ khóa qua HTTP ngoài.

Xoay vòng refresh: tra hash để biết `user_id` (chưa khóa), khóa `users`, khóa dòng token `FOR UPDATE`, kiểm tra chưa tiêu thụ/thu hồi/hết hạn, đánh dấu `consumed_at`, chèn generation tiếp theo, commit rồi trả cookie. Nếu token đã tiêu thụ, thu hồi mọi phiên cùng `(user_id, family_id)`, commit rồi trả 401. Hai refresh đồng thời dùng token cũ: một thành công, lời gọi còn lại bị coi là phát lại và vô hiệu hóa cả họ phiên; client phải đăng nhập lại. Unique `(family_id,generation)` và hash là lớp bảo vệ cuối. Không tự động retry lỗi unique/serialization như thể refresh thành công.

Thêm favorite: khóa user trước, chèn trực tiếp; `uq_favorite_reference` quyết định khi đồng thời, SQLSTATE `23505` của constraint này ánh xạ 409, không dựa vào truy vấn trước insert. PUT preferences dùng upsert dưới khóa user để hai cập nhật cùng người dùng tuần tự; lần ghi cuối thắng theo thứ tự lấy khóa, không cam kết optimistic version cho API hiện tại.

Xóa tài khoản: `profile.application.DeleteMyAccountUseCase` mở một `@Transactional`, khóa user, gọi `favorites.contract` xóa favorites, xóa preferences, gọi `identity.contract` thu hồi/xóa sessions rồi xóa user. Các lời gọi tham gia giao dịch hiện tại, không `REQUIRES_NEW`; chỉ trả 204 **sau commit**. Lỗi bất kỳ rollback toàn bộ. FK `RESTRICT` ngăn xóa user trước khi dọn xong. Bản sao lưu, audit kỹ thuật và thời gian giữ bản sao cần chính sách công khai ở Giai đoạn 1B trước release; 204 chỉ tuyên bố đã xóa trên DB chính.

## 6. Nguồn sở hữu tương lai

Phác thảo `V4__owned_places.sql` chỉ được duyệt khi có dataset hợp pháp. Không đặt một tệp `V4__...` trong thư mục Flyway tự quét trước khi quyết định bật nguồn:

```sql
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE TABLE owned_places (
    id UUID PRIMARY KEY,
    display_name VARCHAR(255) NOT NULL,
    location GEOGRAPHY(Point, 4326) NOT NULL,
    place_type VARCHAR(32) NOT NULL,
    rating NUMERIC(2,1),
    user_rating_count INTEGER,
    open_now BOOLEAN,
    open_status_checked_at TIMESTAMPTZ,
    origin VARCHAR(64) NOT NULL,
    license_reference VARCHAR(255) NOT NULL,
    permitted_use VARCHAR(255) NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT ck_owned_rating CHECK (rating IS NULL OR rating BETWEEN 0 AND 5),
    CONSTRAINT ck_owned_review_count CHECK (user_rating_count IS NULL OR user_rating_count >= 0),
    CONSTRAINT ck_owned_origin CHECK (origin <> 'GOOGLE_PLACES')
);
CREATE INDEX ix_owned_location ON owned_places USING GIST(location);
```

`origin`, giấy phép và phạm vi sử dụng còn cần mô hình provenance chi tiết và review pháp lý; constraint trên chỉ là chốt kỹ thuật phụ, không chứng minh quyền sử dụng. Truy vấn `ST_DWithin(location, ST_SetSRID(ST_MakePoint(:longitude,:latitude),4326)::geography, :radiusMeters)` trong mét, `ST_Distance` cho ứng viên sở hữu; `ST_MakePoint` nhận kinh độ trước vĩ độ. Không nhập dữ liệu Google qua migration này. Feature flag `OWNED_DATA` tắt đến khi migration, provenance và kiểm thử release đều đạt. Synthetic fixture chỉ seed trong test profile, không qua Flyway production.

## 7. Kiểm chứng

- Flyway migrate DB trống và nâng cấp từ bản trước; chạy lại không sửa checksum.
- Testcontainers xác nhận unique email/favorite/token, CHECK/FK, rollback xóa tài khoản và race refresh/favorite/delete.
- Kiểm tra schema không có cột Google payload; xem query plan/index khi có workload thật.
- Kiểm thử đồng thời phải xác nhận thứ tự khóa và không giữ giao dịch DB trong lúc gọi Google.
