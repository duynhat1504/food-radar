# Kiến trúc đích của FoodRadar

Trạng thái: **Accepted v1**, chủ dự án chấp thuận bản thiết kế lại ngày 04-12-2026; bản sửa lập ngày 01-12-2026. [ADR-010..015](adr/README.md) mô tả thay đổi so với bản thiết kế v1 ban đầu. V1 chưa có mã ứng dụng chạy thật.

## Bối cảnh hệ thống và container

```mermaid
flowchart TB
    User[Khách / người dùng / operator được phép] --> Proxy[Ứng dụng khách cùng origin và TLS proxy]
    Proxy --> API[Vai trò API: Spring Boot modular monolith]
    API --> PG[(PostgreSQL + PostGIS: nguồn sự thật bền vững)]
    API --> RL[(Redis giới hạn: noeviction)]
    API --> RC[(Redis cache: có thể bỏ)]
    API --> Google[Google Places: có điều kiện]
    Worker[Vai trò worker: cùng artifact] --> PG
    Worker --> Files[Artifact bất biến do operator chuẩn bị]
    API --> Obs[Metric / log đã che dữ liệu / trace lấy mẫu]
    Worker --> Obs
    Obs --> Monitor[Prometheus / Grafana / OTel tùy chọn]
```

Ở môi trường cục bộ, một artifact mặc định chạy cả API và worker. Có thể triển khai worker riêng với CPU/heap/pool riêng nếu nhập liệu ảnh hưởng độ trễ API. Mã và schema vẫn thuộc cùng modular monolith; tách vai trò chỉ cô lập tài nguyên, không loại điểm lỗi chung ở DB.

## Đồ thị module và trách nhiệm

```mermaid
flowchart LR
    discovery --> catalog
    discovery --> recommendation
    discovery --> profile
    discovery --> identity
    discovery --> platform
    ingestion --> catalog
    ingestion --> identity
    ingestion --> platform
    profile --> favorites
    profile --> ingestion
    profile --> identity
    favorites --> identity
    identity --> platform
    catalog --> platform
```

Recommendation chỉ tính toán thuần, không gọi catalog/profile/Google. Platform chứa port kỹ thuật cho limiter/đồng hồ/telemetry, không phụ thuộc nghiệp vụ. Shared chỉ có các thành phần nền như RequestId/lỗi. Discovery sở hữu Google adapter và ngân sách nhà cung cấp. Catalog sở hữu nguồn/dataset/địa điểm/danh mục; ingestion sở hữu artifact/job/checkpoint. Identity sở hữu user/family/token, profile sở hữu preferences, favorites sở hữu tham chiếu yêu thích. Gọi xuyên module qua `contract`, không dùng repository/EntityManager/SQL/JPA association của module khác. [LLD module](lld/01-module-design.md) là nguồn chuẩn về phụ thuộc.

## Thành phần và luồng tìm kiếm

```mermaid
flowchart TD
    Request --> Validate[Xác thực schema và credential nếu có]
    Validate --> Policy[Chính sách theo khả năng nguồn]
    Policy --> Admit[Admission theo tốc độ / tính năng / chi phí]
    Admit --> Source{Nguồn được chọn}
    Source -->|Google| Adapter[Nearby hoặc Text: một lần thử]
    Adapter --> Display[Thứ tự nhà cung cấp và ghi công]
    Source -->|Owned hoặc synthetic| Normalize[Chuẩn hóa ý định]
    Normalize --> Context[Snapshot nguồn / preferences / cấu hình]
    Context --> Retrieve[PostGIS + văn bản + bộ lọc cứng]
    Retrieve --> Cap{Ứng viên đủ điều kiện <= 5000}
    Cap -->|Không| Reject[422 SEARCH_TOO_BROAD]
    Cap -->|Có| Rank[Đặc trưng / điểm ổn định / top-K]
    Rank --> Explain[Lý do đã biết / bằng chứng thiếu / phiên bản]
    Explain --> Response[Phản hồi và telemetry có ngưỡng]
    Display --> Response
```

Google không đi vào trích xuất đặc trưng, lọc hay cá nhân hóa cục bộ. Không có fallback nguồn ngầm. Top-K owned chỉ nằm trong một snapshot hợp pháp được chọn, không đại diện cả thành phố.

