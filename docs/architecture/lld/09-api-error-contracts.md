# LLD 09 — Hợp đồng API, lỗi và chuyển phiên bản

Trạng thái: **Accepted v1** ngày 04-12-2026, ADR-015. Trách nhiệm: xác thực đầu vào/tuần tự hóa/ánh xạ lỗi ở tầng truyền tải. Controller ánh xạ DTO vào use case của module mình; không viết SQL nghiệp vụ hoặc gọi provider trong controller. [OpenAPI](../../openapi.yaml) là nguồn chuẩn cho model/đầu vào/đầu ra; [v1 lưu trữ](../../history/openapi-v1.yaml) là hợp đồng lịch sử.

## Danh mục operation

| Operation | HTTP | Phân quyền | Giao dịch / tác dụng phụ | Retry/idempotency | Test |
|---|---|---|---|---|---|
| `register` | `POST /api/v1/auth/register` | Khách; kiểm tra bearer nếu gửi | Insert đăng ký; hash trước giao dịch | Email chuẩn hóa trùng 409; không retry mù | T-AUTH-01 |
| `login` | `POST /api/v1/auth/login` | Khách; kiểm tra bearer nếu gửi | Khóa user rồi tạo family/token | Lặp request tạo phiên riêng; không tự retry | T-AUTH-01 |
| `refreshSession` | `POST /api/v1/auth/refresh` | Refresh cookie + Origin/CSRF | Khóa user/family/token; commit kết quả replay có kiểu | Dùng một lần; không tự retry khi kết quả không chắc | T-AUTH-02 |
| `logout` | `POST /api/v1/auth/logout` | Refresh cookie + Origin/CSRF | Commit thu hồi family; xóa cookie | Family hợp lệ đã thu hồi có thể 204; cookie sai 401 | T-AUTH-02 |
| `getMe` | `GET /api/v1/users/me` | Bearer + tài nguyên của mình | Đọc identity có thẩm quyền | Đọc an toàn | T-SEC-01 |
| `deleteMe` | `DELETE /api/v1/users/me` | Bearer + tài nguyên của mình | Giao dịch xóa điều phối các module sở hữu | 204 khi đã commit; gọi lại với auth bị thu hồi trả 401 | T-DELETE-01 |
| `getPreferences` | `GET /api/v1/users/me/preferences` | Bearer + tài nguyên của mình | Đọc có phiên bản | Đọc an toàn | T-PREF-01 |
| `putPreferences` | `PUT /api/v1/users/me/preferences` | Bearer + tài nguyên của mình | Khóa user, so If-Match rồi cập nhật | Đọc lại khi 412; mất phản hồi thì đối chiếu bằng GET | T-PREF-01 |
| `searchPlaces` | `POST /api/v1/places/search` | Khách; kiểm tra bearer nếu gửi | Snapshot có giới hạn hoặc reserve chi phí trước cuộc gọi ngoài | POST truy vấn chỉ đọc trừ bộ đếm admission; retry có thể tốn phí | T-API-02 |
| `getPlaceDetails` | `GET /api/v1/places/{provider}/{placeId}` | Khách; kiểm tra bearer nếu gửi | Đọc metadata/cache hoặc reserve chi phí riêng | Retry Google có thể tốn phí; server không tự retry | T-GOOGLE-01 |
| `listFavorites` | `GET /api/v1/favorites` | Bearer + tài nguyên của mình | Projection keyset | Đọc an toàn; cursor hết hạn 24 giờ | T-FAV-01 |
| `addFavorite` | `POST /api/v1/favorites` | Bearer + tài nguyên của mình | Khóa user/insert unique | Trùng 409, đối chiếu danh sách | T-FAV-01 |
| `deleteFavorite` | `DELETE /api/v1/favorites/{favoriteId}` | Bearer + tài nguyên của mình | Khóa user/xóa theo chủ sở hữu | Lần đầu 204, không có 404 | T-FAV-01 |
| `listCategories` | `GET /api/v1/categories` | Khách; kiểm tra bearer nếu gửi | Đọc taxonomy có phiên bản | Đọc an toàn | T-DATA-01 |
| `createImportJob` | `POST /api/v1/import-jobs` | OPERATOR + quyền sở hữu creator/artifact | Giao dịch job + phiên bản staging | Idempotency-Key 30 ngày | T-JOB-01 |
| `getImportJob` | `GET /api/v1/import-jobs/{jobId}` | OPERATOR + quyền sở hữu creator/artifact | Projection theo creator | Đọc an toàn; poll mỗi 2 giây | T-JOB-01 |
| `retryImportJob` | `POST /api/v1/import-jobs/{jobId}/retry` | OPERATOR + quyền sở hữu creator/artifact | Khóa job/chuyển trạng thái | Lặp khi active trả 202 mà không reset | T-JOB-04 |

