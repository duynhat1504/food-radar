# Kế hoạch hoàn thiện FoodRadar Backend cho hồ sơ Backend Intern

**Phiên bản:** 4.0 · **Ngày lập:** 30/11/2026 · **Người thực hiện:** một chủ dự án, có coding agent hỗ trợ · **Mốc mục tiêu:** 31/12/2026 (UTC+7).  
**Trạng thái đầu kỳ:** SRS, OpenAPI, ADR, HLD và LLD đã có; chưa có ứng dụng Spring Boot. Đây là kế hoạch, chưa phải bằng chứng hoàn thành.

## 1. Mục tiêu và điều kiện công bố

Đến 31/12, mục tiêu là một **backend MVP hoàn chỉnh theo OpenAPI v1, chạy lại được từ Git và đủ chiều sâu kỹ thuật để đưa vào CV**: 13/13 operation, PostgreSQL/Flyway, JWT/refresh, Google adapter được kiểm bằng WireMock, ba chiến lược ranking trên synthetic cô lập, CI, kiểm thử bảo mật/transaction, báo cáo tải với stub và demo kèm README/runbook.

Mốc này rất gấp cho một người bắt đầu từ repo tài liệu. **Lịch không bảo đảm kết quả.** Nếu còn lỗi chặn hoặc thiếu bằng chứng, dời ngày ghi “hoàn thiện” trong CV thay vì bỏ test. Google live, public beta và ranking trên dữ liệu quán thật là các cổng độc lập; demo backend bằng provider stub phải được ghi đúng là stub.

Thiết kế nguồn: [SRS](product-requirements.md), [OpenAPI](openapi.yaml), [ADR](adr/README.md), [HLD](architecture-overview.md), [LLD](lld/README.md). OpenAPI quyết định HTTP contract; thay đổi contract phải cập nhật tài liệu liên quan trong cùng PR.

## 2. Năng lực và phân bổ giờ

Từ 30/11 đến 31/12 có 32 ngày lịch. Giả định **28 ngày làm, tổng 220 giờ tập trung**, còn 4 ngày nghỉ/dự phòng. Khoảng 188 giờ cho công việc dự kiến và 32 giờ cho lỗi môi trường, tích hợp, hồi quy. Đây là cường độ cao; nếu thực tế dưới 6 giờ/ngày, phải dời mốc thay vì cắt phạm vi hoặc kiểm thử. Agent hỗ trợ viết code, nhưng bạn vẫn cần đọc diff, chạy và hiểu code để trả lời phỏng vấn.

| Gói việc | Giờ | Bằng chứng |
|---|---:|---|
| Skeleton, PostgreSQL/Flyway, boundaries, CI nền | 32 | App chạy từ checkout sạch; migration và boundary tests |
| Identity và security sessions | 38 | 4 API auth, refresh race/replay tests |
| Profile, favorites, deletion | 30 | 7 API, ownership/unique/rollback tests |
| Search policy, Google Nearby/Text/Details adapter | 36 | 2 API, WireMock 0/1 outbound, error/timeout tests |
| Owned ranking và synthetic isolation | 18 | 3 modes, hard/missing policy, golden tests |
| Error mapping, log, timeout, CI hoàn chỉnh | 18 | Contract/redaction/security checks |
| Load, demo, README, runbook và CV evidence | 16 | Report tải, demo tái lập, portfolio summary |
| **Tổng dự kiến** | **188** |  |
| **Dự phòng** | **32** | Tích hợp và hồi quy |

## 3. Phạm vi bắt buộc

