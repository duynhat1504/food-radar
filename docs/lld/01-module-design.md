# FoodRadar — LLD 01: Thiết kế module và quan hệ phụ thuộc

> **Trạng thái:** Được chủ dự án chấp thuận · **Phiên bản:** 1.0.0 · **Ngày chấp thuận:** 2026-11-29  
> **Mốc cơ sở:** `main@b813468` (các ADR được chấp thuận ngày 2026-11-20)  
> **Tài liệu chuẩn:** [ADR-001](../adr/0001-modular-monolith.md), [ADR-002](../adr/0002-layered-and-ports-adapters.md), [Kiến trúc](../architecture-overview.md), [SRS](../product-requirements.md), [OpenAPI](../openapi.yaml)

## 1. Mục đích và phạm vi cụ thể

Xây dựng kiến trúc module trong **một** ứng dụng Spring Boot (một đơn vị triển khai, một trình quản lý giao dịch chính, một PostgreSQL). Thiết kế ranh giới để (1) không phụ thuộc vào phần triển khai của module khác, (2) có thể kiểm thử bằng đối tượng giả lập hoặc adapter nhà cung cấp, (3) tránh vòng phụ thuộc, (4) thực thi chính sách quyền sử dụng Google Places ngay tại ranh giới nguồn dữ liệu.

**Ngoài phạm vi Giai đoạn 1A:** triển khai mã nguồn, chi tiết migration/chỉ mục, LLD đầy đủ cho xác thực/bảo mật, triển khai xếp hạng, khóa và thanh toán Google, Redis/hàng đợi và phát hành công khai. Mỗi tên lớp ở đây là **thiết kế đề xuất**, không phải mã đã tồn tại trên GitHub.

## 2. Nguyên tắc kiến trúc

1. **Tổ chức package theo tính năng:** các package con trực tiếp dưới `com.foodradar` là các module ứng dụng.
2. **Contract tường minh:** module gọi chỉ biết package `contract` đã được công khai; không biết `api`/`domain`/`application`/`infrastructure` nội bộ của module khác.
3. **Tách API HTTP khỏi contract module:** `api` là lớp vận chuyển REST theo ADR-002; `contract` là giao diện có kiểu chạy trong cùng tiến trình; không dùng REST giữa các module trong cùng monolith.
4. **Đặt port tại ranh giới bên ngoài:** adapter Google, kho địa điểm sở hữu, tầng lưu trữ và bảo mật chịu trách nhiệm ánh xạ thế giới bên ngoài sang mô hình nội bộ.
5. **Một chủ sở hữu duy nhất:** mỗi module chịu trách nhiệm đọc/ghi bảng của mình; truy xuất hoặc chỉnh sửa xuyên module phải đi qua thao tác công khai.
6. **Chốt chính sách nguồn dữ liệu:** `GOOGLE_DISCOVERY` giữ nguyên thứ tự của nhà cung cấp, không tính điểm/khoảng cách dẫn xuất; `OWNED_DATA` chỉ xử lý dữ liệu sở hữu, được cấp phép hoặc tổng hợp trong đúng ngữ cảnh.
7. **Không thêm hạ tầng khi chưa có nhu cầu:** MVP mặc định không dùng Redis, Kafka/RabbitMQ, bộ phân tích AI hay module tương tác.

## 3. Danh mục module và quyền sở hữu

