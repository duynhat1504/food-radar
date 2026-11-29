# FoodRadar — LLD 11: Chiến lược kiểm thử và nghiệm thu

> **Trạng thái:** Kế hoạch đã được chủ dự án chấp thuận cho Giai đoạn 1E; chưa có ứng dụng Spring Boot để chạy. [OpenAPI](../openapi.yaml) là contract HTTP; [SRS](../product-requirements.md) và [ADR](../adr/README.md) là ràng buộc đã Accepted.

## 1. Các tầng kiểm chứng

| Tầng | Công cụ dự kiến | Chứng minh |
|---|---|---|
| Static/document | OpenAPI parser, script kiểm contract, review | 13 operationId, schema/ref/status, liên kết LLD; không chứng minh runtime |
| Module/layer | Spring Modulith `.verify()`, ArchUnit | Không cycle; chỉ `contract` xuyên module; `api` REST nội bộ; ARCH-21 giới hạn interface xóa |
| Unit | JUnit/Mockito | SourcePolicy, route, score, tie, missing, typed error không cần Spring context |
| Adapter | WireMock | Google body/FieldMask, 0/1 outbound, order, 5xx/quota/timeout/null/attribution |
| Database | PostgreSQL Testcontainers + Flyway | DDL, FK/unique/CHECK, transaction, rollback, race và query owned sau khi bật |
| HTTP/security | Spring integration + OpenAPI assertions | Auth/CSRF/Origin, ownership, status/code/body, guest access |
| Load/live | k6 stub; bounded live smoke riêng | p95/throughput và cost/latency thực tế sau gate, không trộn hai loại bằng chứng |

Fixture synthetic có `origin=SYNTHETIC`, `TEST_ONLY`, test profile riêng; không xuất hiện trong production. Không dùng Google Content làm test ranking. Golden test của score phải gắn version để phát hiện thay đổi thuật toán.

Module boundaries được khai báo bằng `@NamedInterface("contract")` tại `identity/favorites/recommendation/shared/contract/package-info.java`; `@ApplicationModule(allowedDependencies={"identity :: contract",...})` tại root của consumer theo ma trận [01](01-module-design.md). `api` REST, `application`, `domain`, `infrastructure` của provider không được consumer import. Test Spring Modulith `ApplicationModules.of(FoodRadarApplication.class).verify()` kiểm cycle và exposed packages. ArchUnit bổ sung các quy tắc mà Modulith không chứng minh: domain không import Spring Web/JPA/Google DTO; controller không gọi repository; `shared` không chứa business dependency; adapter Google không import recommendation.

Hai interface phá hủy cần quy tắc có tên riêng: lớp ngoài `identity..` và `profile.application..` không được phụ thuộc `identity.contract.AccountDeletionOperations`; lớp ngoài `favorites..` và `profile.application..` không được phụ thuộc `favorites.contract.FavoritesDataRemoval`. Có thể dùng `noClasses().that().resideOutsideOfPackages(...).should().dependOnClassesThat().haveFullyQualifiedName(...)` trong ArchUnit. Kiểm thử runtime vẫn phải xác minh current user và rollback, vì phụ thuộc tĩnh không cấp quyền thực thi. Khi chọn phiên bản Spring Boot/Modulith/ArchUnit, biên dịch các quy tắc trong CI; đây chưa phải mã test đã chạy.

## 2. Ma trận ca kiểm thử tối thiểu

| ID | Đầu vào/sự kiện | Kỳ vọng |
|---|---|---|
| T-01 | 13 operation OpenAPI | Mỗi operation một module sở hữu; request/response/status hợp schema |
| T-02 | Sai lat/lng/radius/query/trường lạ | 400, 0 Google calls |
| T-03 | Google query trống và không trống | Nearby/Text đúng mapping, tối đa 1 call, giữ provider order |
| T-04 | Google query+type, minRating, min count, openNow=true, ranking khác | 422, 0 Google calls |
| T-05 | Google Text và Nearby | radiusPolicy/strict/exhaustive/coverageNotice/attribution đúng; không score/distance dẫn xuất |
| T-06 | Google 5xx/quota/timeout/empty/Details 404 | 502/503/504/200 rỗng/404 đúng; không retry/fallback |
| T-07 | Owned chưa bật và owned bật không có ứng viên | 503 `OWNED_SOURCE_UNAVAILABLE` không gọi port/ranker/Google; 200 rỗng khi nguồn hợp lệ |
| T-08 | Owned strict radius/filter và ba modes | Không có ứng viên ngoài bán kính; null không qua hard filter; score/tie/version đúng |
| T-09 | Register/login và JWT sai/thu hồi | Password biên 14/15/128/129, Unicode NFC, không composition rules, blocklist, paste; unique email, hash, 401 chung, verify claims/session family, login rate limit |
| T-10 | Refresh đồng thời/replay/logout | Một rotation thành công, replay revoke family, 401/403 đúng, cookie flags |
| T-11 | PUT preferences cùng user và chéo user | Replacement/allowlist/bounds, ownership, thứ tự khóa |
| T-12 | POST favorite trùng và DELETE chéo user | Một 201/một 409; 404 không rò rỉ, opaque reference only |
| T-13 | Xóa tài khoản có lỗi chèn ở mỗi bước, cạnh tranh với mutation | Rollback toàn bộ hoặc commit toàn bộ; 204 chỉ sau commit; JWT cũ vô hiệu |
| T-14 | Log exception, HTTP debug, metrics | Không key/token/GPS/raw Google payload; requestId và số outbound chính xác |
| T-15 | 50 RPS với stub, sau đó live smoke có gate | Báo p95/error/pool/cấu hình; live cost/latency riêng, không tuyên bố đạt nếu chưa chạy |

## 3. Quy tắc pass/fail

Mọi quy tắc `MUST` của [01-module-design.md](01-module-design.md) và LLD 02–10 phải có kiểm thử hoặc bằng chứng review tương ứng. Lỗi 400/422 phải được xử lý trước outbound; test quan sát số lời gọi thực ở adapter, không chỉ spy use case. Kiểm thử DB dùng PostgreSQL thật qua Testcontainers vì H2 không chứng minh khóa/FK/PostGIS. Test migration từ DB trống và DB phiên bản trước; kiểm rollback ở SQL và HTTP. Thay đổi package/contract cập nhật Modulith/ArchUnit; thay đổi HTTP cập nhật OpenAPI và ví dụ cùng PR.

## 4. Tiêu chí nghiệm thu theo giai đoạn

- **1B:** Migration, auth, preferences, favorites và xóa tài khoản đạt test bảo mật, FK, race, rollback; chính sách backup/retention được duyệt.
- **1C:** Search policy và Google adapter đạt 0/1 call, metadata, FieldMask, error, timeout, redaction; live PoC chỉ sau key/billing/quota gate.
- **1D:** Ba strategy, hard/missing policy, synthetic isolation và scoreVersion có golden/property tests; public owned source chỉ sau provenance/dataset gate.
- **1E:** CI chạy module/contract/integration/load; có báo cáo p95 với stub và log audit, release checklist có người phê duyệt.

Không đánh dấu mục nào "đạt" chỉ dựa vào tài liệu hoặc script synthetic lịch sử. Ghi commit, môi trường, fixture và kết quả CI khi thực thi; phát hành công khai vẫn là quyết định riêng.
