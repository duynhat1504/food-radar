# FoodRadar — LLD 09: Validation và contract lỗi API

> **Trạng thái:** Được chủ dự án chấp thuận · Giai đoạn 1E · [OpenAPI](../openapi.yaml) là nguồn chuẩn cho endpoint, payload và status. Bảng này cụ thể hóa mapping, không thêm endpoint.

## 1. Phản hồi lỗi chung

`{code,message,requestId,fieldErrors?}` theo schema `Error`; `requestId` là UUID được tạo/chuẩn hóa tại biên, trả trong lỗi và log tương quan. Không trả stack trace, SQL, token, key, raw payload Google, tọa độ chính xác. `fieldErrors` chỉ tên trường và thông báo an toàn. Tầng `api` ánh xạ typed failure; domain/application không trả `ResponseEntity` hoặc Google error body.

## 2. Ma trận validation tìm kiếm

| Trường/tổ hợp | Kiểm tra | HTTP |
|---|---|---|
| JSON sai, trường lạ (`additionalProperties=false`), kiểu sai | Transport/schema | 400 `INVALID_SEARCH_REQUEST` |
| `latitude` ngoài [-90,90], `longitude` ngoài [-180,180], `radiusMeters` không nguyên/ngoài [100,10000] | Transport/field | 400 `INVALID_SEARCH_REQUEST` |
| `query` gốc >120 trước trim, `placeType` ngoài `restaurant/cafe/bakery`, enum source/ranking sai | Transport/field | 400 `INVALID_SEARCH_REQUEST` |
| Google có query không trống + type tường minh | SourcePolicy | 422 `UNSUPPORTED_FILTER_FOR_SOURCE` |
| Google gửi `minRating`/`minUserRatingCount` hoặc `openNow=true` | SourcePolicy | 422, 0 provider calls |
| Google chọn mode khác `PROVIDER_ORDER`; Owned chọn `PROVIDER_ORDER` | SourcePolicy | 422 |
| Owned query+type nhưng dataset thiếu trường được phép/index | SourcePolicy | 422 |
| `OWNED_DATA` chưa bật, thiếu giấy phép/dataset | Feature/provenance gate | 503 `OWNED_SOURCE_UNAVAILABLE`, không fallback |

`minRating` phải ở [1,5], `minUserRatingCount>=0`; malformed values 400 trước source-policy 422. `openNow=false` là hợp lệ với Google vì không áp dụng lọc. Query thiếu/null/trống sau trim chọn Nearby. Không coi source unavailable là kết quả 200 rỗng; 200 rỗng chỉ khi nguồn hoạt động và truy xuất không có ứng viên.

## 3. Mapping lỗi theo operation

| Tình huống | HTTP/code | Hành vi |
|---|---|---|
| Thiếu/sai access JWT, user/session bị thu hồi | 401 `UNAUTHORIZED` | Không lộ user tồn tại |
| Refresh/logout thiếu hoặc sai Origin/CSRF | 403 `CSRF_VALIDATION_FAILED` | Theo OpenAPI auth operations |
| Register email trùng; favorite trùng | 409 `CONFLICT` hoặc mã cụ thể ổn định | Constraint DB quyết định race |
| Register password <15 hoặc >128 ký tự | 400 `INVALID_PASSWORD` | Validation trước khi tạo user |
| Register password trong blocklist | 400 `PASSWORD_NOT_ALLOWED` | Thông báo hướng dẫn chọn password khác; không tiết lộ danh sách blocklist |
| Login vượt rate limit | 429 `CLIENT_RATE_LIMITED` + `Retry-After` nếu có | Không phân biệt email có tồn tại hay không |
| DELETE account confirmation sai | 400 `INVALID_CONFIRMATION` | Không bắt đầu cleanup |
| DELETE account token/user không hợp lệ | 401 `UNAUTHORIZED` | Không trả 403/404 cho operation này |
| Favorite ID không có/không thuộc user; Place Details không giải được | 404 `NOT_FOUND` | Không tiết lộ chủ sở hữu |
| FoodRadar rate limit | 429 `CLIENT_RATE_LIMITED` + `Retry-After` nếu có | Không gọi Google |
| Google quota/429 | 503 `PROVIDER_QUOTA_EXHAUSTED` | Không ánh xạ thành 429 client |
| Google key/config/flag | 503 `PROVIDER_CONFIGURATION_ERROR` / `PROVIDER_DISABLED` | Không retry |
| Google 5xx/response sai | 502 `PROVIDER_BAD_GATEWAY` | Không fake fallback |
| Google timeout | 504 `PROVIDER_TIMEOUT` | Hủy/chấm dứt trong deadline |
| Owned source unavailable | 503 `OWNED_SOURCE_UNAVAILABLE` | Không gọi Google/ranker |

Lỗi DB không xác định → 500 chung với requestId, rollback transaction. Không công bố mã 500 như một lỗi nghiệp vụ mới. Ghi SQLSTATE và constraint name chỉ ở kênh log nội bộ đã che dữ liệu, không đưa ra client. Mọi 400/422 phải xảy ra trước paid provider call. Các chi tiết auth 401/403 và logout phụ thuộc OpenAPI, kiểm thử contract phải so danh sách response của từng operation để không thêm status ngoài đặc tả.

## 4. Nghiệm thu

Kiểm bảng dữ liệu điều khiển cho từng dòng validation; assert status/code/body/requestId và outbound count. Test 401/403/404 không leak email/owner; Testcontainers cho 409, rollback; WireMock cho 502/503/504. Kiểm OpenAPI parser, operationId duy nhất và ví dụ lỗi khớp schema. Trạng thái thiết kế chưa phải kết quả kiểm thử đã chạy.