| Module | Năng lực nghiệp vụ | Điểm vào lúc chạy | Dữ liệu module sở hữu | Phụ thuộc đi ra (đề xuất) |
|---|---|---|---|---|
| `identity` | Đăng ký/đăng nhập/làm mới/đăng xuất, định danh tài khoản, thu hồi phiên | REST xác thực; `identity.contract` | `users`, `refresh_sessions` | `shared.contract` |
| `profile` | Lấy hồ sơ hiện tại, tùy chọn, điều phối xóa tài khoản | REST `/users/me*` | `user_preferences` | `identity.contract`, `favorites.contract`, `shared.contract` |
| `favorites` | Liệt kê/thêm/xóa tham chiếu địa điểm đã lưu; dọn dẹp khi xóa tài khoản | REST `/favorites*`; `favorites.contract` | `favorite_places` | `identity.contract`, `shared.contract` |
| `discovery` | Cổng tìm kiếm, định tuyến Google, chính sách nguồn, chi tiết, siêu dữ liệu phản hồi | REST `/places*` | Không lưu dữ liệu Google; bộ dữ liệu sở hữu tùy chọn nằm sau port khi được duyệt | `recommendation.contract`, `shared.contract` |
| `recommendation` | Chọn và giải thích chiến lược xếp hạng dữ liệu sở hữu | `recommendation.contract` | Không có trong lõi MVP | Chỉ `shared.contract` nếu cần |
| `shared` | Chỉ chứa kiểu cơ bản cho lỗi và mã yêu cầu | `shared.contract` | Không có | Không có |

**Ràng buộc quyền sở hữu:**

- `identity` có thể xóa/thu hồi `users`/`refresh_sessions` do mình sở hữu; `profile` có thể xóa `user_preferences`; `favorites` có thể xóa `favorite_places`. Không module nào được dùng repository JPA hoặc `EntityManager` để truy cập bảng của module khác.
- `discovery` **không** tạo bảng `google_places` cục bộ, lưu tên/điểm/vị trí/đánh giá của Google hoặc duy trì ảnh chụp kết quả tìm kiếm Google.
- `recommendation` không lấy kết quả Google, không sở hữu adapter Google và không lưu kết quả bên ngoài.
- `owned_places` và PostGIS **không thuộc các bảng lưu trữ mặc định của MVP**; khi có bộ dữ liệu được cấp phép, chỉ bật adapter lưu trữ riêng, lược đồ nguồn gốc và migration qua một thay đổi tiếp theo đã được duyệt.
- `shared` không được phình thành thùng `common` chứa `User`, `Place`, `Rating`, `SearchRequest`, `Favorite`, v.v.

## 4. Đồ thị phụ thuộc và chiều được phép

```mermaid
flowchart LR
    PROFILE[profile] -->|identity contract| IDENTITY[identity]
    PROFILE -->|favorites contract| FAVORITES[favorites]
    FAVORITES -->|identity contract| IDENTITY
    DISCOVERY[discovery] -->|recommendation contract| RECOMMENDATION[recommendation]
    PROFILE -->|shared contract| SHARED[shared]
    FAVORITES -->|shared contract| SHARED
    IDENTITY -->|shared contract| SHARED
    DISCOVERY -->|shared contract| SHARED
    RECOMMENDATION -.->|shared contract optional| SHARED
```

*Mỗi nút biểu diễn một module ứng dụng Spring Boot; nhãn trên cạnh là package công khai mà quan hệ phụ thuộc được phép sử dụng. `shared` chỉ chứa các kiểu kỹ thuật cơ bản.*

### 4.1 Ma trận phụ thuộc được phép (bên dùng → bên cung cấp)

`✓` = contract công khai được phép, `—` = không được phép nếu chưa có thay đổi được duyệt. Liên kết tới `shared` chỉ được đi qua API nhỏ đã chỉ định.

| Bên dùng \ Bên cung cấp | identity | profile | favorites | discovery | recommendation | shared |
|---|---|---|---|---|---|---|
| identity | chính nó | — | — | — | — | ✓ |
| profile | ✓ `:: contract` | chính nó | ✓ `:: contract` | — | — | ✓ |
| favorites | ✓ `:: contract` | — | chính nó | — | — | ✓ |
| discovery | — | — | — | chính nó | ✓ `:: contract` | ✓ |
| recommendation | — | — | — | — | chính nó | ✓ (tùy chọn) |
| shared | — | — | — | — | — | chính nó |

**Không có cạnh ẩn:** tính năng tương lai liên quan đến nguồn dữ liệu (ví dụ discovery đọc tùy chọn người dùng) phải cập nhật chính thức ma trận này, bổ sung API công khai nếu cần và thêm kiểm thử. **Không cho phép vòng phụ thuộc.**

### 4.2 Cách hiểu `identity.contract` và phần triển khai identity