## Trình tự tìm kiếm

```mermaid
sequenceDiagram
    actor U as Client
    participant D as Discovery
    participant C as Catalog contract
    participant P as Profile contract
    participant R as Recommendation
    U->>D: nguồn/dataset/vị trí/điều kiện
    D->>D: kiểm tra / xác thực nếu có / admission
    D->>C: snapshot có quyền + projection đủ điều kiện (tối đa 5001)
    C-->>D: phiên bản và ứng viên, hoặc báo tràn
    opt personalize=true
        D->>P: preferences của người dùng đã xác thực
        P-->>D: preferences bất biến và phiên bản
    end
    D->>R: ứng viên/ngữ cảnh/cấu hình có phiên bản
    R-->>D: top-K/lý do/mức đầy đủ
    D-->>U: nguồn/phiên bản/độ bao phủ/kết quả
```

Đọc snapshot catalog trong giao dịch REPEATABLE READ có thời hạn. Không có giao dịch bao trùm Redis, Google hoặc phép xếp hạng trong ứng dụng. Rút quyền nguồn áp dụng cho request mới; request đã chọn snapshot có thể hoàn thành trong deadline 4 giây, không bảo đảm hủy ngay lập tức.

## Luồng cache

```mermaid
sequenceDiagram
    participant D as Details
    participant C as Catalog DB
    participant R as Redis cache
    D->>C: phiên bản đang hoạt động và quyền nguồn
    C-->>D: phiên bản V
    D->>R: GET details:dataset:V:place
    alt không có cache
        D->>C: projection chi tiết bất biến của V
        C-->>D: các trường được cấp quyền
        D->>R: SET có giới hạn, TTL+jitter
    end
    D-->>D: trả V; request sau lại xác định phiên bản hoạt động
```

## Luồng nhập liệu bền vững

```mermaid
sequenceDiagram
    actor O as Operator
    participant A as Import API
    participant DB as PostgreSQL
    participant W as Worker
    O->>A: artifact đã duyệt và Idempotency-Key
    A->>DB: giao dịch: phân quyền và tạo job/version PENDING
    DB-->>A: đã commit
    A-->>O: 202 và Location
    W->>DB: SKIP LOCKED claim / thế hệ lease
    loop các chunk có ngưỡng
        W->>DB: fencing + batch catalog + checkpoint trong một giao dịch
    end
    W->>DB: kiểm tra quyền/số đếm; kích hoạt version + COMPLETED nguyên tử
    O->>A: hỏi trạng thái job riêng tư
    A-->>O: trạng thái/tiến độ/lỗi an toàn
```

Không có tác dụng phụ bắt buộc vượt ranh giới giao dịch DB. Telemetry sau commit chỉ là best effort; tính đúng cache dựa trên key phiên bản bất biến. Chỉ thêm outbox khi consumer bên ngoài thật sự cần công bố đáng tin cậy.

## Ranh giới triển khai và lỗi

```mermaid
flowchart LR
    LB[TLS proxy chuyển IP đáng tin] --> A1[API 1]
    LB --> A2[API 2]
    A1 --> DB[(PostgreSQL/PostGIS dùng chung)]
    A2 --> DB
    W[Worker: pool riêng] --> DB
    A1 --> R[(Các vai trò Redis dùng chung)]
    A2 --> R
    DB --> Backup[Backup mã hóa và đối chiếu việc xóa]
```

Google lỗi chỉ ảnh hưởng request Google. Cache lỗi dùng fallback DB có giới hạn. Limiter lỗi từ chối admission nhạy chi phí; đăng xuất/xóa dùng giới hạn cục bộ khẩn cấp. DB lỗi chặn auth/catalog/job cần dữ liệu có thẩm quyền và trả 503. Readiness kiểm tra DB/schema/config, không phụ thuộc Google tùy chọn. Khi tắt, worker ngừng claim rồi xử lý hết chunk đang làm; công việc bị crash được khôi phục nhờ lease. Một host với hai API instance chứng minh phối hợp, không phải HA. [LLD độ tin cậy](lld/10-reliability-observability.md) và [runbook](../operations/deployment-runbook.md) quy định tài nguyên và khôi phục.
