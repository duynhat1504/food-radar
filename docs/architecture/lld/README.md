# FoodRadar — Thiết kế chi tiết (LLD)

> **Trạng thái:** LLD-01..11 của bản thiết kế v1 ban đầu được chấp thuận ngày 2026-11-29. Bộ LLD hiện hành viết lại cho **cùng v1** ngày 2026-12-01, được chủ dự án chấp thuận ngày 04-12-2026. Bản cũ xem trong Git tại `fad7a73` và [OpenAPI v1 trước khi sửa](../../history/openapi-v1.yaml). Chưa có mã ứng dụng v1.

Đọc [SRS v1](../../requirements/product-requirements.md), [ADR-010..015](../adr/README.md) và [OpenAPI v1](../../openapi.yaml) cùng bộ LLD hiện tại. Các đoạn dưới ghi quyết định/điều kiện nghiệm thu của bản thiết kế ban đầu làm lịch sử; chấp thuận tài liệu hiện hành không xác nhận triển khai đã đạt các điều kiện đó.

## Mục lục theo giai đoạn

| Tệp | Nội dung | Giai đoạn |
|---|---|---|
| [01-module-design.md](01-module-design.md) | Module, quyền sở hữu và chiều phụ thuộc | 1A |
| [02-discovery-module.md](02-discovery-module.md) | Luồng tìm kiếm, chính sách nguồn và ánh xạ request/response | 1C |
| [03-google-places-adapter.md](03-google-places-adapter.md) | Nearby/Text/Details, FieldMask, lỗi và ngân sách lượt gọi | 1C |
| [04-recommendation-module.md](04-recommendation-module.md) | Ba chiến lược, chấm điểm, dữ liệu thiếu và mẫu tổng hợp | 1D |
| [05-identity-security.md](05-identity-security.md) | JWT, luân chuyển refresh, CSRF và xử lý đồng thời | 1B |
| [06-profile-module.md](06-profile-module.md) | Tùy chọn, tài khoản hiện tại và xóa tài khoản | 1B |
| [07-favorites-module.md](07-favorites-module.md) | Tham chiếu opaque, quyền sở hữu và tranh chấp ràng buộc duy nhất | 1B |
| [08-database-design.md](08-database-design.md) | PostgreSQL DDL, thứ tự Flyway, giao dịch/khóa | 1B |
| [09-api-error-contracts.md](09-api-error-contracts.md) | Ma trận xác minh và ngữ nghĩa lỗi HTTP | 1E |
| [10-reliability-observability.md](10-reliability-observability.md) | Deadline, log, metric, quota và vận hành | 1E |
| [11-testing-strategy.md](11-testing-strategy.md) | Ma trận kiểm thử và tiêu chí nghiệm thu | 1E |
| [12-catalog-geospatial.md](12-catalog-geospatial.md) | PostGIS, nguồn gốc, truy hồi và tìm văn bản | Bổ sung |
| [13-redis-design.md](13-redis-design.md) | Giới hạn tốc độ, cache và chính sách xử lý lỗi | Bổ sung |
| [14-ingestion-jobs.md](14-ingestion-jobs.md) | Job bền vững, lease và công bố dữ liệu | Bổ sung |

## Thứ tự nguồn chuẩn và thay đổi

1. [OpenAPI](../../openapi.yaml) quyết định path, method, payload và HTTP status; [SRS](../../requirements/product-requirements.md) quyết định phạm vi/nghiệp vụ.
2. [ADR-001..009](../adr/README.md) là quyết định kiến trúc Accepted; [HLD](../architecture-overview.md) và [Data/Privacy](../../data/data-and-privacy.md) bổ sung bối cảnh.
3. LLD này cụ thể hóa thiết kế, không tự cấp giấy phép Google, dữ liệu owned hay quyền phát hành. Nếu thay đổi contract HTTP, cập nhật OpenAPI/SRS qua review; nếu thay đổi ADR Accepted, ghi quyết định thay thế phù hợp.

Quy ước package: `api` là REST transport theo ADR-002; `contract` là Java named interface cho module khác theo [01](01-module-design.md). `identity`/`profile`/`favorites` sở hữu bốn bảng MVP; `discovery`/`recommendation` không lưu payload Google. `OWNED_DATA` public vẫn tắt cho đến khi có dữ liệu thật đủ quyền. Search Google không tự retry, không đổi thứ tự hoặc tính score/distance dẫn xuất.

## Quyết định đã được chấp thuận

- Cấu trúc public contract Java và ownership, bao gồm `CurrentAccountReader`, coordinator xóa và tên package `contract`.
- Thiết kế JWT/refresh, cookie/CSRF, DDL/Flyway, transaction và concurrency như tài liệu tương ứng.
- Ngữ nghĩa replay: request refresh dùng lại token cũ thu hồi family; ngưỡng TTL/timeout là cấu hình thiết kế cần hiệu chỉnh bằng phép đo.
- Owned source chỉ bật khi có dữ liệu hợp pháp; synthetic chỉ dùng test/demo cô lập; điều kiện attribution/release vẫn là cổng thực thi.

Biên bản chấp thuận: chủ dự án chấp thuận toàn bộ nội dung bộ LLD hiện tại ngày **2026-11-29**. Thay đổi thiết kế về sau cần review và cập nhật tài liệu liên quan; triển khai, kiểm thử runtime và phê duyệt release được theo dõi riêng.

## Điều kiện hoàn thành

Thiết kế được review nhất quán với 13 OpenAPI operations và 9 ADR; khi có source, CI phải chạy Flyway/Testcontainers, Spring Modulith/ArchUnit, WireMock, security/contract tests, load test stub. Bằng chứng live Google, quyền dữ liệu, billing/quota, Privacy/Terms và phê duyệt release là cổng độc lập. Không đánh dấu đạt chỉ vì có tài liệu hoặc script synthetic.