Mỗi operation có `x-policy` trong OpenAPI: module sở hữu, giao dịch, retry, phân trang, thiết kế giới hạn và test ID. Chỉ favorites phân trang keyset; search top-K không có cursor; taxonomy≤200 và job xem từng ID không cần phân trang. Giới hạn, timeout và lỗi 503 được khai báo cho mọi operation; quy tắc từng scope ở [LLD Redis](13-redis-design.md).

## Phân loại lỗi và thứ tự kiểm tra

**Pipeline đề xuất đã được chủ dự án phê duyệt ngày 06-12-2026 (06-12-2026):** giới hạn byte body → parse JSON strict (cấm key trùng) → object cấp cao → allowlist **hợp** các trường của mọi source → type/range/required/nullability của trường đã biết → kiểm tra credential đã gửi → tương thích trường với `sourceMode` → nguồn còn khả dụng → rate/admission → reserve ngân sách → thực thi. Dùng transport envelope/`JsonNode` giới hạn để tách hai tầng kiểm tra rồi map command có kiểu; không map thẳng vào DTO union khiến Jackson trả 400 trước khi phát hiện lỗi 422. OpenAPI `oneOf` + `additionalProperties:false` mô tả request hợp lệ, còn error mapper giữ quy tắc phân loại. Trường known sai kiểu **ưu tiên 400** dù cũng không tương thích source; credential sai ưu tiên 401 sau khi cấu trúc hợp lệ; nguồn disable 503 chỉ sau khi request hợp lệ. Mọi lỗi trước admission không gọi Google hoặc reserve ngân sách. Spike P0 kiểm chứng Jackson/schema validator và mapper 400/422 trên request mẫu; test HTTP T-API-02 ở P1/P4.

| Đầu vào | Kết quả |
|---|---|
| JSON lỗi cú pháp, key trùng, top-level khác object, trường lạ, sai kiểu, null cấm, latitude ngoài khoảng, OWNED_DATA thiếu datasetId | 400 |
| GOOGLE_DISCOVERY có datasetId đúng kiểu hoặc bộ lọc known nhưng không hỗ trợ | 422 |
| Trường known vừa sai kiểu vừa không hỗ trợ | 400 |
| Bearer tùy chọn đã gửi nhưng sai trên request cấu trúc hợp lệ | 401 |
| Nguồn bị disable trên request hợp lệ | 503 |
| Tìm kiếm hợp lệ không có ứng viên | 200 với mảng kết quả rỗng |

1. Giới hạn độ dài body/path/query và giải mã trường theo allowlist; JSON/kiểu/khoảng/trường lạ sai trả 400. Từ chối số không hữu hạn và null tường minh khi schema cấm.
2. Xác minh mọi credential được gửi; thiếu identity bắt buộc trả 401, identity hợp lệ nhưng sai role trả 403. Refresh/logout kiểm tra Origin/CSRF và trả 403 trước khi đổi token. Không tìm thấy tài nguyên thuộc người khác trả 404 để che quyền sở hữu.
3. Kiểm tra khả năng nguồn trả 422 nếu trường đã biết không tương thích nguồn đã chọn; khác với transport sai 400. Union request OpenAPI mô tả kết hợp hợp lệ; mapper lỗi runtime phải giữ phân biệt này thay vì biến mọi lỗi union thành 400.
4. Preferences thiếu precondition trả 428, khác phiên bản 412. Xung đột tài nguyên 409; quota/capacity theo bảng dưới. Mọi từ chối validation/nguồn xảy ra trước cuộc gọi trả phí.