Chỉ các kiểu và thao tác công khai được khai báo trong `com.foodradar.identity.contract` mới hiển thị cho bên dùng. `identity.application`, `identity.domain`, `identity.infrastructure`, `identity.api` vẫn là nội bộ đối với module khác, kể cả khi một kiểu Java phải khai báo `public` vì yêu cầu của Spring/JPA/framework. Quy tắc tương tự áp dụng cho `favorites.contract` và `recommendation.contract`.

## 5. Cấu trúc mã nguồn đề xuất

```text
src/main/java/com/foodradar/
├── FoodRadarApplication.java
├── identity/
│   ├── package-info.java
│   ├── contract/            # contract module công khai, package-info @NamedInterface
│   ├── api/                 # controller /api/v1/auth/* và DTO REST
│   ├── application/         # ca sử dụng đăng ký/đăng nhập/làm mới/đăng xuất và vòng đời tài khoản
│   ├── domain/              # định danh, mô hình phiên, bất biến
│   └── infrastructure/      # JPA, mật mã token, adapter Spring Security
├── profile/
│   ├── package-info.java
│   ├── api/                 # controller /api/v1/users/me*
│   ├── application/         # tùy chọn, bộ điều phối xóa tài khoản
│   ├── domain/              # mô hình tùy chọn do người dùng sở hữu
│   └── infrastructure/      # adapter JPA cho tùy chọn
├── favorites/
│   ├── package-info.java
│   ├── contract/            # contract dọn dẹp dữ liệu
│   ├── api/                 # /api/v1/favorites*
│   ├── application/         # ca sử dụng liệt kê/thêm/xóa/dọn dẹp
│   ├── domain/              # tham chiếu địa điểm yêu thích; bất biến
│   └── infrastructure/      # adapter JPA cho mục yêu thích
├── discovery/
│   ├── package-info.java
│   ├── api/                 # /api/v1/places/*, HTTP DTOs
│   ├── application/
│   │   ├── port/            # GoogleDiscoveryPort, OwnedPlaceSearchPort
│   │   └── ...              # SearchPlacesUseCase, chính sách/bộ điều phối
│   ├── domain/              # SearchCommand, ngữ nghĩa nguồn/bán kính
│   └── infrastructure/
│       ├── google/          # adapter HTTP Google Places; bộ ánh xạ DTO/FieldMask
│       └── owned/           # tắt đến khi có bộ dữ liệu được phép; adapter dữ liệu kiểm thử
├── recommendation/
│   ├── package-info.java
│   ├── contract/            # OwnedPlaceRanker + các kiểu chỉ dành cho dữ liệu sở hữu
│   ├── application/         # chọn chiến lược
│   └── domain/              # chiến lược xếp hạng; bất biến về điểm/lý do
└── shared/
    ├── package-info.java
    └── contract/            # chỉ RequestId và trừu tượng lỗi kỹ thuật
```

`api` giữ vai trò HTTP như ADR-002; package `contract` được đặt tên riêng cho giao tiếp Java xuyên module. Module có thể bỏ package không có trách nhiệm cụ thể để tránh tạo interface khuôn mẫu cho CRUD đơn giản.

### 5.1 Trách nhiệm và phụ thuộc của từng tầng

| Tầng | Trách nhiệm | Tham chiếu được phép |
|---|---|---|
| `api` | Phân tích/kiểm tra HTTP, ánh xạ DTO, gọi ca sử dụng, ánh xạ phản hồi | `application` của chính module, kiểu `domain` cần cho ánh xạ, kiểu HTTP nội bộ, contract kỹ thuật dùng chung |
| `application` | Điều phối ca sử dụng, ranh giới giao dịch, chính sách; gọi port hoặc contract module được phép | `domain` nội bộ + trừu tượng port + `contract` của module được phép |
| `domain` | Mô hình/chính sách nghiệp vụ thuần, kiểm thử đơn vị độc lập | Kiểu giá trị nội bộ, thư viện chuẩn Java; không dùng Spring Web/JPA/DTO Google |
| `infrastructure` | Triển khai port đi ra, lưu trữ, bảo mật và HTTP client | Port/domain nội bộ; kiểu của nhà cung cấp và framework |
| `contract` | Interface và kiểu công khai, ổn định cho bên dùng trong cùng tiến trình | JDK/kiểu giá trị đơn giản; tránh kiểu riêng của nhà cung cấp và DTO REST |