| Nhóm | Phải triển khai | Test trọng tâm |
|---|---|---|
| Auth | `register`, `login`, `refreshSession`, `logout`; Argon2id, JWT, refresh token hash/rotation/replay, cookie/CSRF/Origin, rate limit | Mật khẩu 14/15/128/129, email unique, claims, concurrent refresh, replay revoke family |
| Profile | `getMe`, `deleteMe`, `getPreferences`, `putPreferences` | Ownership, allowlist, account deletion rollback/atomicity |
| Favorites | `listFavorites`, `addFavorite`, `deleteFavorite` | Opaque reference, unique race, cross-user isolation |
| Discovery | `searchPlaces`, `getPlaceDetails`; source policy, Google Nearby/Text/Details, FieldMask/attribution | 400/422 trước outbound, 0/1 search attempt, order, timeout/quota/5xx/empty |
| Recommendation | `DISTANCE`, `RATING`, `RELEVANCE` trên owned source; scoreVersion | Strict radius/filter, missing data, deterministic ties, synthetic only |
| Platform | PostgreSQL, Flyway, Docker Compose, CI, health, logging/metrics, error semantics | Testcontainers, Modulith/ArchUnit, WireMock, HTTP/OpenAPI/security tests |

Google Discovery giữ thứ tự provider; không tính score/khoảng cách dẫn xuất hoặc lưu Place payload. Google Text chỉ dùng location bias. `OWNED_DATA` public tắt đến khi có dataset thật đủ quyền. Synthetic chỉ phục vụ test/demo cô lập. Provider lỗi không được trả 200 rỗng. Không tự bật billing hoặc gọi live API có phí.

## 4. Danh mục 13 API cần xây dựng

Bảng này bám theo `operationId`, method và path trong [OpenAPI v1](openapi.yaml). **Công khai** nghĩa là không cần đăng nhập; các giới hạn nguồn dữ liệu và rate limit vẫn áp dụng. Auth cần JWT Bearer; refresh/logout dùng refresh cookie cùng `X-CSRF-Token` và kiểm tra Origin.

| STT | Method và path | operationId | Công dụng và kết quả chính | Truy cập |
|---:|---|---|---|---|
| 1 | `POST /api/v1/auth/register` | `register` | Tạo tài khoản bằng email và mật khẩu hợp lệ; trả hồ sơ mới (`201`), không tự đăng nhập. | Công khai |
| 2 | `POST /api/v1/auth/login` | `login` | Kiểm tra thông tin đăng nhập; trả access token và đặt refresh/CSRF cookies (`200`). Refresh token không nằm trong JSON. | Công khai |
| 3 | `POST /api/v1/auth/refresh` | `refreshSession` | Dùng refresh cookie một lần để xoay token và cấp access token mới; phát hiện token bị dùng lại để thu hồi session liên quan. | Refresh cookie + CSRF/Origin |
| 4 | `POST /api/v1/auth/logout` | `logout` | Thu hồi refresh session phía server và xóa cookies (`204`). | Refresh cookie + CSRF/Origin |
| 5 | `GET /api/v1/users/me` | `getMe` | Trả hồ sơ của người đang đăng nhập (`200`). | JWT Bearer |
| 6 | `DELETE /api/v1/users/me` | `deleteMe` | Xác nhận yêu cầu xóa rồi xóa tài khoản, preferences, favorites và refresh sessions trong giao dịch; chỉ trả `204` sau khi hoàn tất theo chính sách lưu giữ. | JWT Bearer |
| 7 | `GET /api/v1/users/me/preferences` | `getPreferences` | Xem các tùy chọn tìm kiếm đã lưu của chính người dùng (`200`). | JWT Bearer |
| 8 | `PUT /api/v1/users/me/preferences` | `putPreferences` | Thay thế toàn bộ preferences hợp lệ của chính người dùng và trả bản mới (`200`). | JWT Bearer |
| 9 | `POST /api/v1/places/search` | `searchPlaces` | Tìm quán theo tọa độ, bán kính và nguồn. Google mode chọn Nearby/Text, giữ thứ tự provider; owned mode lọc và xếp hạng trên dữ liệu đủ quyền. Trả kết quả và metadata về phạm vi/nguồn (`200`). | Công khai hoặc JWT |
| 10 | `GET /api/v1/places/{provider}/{placeId}` | `getPlaceDetails` | Lấy chi tiết hiện hành khi người dùng mở một quán; không lưu Place payload Google. Tham chiếu không tìm thấy trả `404`. | Công khai hoặc JWT |
| 11 | `GET /api/v1/favorites` | `listFavorites` | Liệt kê các tham chiếu quán đã lưu của chính người dùng, mới nhất trước; không lưu/không trả bản sao dữ liệu Google (`200`). | JWT Bearer |
| 12 | `POST /api/v1/favorites` | `addFavorite` | Lưu cặp `provider` và `providerPlaceId` cho người dùng (`201`); cặp đã tồn tại trả `409`. | JWT Bearer |
| 13 | `DELETE /api/v1/favorites/{favoriteId}` | `deleteFavorite` | Bỏ lưu favorite thuộc chính người dùng (`204`); không tồn tại hoặc không thuộc quyền truy cập trả `404`. | JWT Bearer |