| HTTP | Mã và ý nghĩa |
|---|---|
| 400 | INVALID_SEARCH_REQUEST, INVALID_PASSWORD, PASSWORD_NOT_ALLOWED, INVALID_CONFIRMATION, INVALID_CURSOR; fieldErrors an toàn |
| 401 | UNAUTHORIZED; bearer tùy chọn nhưng sai không được coi là khách |
| 403 | FORBIDDEN / CSRF_VALIDATION_FAILED; người không phải operator bị từ chối |
| 404 | NOT_FOUND; tài nguyên vắng hoặc thuộc người khác |
| 409 | CONFLICT, IDEMPOTENCY_CONFLICT, DATASET_IMPORT_IN_PROGRESS, INVALID_JOB_TRANSITION |
| 412 / 428 | PREFERENCE_VERSION_CONFLICT / PRECONDITION_REQUIRED |
| 422 | UNSUPPORTED_FILTER_FOR_SOURCE, SEARCH_TOO_BROAD, FAVORITE_LIMIT_REACHED |
| 429 | Chỉ CLIENT_RATE_LIMITED, Retry-After là giây nguyên ≥1 |
| 502 | PROVIDER_BAD_GATEWAY, kể cả phản hồi provider thiếu trường bắt buộc |
| 503 | OWNED_SOURCE_UNAVAILABLE, PROVIDER_DISABLED/CONFIGURATION_ERROR/QUOTA_EXHAUSTED/BUSY, LIMITER_UNAVAILABLE, SEARCH_CAPACITY_EXCEEDED, IMPORT_QUEUE_FULL, DATABASE_UNAVAILABLE |
| 504 | PROVIDER_TIMEOUT sau deadline có giới hạn |
| 500 | INTERNAL_ERROR cho lỗi bất ngờ, không lộ stack/SQL |

Body lỗi `{code,message,requestId,fieldErrors?,retryAfterSeconds?}`. Khi có Retry-After, giá trị trong body nếu có phải khớp. Tạo/kiểm tra UUID requestId mới ở ranh giới; không nhận ID tùy ý có thể chèn log. Search thành công rỗng 200 `[]` khác lỗi. Chỉ gửi cookie sau commit; xóa 204 chỉ khi DB chính đã xóa và commit; import 202 chỉ khi job đã commit. Schema phản hồi theo nguồn cấm trường dẫn xuất Google. Kiểm tra ngữ nghĩa còn bảo đảm score chỉ cho RELEVANCE, nguồn/provider nhất quán và bộ đếm đúng (không thể biểu đạt mọi quy tắc liên trường bằng OpenAPI 3.0).

## Trình tự, cấu hình và chuyển phiên bản

```mermaid
sequenceDiagram
    participant C as Client
    participant A as API mapper
    participant U as Use case
    C->>A: request có giới hạn
    A->>A: schema / identity / chính sách nguồn
    A->>U: command có kiểu
    U-->>A: kết quả đã commit hoặc lỗi có kiểu
    A-->>C: phản hồi OpenAPI và requestId
```

Các khác biệt của bản thiết kế v1 hiện hành so với bản lưu: giữ nguyên prefix `/api/v1` nhưng bắt buộc `sourceMode`, dataset owned tường minh và enum SYNTHETIC; dùng union phản hồi Google/owned, bỏ placeholder confidence/score nullable; thêm bộ đếm completeness và phiên bản ranking/config; favorite chuyển từ mảng sang trang/cursor; ghi preferences cần If-Match và schema đọc/ghi riêng; làm rõ 204 xóa tài khoản; thêm endpoint import/category. Chưa có client/server v1 đã triển khai, nên không có migration API hoặc cookie đang chạy. Khi xây client lần đầu, dùng hợp đồng và cookie Path `/api/v1/auth` hiện hành. Bản lưu chỉ là tài liệu lịch sử.

T-API-01 kiểm tra spec/ref/ví dụ và danh mục operation; T-API-02 kiểm tra schema HTTP cùng trường hợp sai ngữ nghĩa, gồm rò nguồn, 400 malformed khác 422 khả năng nguồn, bearer tùy chọn sai 401, ETag 412/428, xung đột retry 202. Kiểm tra tĩnh không chứng minh mapper Java. Đổi hợp đồng phải cập nhật SRS/LLD/test và xin phê duyệt chủ dự án nếu đổi phạm vi ADR.