**Cách áp dụng:** adapter phụ thuộc hướng vào trừu tượng port. Domain không được gọi HTTP client Google hay repository JPA. `api` của một module có thể dùng trực tiếp tầng application cùng module; giao tiếp *xuyên module* chỉ đi qua `contract`.

## 6. Ánh xạ quyền sở hữu ca sử dụng (OpenAPI v1 = 13 thao tác)

| Thao tác | Endpoint HTTP | Module sở hữu chính | Trách nhiệm của tầng application |
|---|---|---|---|
| `register` | POST `/api/v1/auth/register` | identity | Tạo tài khoản, bảo đảm tính duy nhất và băm mật khẩu |
| `login` | POST `/api/v1/auth/login` | identity | Xác thực, cấp access token và cookie refresh/CSRF |
| `refreshSession` | POST `/api/v1/auth/refresh` | identity | Xác thực và xoay vòng phiên làm mới dùng một lần |
| `logout` | POST `/api/v1/auth/logout` | identity | Thu hồi refresh token và xóa cookie |
| `getMe` | GET `/api/v1/users/me` | profile | Lấy `id`, `email`, `createdAt` qua `identity.contract.CurrentAccountReader` và ánh xạ thành `UserProfile` |
| `deleteMe` | DELETE `/api/v1/users/me` | profile | Điều phối xóa dữ liệu sở hữu qua API các module |
| `getPreferences` | GET `/api/v1/users/me/preferences` | profile | Đọc tùy chọn người dùng |
| `putPreferences` | PUT `/api/v1/users/me/preferences` | profile | Thay thế tùy chọn người dùng |
| `searchPlaces` | POST `/api/v1/places/search` | discovery | Áp dụng chính sách nguồn rồi tìm Nearby/Text hoặc dữ liệu sở hữu |
| `getPlaceDetails` | GET `/api/v1/places/{provider}/{placeId}` | discovery | Lấy chi tiết theo nguồn khi có yêu cầu |
| `listFavorites` | GET `/api/v1/favorites` | favorites | Liệt kê tham chiếu yêu thích dạng opaque |
| `addFavorite` | POST `/api/v1/favorites` | favorites | Lưu duy nhất bộ `(user, provider, placeId)` |
| `deleteFavorite` | DELETE `/api/v1/favorites/{favoriteId}` | favorites | Chỉ xóa mục yêu thích thuộc người dùng hiện tại |

Giai đoạn 1A không bổ sung endpoint phản hồi, đặt chỗ, đặt món, geocoding từ chuỗi hoặc phân tích dữ liệu.

## 7. Các kịch bản phối hợp

### 7.1 Khách tìm kiếm bằng Google Discovery

```mermaid
flowchart TD
    A[Guest sends search request] --> B[Discovery API validates request]
    B --> C[SearchPlacesUseCase checks source policy]
    C --> D{Filters supported?}
    D -->|No| E[Return HTTP 422]
    E --> F[Do not call Google]
    D -->|Yes| G{Query blank?}
    G -->|Yes| H[Call Nearby once]
    G -->|No| I[Call Text once]
    H --> J[Keep Google provider order]
    I --> J
    J --> K[Return attribution and coverage metadata]
    K --> L[Send HTTP response]
```

**Bất biến:** truy vấn trống → Nearby; truy vấn không trống → Text; chế độ Google từ chối `minRating`, `minUserRatingCount`, `openNow=true`, `query+placeType` và kiểu xếp hạng khác `PROVIDER_ORDER`. Kết quả tìm kiếm **không** được xếp hạng lại, lọc lại theo địa lý hoặc bổ sung điểm/khoảng cách do FoodRadar suy ra. Vòng tròn của Text chỉ mang nghĩa *ưu tiên*. Chỉ gọi Google Place Details khi người dùng yêu cầu xem chi tiết.

### 7.2 Luồng xếp hạng dữ liệu sở hữu (có cờ bật tính năng)

