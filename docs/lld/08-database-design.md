# LLD 08 — Thiết kế vật lý PostgreSQL và giao dịch

Trạng thái: **Accepted v1** ngày 04-12-2026, ADR-010/013/015. [schema.sql](../design/schema.sql) là nguồn DDL thiết kế duy nhất, chưa phải migration đã chạy. Không sao chép ví dụ khái niệm mâu thuẫn trong ADR cũ vào đường Flyway hiện hành.

## Trách nhiệm và model

Identity quản lý tài khoản/family/token; profile quản lý preferences; favorites quản lý tham chiếu; catalog quản lý snapshot địa điểm theo nguồn; ingestion quản lý job/artifact bền vững; discovery quản lý admission provider. FK xuyên module bảo vệ toàn vẹn, không cấp quyền viết SQL vào bảng module khác. Dùng UTC `timestamptz` cho thời điểm, múi giờ IANA cho giờ địa phương, UUID cho định danh, số nguyên VND và geography WGS84. Mọi quyền xử lý theo nguồn là cấu hình đã review, không nhận phê duyệt do người dùng gửi.

```mermaid
erDiagram
    users ||--o{ session_families : owns
    session_families ||--o{ refresh_sessions : rotates
    users ||--o| user_preferences : chooses
    users ||--o{ favorite_places : saves
    data_sources ||--o{ datasets : licenses
    datasets ||--o{ dataset_versions : versions
    datasets ||--o{ place_source_references : identifies
    dataset_versions ||--o{ owned_places : contains
    place_source_references ||--o{ owned_places : persists_identity
    owned_places ||--o{ place_categories : classified
    food_categories ||--o{ place_categories : taxonomy
    owned_places ||--o{ place_opening_hours : schedule
    owned_places ||--o{ place_opening_exceptions : overrides
    import_artifacts ||--o{ import_jobs : input
    dataset_versions ||--o| import_jobs : built_by
```

## Từ điển dữ liệu và ràng buộc

| Bảng / module sở hữu | Khóa và trường | Toàn vẹn / cách truy cập |
|---|---|---|
| users / identity | UUID, normalized_email, password_hash, status, role, thời điểm | Email chuẩn hóa unique; mặc định USER; OPERATOR chỉ cấp có kiểm soát |
| session_families / identity | id, user_id, expiry, revoked_at | Một hàng thu hồi có thẩm quyền; chỉ mục theo user; FK RESTRICT |
| refresh_sessions / identity | id, family_id, generation, hash 32 byte, hash_key_id, expiry, consumed_at | Hash và family/generation unique; giữ token đã tiêu thụ tới hết hạn family |
| deletion_receipts / identity | id, user_id, deleted_at, retention_until | Biên nhận tối thiểu không có FK tới user đã xóa; đối chiếu restore trong hạn lưu |
| user_preferences / profile | user PK, hai mảng tag có ngưỡng, ngân sách, version | version>0, mảng≤20; ứng dụng xác thực taxonomy/không trùng |
| favorite_places / favorites | id/user/provider/ID mờ/thời điểm | Tham chiếu unique/user; chỉ mục cho thứ tự keyset; không lưu snapshot hiển thị |
| data_sources / catalog | loại/trạng thái/giấy phép/hash bằng chứng/ghi công/quyền/hạn | Allowlist không chứa Google; JSONB quyền có schema hữu hạn đã review |
| datasets / catalog | source_id, môi trường, active_version_id | Chỉ một nguồn; FK tổ hợp cấm trỏ phiên bản dataset khác |
| dataset_versions / catalog | dataset, trạng thái, hash nội dung, phiên bản chuẩn hóa/thời điểm | Mỗi dataset chỉ một bản ACTIVE nhờ unique một phần; bất biến sau công bố |
| place_source_references / catalog | place_id ổn định, dataset, external_id | Dataset/external ID unique; không tự gộp thực thể xuyên nguồn |
| owned_places / catalog | PK phiên bản/địa điểm, tọa độ/tên/loại/rating/giá/hạn giờ/xuất xứ | Khoảng hợp lệ, tuple rating/giá đầy đủ, FK tổ hợp; bằng chứng từng trường JSONB |
| food_categories / catalog | ID/loại/hiển thị/alias/phiên bản taxonomy | Taxonomy cố định đã review; đổi cần phiên bản taxonomy/config mới |
| place_categories / catalog | tổ hợp phiên bản/địa điểm/danh mục | Khớp quan hệ qua FK; ứng dụng kiểm tra xuất xứ tag |
| place_opening_hours / catalog | phiên bản/địa điểm/thứ/giờ bắt đầu-kết thúc | Tách khoảng qua đêm, [start,end) nửa mở, importer kiểm tra không chồng |
| place_opening_exceptions / catalog | phiên bản/địa điểm/ngày, JSONB khoảng hữu hạn | `[]` là đóng; ngoại lệ ghi đè giờ tuần; không đủ dữ kiện thì chưa biết |
| import_artifacts / ingestion | id/owner/storage key/hash/kích thước/hạn/định dạng | NDJSON bất biến≤100 MiB; API không nhận URL/path tùy ý |
| import_jobs / ingestion | ID/trạng thái/lần thử/thế hệ lease/checkpoint/bộ đếm/idempotency/lỗi | Mỗi dataset một job đang tiến hành; ràng buộc trạng thái; accepted+rejected+duplicates=processed |
| provider_budgets / discovery | PK loại kỳ/ngày/SKU, số reservation/cap | Bộ đếm≤cap; admission ngày+tháng nguyên tử |

