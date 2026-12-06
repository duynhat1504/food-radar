# LLD 01 — Hợp đồng giữa các module

Trạng thái: **Accepted v1** ngày 04-12-2026. Bản LLD v1 được chấp thuận ngày 29-11-2026 lưu trong Git `fad7a73`. ADR-015 bổ sung ADR-001/002.

## Trách nhiệm, interface và quyền sở hữu dữ liệu

| Module | Interface công khai / I/O | Trạng thái sở hữu | Phụ thuộc được phép |
|---|---|---|---|
| identity | CurrentUserProvider, CurrentAccountReader, AccountMutationGuard, AccountDeletionOperations | users/session_families/refresh_sessions | platform, shared |
| profile | PreferenceReader(userId)->PreferenceSnapshot, HTTP thông tin user/preferences/delete | user_preferences | identity, favorites, ingestion, shared |
| favorites | FavoritesDataRemoval(userId); HTTP CRUD tham chiếu | favorite_places | identity, shared |
| discovery | HTTP search/details; GoogleDiscoveryPort nội bộ | provider_budgets; không có nội dung Google | catalog, recommendation, profile, identity, platform, shared |
| catalog | CatalogReader(criteria)->CatalogSnapshot; CatalogWriter(version,batch); SourcePolicyReader | data_sources/datasets/dataset_versions/place_source_references/owned_places/categories/hours | platform, shared |
| ingestion | HTTP create/status/retry; ImportPersonalDataRemoval(userId) | import_artifacts/import_jobs | catalog, identity, platform, shared |
| recommendation | rank(List<VerifiedCandidate>, RankingContext, RankingConfig)->RankedPage | cấu hình bất biến trong Git; không có bảng | chỉ shared |
| platform | RateLimiter, Clock, adapter telemetry/cache kỹ thuật | chỉ key kỹ thuật Redis | chỉ shared |
| shared | RequestId, thành phần lỗi kỹ thuật ổn định | không | không |

Không có phụ thuộc ngược từ ingestion sang profile; profile có thể xóa định danh operator khi xóa tài khoản. Mọi lời gọi xuyên module dùng package `contract` có tên rõ. REST `api`, `application`, `domain`, `infrastructure` là nội bộ module. Infrastructure hiện thực port thuộc module của mình; domain chỉ phụ thuộc JDK/value. Không tạo interface cho mọi lớp CRUD; chỉ thêm port khi có ranh giới thay thế/ngoại vi thật.

## Cấu trúc lớp và đảo chiều phụ thuộc

```mermaid
classDiagram
    class SearchController
    class SearchUseCase
    class GoogleDiscoveryPort { <<interface>> }
    class GooglePlacesAdapter
    class CatalogReader { <<interface>> }
    class CatalogSqlAdapter
    class OwnedPlaceRanker
    SearchController --> SearchUseCase
    SearchUseCase --> GoogleDiscoveryPort
    GooglePlacesAdapter ..|> GoogleDiscoveryPort
    SearchUseCase --> CatalogReader
    CatalogSqlAdapter ..|> CatalogReader
    SearchUseCase --> OwnedPlaceRanker
```

Catalog ánh xạ projection của mình thành kiểu contract bất biến; discovery ánh xạ tiếp thành đầu vào ranker. Shared không chứa User/Place/SearchRequest. Không chuyển JPA entity, Spring Authentication, Google DTO hoặc session đang chạy qua hợp đồng. `AccountMutationGuard.withActiveUserLock` do identity hiện thực và tham gia giao dịch sẵn có; bên gọi không nhận entity/repository.

## Giao dịch, tranh chấp và trình tự

```mermaid
sequenceDiagram
    participant P as Điều phối xóa của Profile
    participant I as Hợp đồng Identity
    participant F as Hợp đồng Favorites
    participant J as Hợp đồng Ingestion
    P->>I: khóa user hiện tại đang hoạt động (cùng giao dịch)
    P->>F: xóa các tham chiếu của user
    P->>J: tách định danh operator khỏi job/artifact còn lưu
    P->>P: xóa preferences
    P->>I: xóa token/family/user
    P-->>P: commit trước 204
```

Các sửa đổi phối hợp dùng một PostgreSQL transaction manager, propagation REQUIRED và proxy service bên ngoài (không tự gọi phương thức `@Transactional` trong cùng lớp). Thứ tự khóa: user → family/token → preference/favorite → metadata ingestion khi cần. Worker không được lấy khóa user sau khi lấy khóa job/catalog. Catalog writer tham gia giao dịch chunk của ingestion; ingestion không viết SQL vào bảng module khác. API module không phải lời gọi HTTP.

## Lỗi, cấu hình và nghiệm thu

Kết quả có kiểu đi qua các contract; lớp `api` ánh xạ sang HTTP. Không gọi ra ngoài khi đang ở giao dịch user/job. Lỗi rollback các ghi phối hợp, ngoại trừ kết quả thu hồi do replay có chủ ý: commit trước khi trả lỗi HTTP. Role/feature flag cho nguồn live/public mặc định tắt.

T-ARCH-01: dùng Modulith `ApplicationModules.of(...).verify()`, `@ApplicationModule(allowedDependencies=...)` và `@NamedInterface("contract")`. ArchUnit cấm import nội bộ module khác, controller→repository, domain→Spring/JPA, Google→ranker và import nghiệp vụ trong platform/shared. Giới hạn contract xóa cho profile.application và module sở hữu. Review SQL trực tiếp riêng vì test package không chứng minh quyền sở hữu bảng. Đưa phụ thuộc sai có chủ ý vào fixture test để xác nhận kiểm tra thật sự thất bại. Mỗi module sở hữu thay đổi Flyway và test tích hợp của mình; tương thích biên dịch là việc của P0.03/P1.01, chưa được khẳng định tại đây.