```mermaid
sequenceDiagram
    participant W as discovery.api
    participant D as discovery.application
    participant O as OwnedPlaceSearchPort
    participant R as recommendation.contract
    W->>D: tìm kiếm OWNED_DATA
    D->>D: kiểm tra nguồn khả dụng / cổng giấy phép
    D->>O: tìm ứng viên trong bán kính nghiêm ngặt + bộ lọc cứng
    O-->>D: ứng viên sở hữu/được cấp phép đã xác minh
    D->>R: xếp hạng(ứng viên đã xác minh, ngữ cảnh, chế độ)
    R-->>D: địa điểm đã xếp hạng + siêu dữ liệu điểm
    D-->>W: phản hồi tìm kiếm (OWNED_DATA)
```

- `OWNED_DATA` không được tái sử dụng ứng viên Google bằng cách tạo DTO `Owned` từ phản hồi Google.
- Khi nguồn sở hữu chưa được bật, thiếu bộ dữ liệu hợp pháp hoặc chưa qua cổng nguồn gốc/giấy phép, yêu cầu `OWNED_DATA` trả `503 OWNED_SOURCE_UNAVAILABLE` trước khi truy xuất hoặc xếp hạng; không chuyển sang Google hay dữ liệu tổng hợp. Trường hợp nguồn đã bật nhưng không có ứng viên trả `200` với `results: []`.
- Dữ liệu tổng hợp chỉ dùng cho kiểm thử hoặc bản demo cục bộ tách biệt; không bao giờ hiển thị dữ liệu tổng hợp như cơ sở kinh doanh có thật.
- Tìm kiếm chỉ giới hạn trong tập dữ liệu sở hữu đã lập chỉ mục; không tuyên bố bao phủ toàn thành phố.

### 7.3 Xóa tài khoản người dùng (giả định thiết kế cần rà soát: P1A-D01)

```mermaid
sequenceDiagram
    actor U as Người dùng đã đăng nhập
    participant P as profile.application
    participant F as favorites.contract
    participant I as identity.contract
    participant DB as PostgreSQL
    U->>P: DELETE /users/me (xác nhận)
    P->>I: currentUserId()
    P->>DB: bắt đầu giao dịch phối hợp
    P->>F: removeAllForUser(userId)
    F->>DB: xóa mục yêu thích do module sở hữu
    P->>DB: xóa tùy chọn do profile sở hữu
    P->>I: removeAuthenticatedAccount(userId)
    I->>DB: thu hồi/xóa phiên + xóa người dùng
    P->>DB: commit (hoặc rollback khi lỗi)
    P-->>U: 204 sau commit DB chính
```

**Quan trọng:** Đây là *thiết kế điều phối*, không phải mã đã chạy. Giai đoạn 1B ở [05](05-identity-security.md), [06](06-profile-module.md) và [08](08-database-design.md) chốt một `@Transactional`, FK `RESTRICT`, khóa theo user, xóa trên DB chính rồi mới trả 204. Chính sách sao lưu/kiểm toán và lưu giữ vẫn cần phê duyệt trước release. Identity là chủ sở hữu duy nhất được sửa bản ghi người dùng/phiên. Không dùng cascade khóa ngoại xuyên module để thay thế dọn dẹp nghiệp vụ.

### 7.4 Mục yêu thích và thông tin chi tiết

- Favorites chỉ lưu mã người dùng, nhà cung cấp, mã địa điểm của nhà cung cấp và siêu dữ liệu lúc tạo; các trường hiển thị của Google chỉ tồn tại trong phạm vi yêu cầu.
- Khi liệt kê mục yêu thích, không lấy hàng loạt hoặc lưu chi tiết Google Places; lúc người dùng mở chi tiết, việc tra cứu được giao cho `discovery` qua ca sử dụng HTTP `/places/{provider}/{placeId}` tường minh.
- `GET/POST/DELETE` của Favorites yêu cầu xác thực và kiểm tra chủ sở hữu; tham chiếu trùng trả `409` theo OpenAPI.

## 8. Ranh giới phi chức năng và khả năng mở rộng