Không có bảng `ranking_configurations`: tệp cấu hình bất biến đã review đủ tới khi có nhu cầu chỉnh runtime. Không tạo `user_interactions`, outbox hay processed-events khi chưa chọn luồng event/đồng thuận. `normalized_name` phi chuẩn hóa và projection cache chi tiết là chủ ý; dữ kiện gốc nằm trong bảng. JSONB chỉ cho dạng bằng chứng/quyền/ngoại lệ biến thiên, không thay trường truy vấn chính. Ghi nguồn/thời điểm quan sát/hạn hiệu lực cho mỗi dữ kiện tùy chọn trong provenance JSON đã kiểm tra; từ chối dữ kiện được khẳng định mà thiếu xuất xứ.

## Chỉ mục và lựa chọn SQL

GiST(location) thu hẹp bán kính; GIN(normalized_name gin_trgm_ops) hỗ trợ substring/trigram; B-tree(version,type,id) thu hẹp snapshot/loại; chỉ mục category đảo cho EXISTS; job có các chỉ mục một phần ready/lease/inflight. Không tạo expression index cho `unaccent` bằng wrapper khai báo immutable sai. Expression index trên lower(normalized_name) thừa vì tên đã được chuyển chữ thường. INCLUDE index lớn cho Details tăng chi phí ghi/cache; chỉ xét khi đo thấy lợi ích index-only. GIN trên mọi JSON provenance chưa có lý do.

Dùng JPA cho CRUD user, JDBC SQL/projection trực tiếp cho truy hồi không gian/claim/nhập khối. Collection lazy JPA không được gây N+1; đếm query trong test, chỉ lấy projection cần, tắt Open Session in View. Specification có thể biểu diễn predicate tùy chọn đơn giản; không ép SQL không gian qua Criteria. Hoãn jOOQ vì tốn công sinh mã/dependency tới khi độ phức tạp query cho thấy lợi ích an toàn đáng kể.

SQL nâng cao: JOIN/EXISTS lọc category mà không nhân hàng; CTE cho claim/update; INSERT ON CONFLICT cho hàng idempotent; keyset favorites; aggregation cho chất lượng nhập liệu; `row_number` trên external_id có thể chẩn đoán bản trùng trong benchmark staging. COPY vào cấu trúc tạm/staging là phương án cần đo so với batch prepared insert (250 hàng), không bỏ qua xác thực provenance. Tránh ORM hydration cho projection 5.000 ứng viên. Mọi query có scope nguồn/phiên bản; không tự COUNT(*) chỉ để phân trang top-K.

## Hợp đồng giao dịch và isolation

| Use case | Ranh giới / isolation / bất biến |
|---|---|
| Register | READ COMMITTED insert; unique email chuẩn hóa là nguồn chuẩn; hash trước giao dịch |
| Login | Kiểm tra mật khẩu ngoài khóa; sau đó khóa user, kiểm tra lại trạng thái/phiên bản hash, tạo family/token; gửi cookie sau commit |
| Refresh | Tra hash token không khóa → khóa user → family → token → tiêu thụ và thêm generation; một lần commit |
| Replay | Cùng thứ tự khóa, thu hồi family, trả REPLAY có kiểu; commit rồi controller ánh xạ 401, không throw làm rollback |
| Logout | Khóa user/family, đánh dấu thu hồi, commit, xóa cookie đúng Path |
| Favorites / preferences | Khóa user qua identity guard, constraint/version trên bảng mình; ban đầu tuần tự hóa sửa đổi cùng user |
| Xóa tài khoản | Profile điều phối; khóa user → dọn từng chủ sở hữu → receipt xóa tối thiểu → xóa token/family/user; hoặc toàn bộ hoặc không gì trong DB chính |
| Search | Snapshot REPEATABLE READ chỉ đọc, có ngưỡng, chọn quyền nguồn/phiên bản + ứng viên; kết thúc trước ranking |
| Tạo job | Khóa user/kiểm tra role → artifact → dataset guard → phiên bản staging + job; dedupe/xung đột inflight nguyên tử |
| Claim/chunk | Khóa hàng/lease READ COMMITTED ngắn; fencing chunk + ghi catalog + checkpoint cùng giao dịch |
| Công bố | Fencing job → khóa nguồn → dataset; kiểm tra quyền/base version; nghỉ bản cũ, kích hoạt bản mới + COMPLETED cùng commit |
| Admission ngân sách | Khóa DAY rồi MONTH theo thứ tự kỳ/ngày/SKU; kiểm tra và tăng cả hai hoặc không gì; commit trước HTTP |