Đếm theo nhóm: **Auth 4 + Profile 4 + Places 2 + Favorites 3 = 13 API**. Mỗi API chỉ được đánh dấu Done khi request/response/status theo OpenAPI và test chính của nhóm đó đã chạy. Ba ranking strategies là logic phía sau `searchPlaces` trong `OWNED_DATA`, không phải ba API riêng.

## 5. Lịch thực hiện

Làm một mục tiêu chính mỗi ngày. Ngày 06, 13, 20, 27/12 dành nghỉ hoặc dự phòng. Khi trễ, dùng dự phòng và cập nhật ngày dự kiến; không bỏ test. Giờ dưới đây gồm code, review và test.

| Ngày | Mục tiêu | Giờ | Bằng chứng cuối ngày |
|---|---|---:|---|
| 30/11 | Backlog 13 operation, phiên bản build, môi trường | 6 | Ticket có phụ thuộc, giờ, test; Git status |
| 01/12 | Spring Boot skeleton, package/module | 8 | Compile và run local |
| 02/12 | PostgreSQL Compose, local/test config, CI nền | 8 | Checkout sạch chạy app/DB; CI compile |
| 03/12 | Flyway users/refresh_sessions | 8 | Migration DB trống, constraint test |
| 04/12 | Flyway preferences/favorites | 8 | Bốn bảng, FK/unique/index tests |
| 05/12 | Modulith/ArchUnit, README setup | 6 | Boundary tests và hướng dẫn chạy |
| 07/12 | Register/email/password | 8 | HTTP/DB tests cho policy và unique |
| 08/12 | Login/JWT access | 8 | Login/claims/expiry tests |
| 09/12 | Refresh rotation/replay, cookie/CSRF | 8 | PostgreSQL concurrent/replay tests |
| 10/12 | Logout, rate limit, auth review | 8 | 4/4 auth operations xanh |
| 11/12 | getMe, preferences GET/PUT | 8 | 3 API ownership/allowlist tests |
| 12/12 | Favorites GET/POST/DELETE | 8 | Unique race/cross-user tests |
| 14/12 | deleteMe transaction/rollback | 8 | 11/13 user/auth/favorites API chạy |
| 15/12 | Search validation/source policy/error mapping | 8 | 400/422 trước adapter; owned gate 503 |
| 16/12 | Google Nearby/Text mapping/FieldMask | 8 | WireMock đúng body, 0/1 outbound |
| 17/12 | Details/order/attribution/empty/error | 8 | 13/13 API chạy qua HTTP với stub |
| 18/12 | Timeout/bulkhead/không retry; regression | 8 | Quota/5xx/timeout/0-call tests |
| 19/12 | Ba ranking strategies, synthetic fixtures | 8 | Golden/property tests, scoreVersion |
| 21/12 | Owned gate và module checks | 8 | Synthetic test-only, owned public off |
| 22/12 | Contract/security integration toàn bộ API | 8 | Ma trận 13 operations/status/code |
| 23/12 | Log redaction, requestId, metrics, health | 8 | Audit không lộ key/token/GPS/payload |
| 24/12 | CI toàn bộ, Testcontainers, clean checkout | 8 | CI xanh trên commit cố định |
| 25/12 | Hồi quy và sửa P0/P1 | 8 | Không còn lỗi chặn đã biết |
| 26/12 | k6 stub 10/50/100 RPS | 8 | p50/p95/p99/error, CPU, DB pool, môi trường |
| 28/12 | Deploy demo, migration/rollback runbook | 8 | Chạy lại theo README, smoke sau deploy |
| 29/12 | Freeze, kiến trúc/tradeoffs, CV evidence | 8 | Candidate commit, portfolio summary |
| 30/12 | Nghiệm thu toàn bộ backend | 8 | Checklist API/test/CI/load/demo và GO/NO-GO |
| 31/12 | Dự phòng, tag bản hoàn thiện | 8 | Tag, known issues, backlog sau MVP |