| Mối quan tâm | Module/chủ sở hữu | Ranh giới Giai đoạn 1A; thiết kế về sau |
|---|---|---|
| Xác thực và token | identity | JWT ngắn hạn / refresh token opaque xoay vòng; Giai đoạn 1B chốt luồng bảo mật |
| Dữ liệu người dùng, xóa dữ liệu | profile + identity + favorites | Module tự dọn dữ liệu của mình; Giai đoạn 1B chốt giao dịch và lưu giữ |
| Hạn mức/chi phí/lỗi nhà cung cấp | discovery | Tối đa một lần gọi, không thử lại, có thời hạn chờ; Giai đoạn 1C/1E chốt chính sách chi tiết |
| Định dạng phản hồi lỗi | kiểu cơ bản trong shared + từng `api` | OpenAPI là nguồn chuẩn; Giai đoạn 1E chốt ánh xạ bộ xử lý |
| Ghi log yêu cầu | shared + adapter | Không ghi GPS chính xác, khóa hoặc payload Places thô; Giai đoạn 1E bổ sung đo lường |
| Cơ sở dữ liệu | identity/profile/favorites | PostgreSQL và Flyway; Giai đoạn 1B chốt SQL/ràng buộc |
| Nguồn sở hữu PostGIS | adapter owned của discovery | Chỉ bật sau khi vượt cổng pháp lý, nguồn gốc và bộ dữ liệu |
| Redis, nhắn tin, AI | không có trong MVP | Lập ADR/quyết định phạm vi mới khi chứng minh được nhu cầu |

## 9. Đánh đổi và các lối tắt bị loại

| Lối tắt | Lý do bị loại |
|---|---|
| Controller dùng trực tiếp repository của module khác | Phá vỡ quyền sở hữu và tính cô lập của kiểm thử tích hợp |
| Dùng chung `PlaceEntity` cho Google và dữ liệu sở hữu | Có nguy cơ vi phạm quyền theo từng nguồn; trộn lẫn mô hình với DTO |
| Đưa mọi mô hình nghiệp vụ vào `shared` | Tạo liên kết không giới hạn và đồ thị phụ thuộc thiếu ổn định |
| Để recommendation phụ thuộc DTO Google của discovery | Vô tình cho phép xếp hạng dựa trên dữ liệu nhà cung cấp |
| Dùng HTTP giữa các module trong cùng tiến trình | Tốn chi phí mạng/tuần tự hóa mà không có nhu cầu cô lập tương ứng |
| Dùng `@Async` hoặc hàng đợi cho tìm kiếm chính | Tìm kiếm cần phản hồi ngay; `@Async` không giải quyết tính bền vững |
| Thêm Redis/bộ nhớ đệm payload Google để giảm chi phí | Vi phạm phạm vi MVP đã duyệt và có thể vi phạm điều khoản nhà cung cấp |

## 10. Danh sách rà soát và truy vết

- [x] Phạm vi module và quyền sở hữu bảng đã được duyệt (ADR-001/003; SRS §5).
- [x] Quy ước đặt tên package và interface công khai đã được chấp thuận (ADR-002).
- [x] Ma trận và đồ thị phụ thuộc đã được rà soát, không có chu trình (ADR-001).
- [x] Giới hạn chế độ nguồn và quy tắc không xếp hạng từ dữ liệu Google đã được chấp thuận là bất biến (ADR-004/005/009).
- [x] Bộ điều phối xóa `profile → favorites.contract/identity.contract` đã được chấp thuận (P1A-D01).
- [x] Yêu cầu kiểm chứng bằng Spring Modulith đã được chấp thuận (phần kiểm chứng ADR-001).
- [x] Quyền sở hữu API bao phủ đủ 13 thao tác OpenAPI; không vô tình thêm/bớt endpoint.
- [x] Yêu cầu chưa giải quyết được ghi nhận thay vì âm thầm triển khai.

**Kết quả rà soát Giai đoạn 1A:** Chủ dự án chấp thuận P1A-D01..D06 ngày 2026-11-29. Mã nguồn và kiểm thử lúc chạy chưa được triển khai.