READ COMMITTED là mặc định vì constraint/khóa bảo vệ các bất biến này. REPEATABLE READ dùng cho snapshot catalog ngắn, không cho import dài. SERIALIZABLE có thể bảo vệ bất biến nhiều hàng tương lai nhưng cần xử lý retry 40001; nó không tự động sửa mọi vấn đề. Chỉ retry deadlock/serialization có giới hạn cho chunk nội bộ đã chứng minh idempotent, không retry cấp token hay gọi Google. Ban đầu timeout chờ khóa 250 ms, statement search 750 ms, mutation 2 giây; timeout tài nguyên trả 503, không trả thành công. Giao dịch PostgreSQL lỗi phải rollback trước khi thử lại.

```mermaid
sequenceDiagram
    participant API as Refresh API
    participant S as Transactional identity service
    participant DB as PostgreSQL
    API->>S: rotate(hash)
    S->>DB: khóa user/family/token
    alt token cũ đã tiêu thụ
        S->>DB: thu hồi family
        DB-->>S: commit
        S-->>API: kết quả REPLAY
        API-->>API: ánh xạ 401 sau commit
    else token hợp lệ
        S->>DB: tiêu thụ cũ + thêm mới
        DB-->>S: commit
        S-->>API: kết quả token
    end
```

Khóa user nóng là baseline có chủ ý. Đo trước khi thay khóa độc quyền user bằng khóa lifecycle chia sẻ kết hợp hàng optimistic/khóa family; thay đổi này cần regression cho race xóa/refresh. Không I/O ngoài hoặc hash mật khẩu trong lúc giữ khóa. Tránh tự gọi phương thức trong cùng đối tượng làm bỏ qua proxy `@Transactional`; dùng application service/proxy khác hoặc TransactionTemplate.

## Migration, bảo trì và khôi phục

Kế hoạch migration: V1 identity/family/token; V1 profile/favorites; V3 extension/catalog đã duyệt; V4 artifact/job; V5 ngân sách provider. Seed taxonomy riêng, synthetic chỉ demo/test, không ngầm đưa vào Flyway production. Vì chưa có ứng dụng nên đây là schema mới; nếu schema cũ được triển khai giữa lúc đó, tạo migration backfill/kiểm tra family thay vì sửa checksum đã phát hành. Thay đổi lớn theo expand/backfill/switch/contract, binary rollback tương thích schema, khóa migration và một runner. Chỉ mục concurrent cần migration Flyway riêng không giao dịch và cách sửa chỉ mục invalid. Không tự `repair` checksum lỗi chưa hiểu nguyên nhân.

Hikari ban đầu: mỗi API replica 10 connection, worker 4; PostgreSQL max_connections 60, dành ít nhất 10 cho vận hành. Tính tổng mọi pool, không tính từng pool riêng. Đo thời gian chờ pool/SQL chậm; giới hạn idle-in-transaction và giữ giao dịch ngắn. Bật autovacuum; ANALYZE sau nhập khối; theo dõi dead tuple/bloat và chỉ mục queue. Không partition/shard/read replica khi chưa có bằng chứng. Test restore và thời hạn lưu đề xuất trong [runbook](../deployment-runbook.md) và [riêng tư](../data-and-privacy.md).

## Test lỗi và nghiệm thu

T-DB-01 kiểm tra DDL/migration trên DB rỗng và nâng cấp, constraint, FK/quyền sở hữu, không có payload Google. T-AUTH-01/02 kiểm tra refresh/replay/logout/delete đồng thời và thu hồi đã commit sau 401; T-PREF-01/T-FAV-01/T-DELETE-01 xác nhận trạng thái PostgreSQL cuối bằng barrier, connection riêng và hook lỗi xác định. T-JOB-01..04 kiểm tra fencing/công bố; T-COST-01 kiểm tra cap đồng thời. Dùng PostGIS Testcontainers, không dùng H2 hay Mockito để chứng minh khóa. SQL này vẫn là thiết kế chưa chạy tới khi các test đó thực thi.