Lịch bảng có 28 ngày và 220 giờ. Sau tuần đầu cập nhật lại bằng giờ thực tế. Không dùng lịch làm bằng chứng hoàn thành.

## 6. Cổng tiến độ

| Cổng | Ngày | Điều kiện đạt | Nếu trượt |
|---|---|---|---|
| M1 nền | 05/12 | App/DB/Flyway/CI/boundary test chạy | Dùng 06/12 dự phòng; sửa nền trước auth |
| M2 identity và user | 14/12 | 11 API, transaction/race tests | Dùng ngày 13 hoặc 20/12 dự phòng, dịch search |
| M3 discovery | 18/12 | 13/13 API với WireMock, 0/1 call, error tests | Dùng 20/12; lùi ngày hoàn thiện nếu vẫn trượt |
| M4 chất lượng | 25/12 | CI sạch, ranking/security/log audit, không P0/P1 | Dừng tính năng, sửa lỗi trước benchmark |
| M5 portfolio | 31/12 | Demo tái lập, report, runbook, tag | Chỉ ghi CV sau khi bằng chứng đạt |

Mỗi tối ghi giờ đã làm/còn lại, ticket Done/In review/Blocked, CI gần nhất, P0/P1, blocker và dự báo hoàn thành. Ticket vượt 1,5 lần ước lượng phải được chia nhỏ hoặc ước lượng lại. Không đưa lỗi bảo mật, transaction, provider policy hoặc contract vào known issues của bản gọi là hoàn thiện.

## 7. Tiêu chí nghiệm thu kỹ thuật

- **HTTP:** 13/13 operations theo OpenAPI; status/code/body chính xác; 0 candidates là 200 `[]`.
- **Kiến trúc:** Modulith verify và ArchUnit ngăn cycle, import sai tầng, domain phụ thuộc Spring Web/JPA/Google DTO.
- **Dữ liệu:** Flyway từ DB trống và phiên bản trước; PostgreSQL Testcontainers kiểm FK/unique/CHECK, refresh/favorite race, account deletion rollback.
- **Bảo mật:** password policy đã duyệt, JWT/session/CSRF/Origin, ownership, rate limit và log redaction.
- **Provider:** WireMock kiểm Nearby/Text/Details, FieldMask, provider order/attribution, 0/1 search attempt, không retry, quota/5xx/timeout.
- **Ranking:** ba strategy, hard filters, missing policy, ties, scoreVersion; không dùng Google Content làm dữ liệu ranking.
- **Vận hành:** deadline/pool hữu hạn, requestId, health, feature kill switch, cấu hình không chứa secret, deploy/rollback runbook.
- **Load:** báo cáo 10/50/100 RPS với stub, cấu hình máy, p95/error/pool. Mục tiêu SRS p95 <300 ms ở 50 RPS chỉ được ghi “đạt” khi đo thật.
- **Demo:** từ checkout sạch chạy DB/migration/app rồi register/login/search/favorite/delete và xem kết quả CI.

**Đủ sức nặng cho CV** khi 13 API chạy, CI xanh, không còn P0/P1, test rủi ro cao xanh, demo tái lập và bạn giải thích được các quyết định kỹ thuật. Nếu thiếu, ghi dự án đang phát triển và mô tả phần đã hoàn thành.

## 8. Quy trình làm việc với coding agent

Mỗi ngày: 20 phút chọn ticket/đọc LLD; 4–5 giờ triển khai; 2 giờ đọc diff và kiểm thử; 30–60 phút tích hợp, commit và nhật ký. Chỉ giữ một ticket chính đang làm. Agent xử lý một lát nhỏ có đầu ra/test rõ; tránh nhiều agent cùng sửa auth, schema hoặc API contract.

Agent phải: đọc SRS/OpenAPI/ADR/LLD liên quan và `git status`; nêu file/giả định/test; sửa trong phạm vi; chạy kiểm chứng phù hợp; trả diff summary, lệnh, kết quả và giới hạn. Bạn review lại SQL, bảo mật, Google policy, log; tự giải thích được code trước khi merge. Agent không tự bật billing, gọi Google live có phí, đưa synthetic vào production hoặc phê duyệt public release.

Ticket mẫu: `ID | mục tiêu | FR/operation | phụ thuộc | giờ | file | test | bằng chứng Done | rủi ro`. Nhánh `codex/<id>-<mô-tả>`; PR/commit nhỏ, main build được. Khi đổi contract, cập nhật OpenAPI/SRS/LLD cùng PR; đổi ADR Accepted cần quyết định thay thế.

## 9. Cổng bên ngoài và cách trình bày CV

| Cổng | Điều kiện | Trạng thái ban đầu |
|---|---|---|
| Backend portfolio | 13 API, CI, tests, demo, report/runbook | Mục tiêu 31/12 |
| Google live PoC | Restricted key, billing/quota, chấp thuận phí, smoke Nearby/Text/Details | Chưa đạt; stub không chứng minh live |
| Public beta | Provider/legal, UI attribution, Privacy/Terms, cost controls, live smoke | NO-GO đến khi đủ bằng chứng |
| Public owned ranking | Dataset thật có quyền/provenance/coverage, đánh giá độc lập | NO-GO; synthetic chỉ test/demo |

Khi đã thực hiện, CV có thể ghi: “Thiết kế và triển khai 13 REST API bằng Spring Boot, PostgreSQL/Flyway; kiểm thử tích hợp với Testcontainers và WireMock; CI chạy kiểm thử bảo mật và contract.” Thêm số test, p95, lỗi tìm được và cách xử lý khi có report thật. README phải ghi rõ provider được mô phỏng hay đã kiểm live. Không ghi “production-ready” hoặc “AI recommendation trên Google” khi thiếu bằng chứng.

## 10. Checklist bàn giao

- [ ] 13/13 operation và bảng OpenAPI ↔ implementation ↔ test.
- [ ] Source, Flyway, Docker Compose, cấu hình mẫu, README checkout sạch.
- [ ] CI/commit/tag và report unit/architecture/DB/adapter/security/contract.
- [ ] Ranking synthetic với scoreVersion; owned public flag tắt.
- [ ] Báo cáo load stub 10/50/100 RPS có môi trường và giới hạn.
- [ ] Demo script, sơ đồ module, 3–5 quyết định/tradeoff và portfolio summary.
- [ ] Runbook deploy/rollback, known issues, trạng thái cổng Google/public, backlog tiếp.

**Tham chiếu:** [LLD testing](lld/11-testing-strategy.md), [LLD reliability](lld/10-reliability-observability.md), [release readiness](release-readiness.md), [Google setup/cost](google-places-setup-and-cost.md).
