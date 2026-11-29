# FoodRadar — Low-Level Design

> **Trạng thái:** **Được chủ dự án chấp thuận toàn bộ LLD hiện tại ngày 2026-11-29.** Chấp thuận thiết kế; không đồng nghĩa ứng dụng Spring Boot, Flyway migration hoặc kiểm thử runtime đã được triển khai/chạy. Baseline: 9 ADR và SRS đã Accepted, [OpenAPI v1](../openapi.yaml). Các ngưỡng vận hành phải được đo và cấu hình theo môi trường trước production.

## Mục lục theo giai đoạn

| Tệp | Nội dung | Giai đoạn |
|---|---|---|
| [01-module-design.md](01-module-design.md) | Module, ownership và chiều phụ thuộc | 1A |
| [02-discovery-module.md](02-discovery-module.md) | Search Use Case, source policy, request/response mapping | 1C |
| [03-google-places-adapter.md](03-google-places-adapter.md) | Nearby/Text/Details, FieldMask, lỗi và call budget | 1C |
| [04-recommendation-module.md](04-recommendation-module.md) | Ba strategy, scoring, missing data, synthetic fixtures | 1D |
| [05-identity-security.md](05-identity-security.md) | JWT, refresh rotation, CSRF và concurrency | 1B |
| [06-profile-module.md](06-profile-module.md) | Preferences, current account, xóa tài khoản | 1B |
| [07-favorites-module.md](07-favorites-module.md) | Opaque references, ownership và unique race | 1B |
| [08-database-design.md](08-database-design.md) | PostgreSQL DDL, thứ tự Flyway, transaction/lock | 1B |
| [09-api-error-contracts.md](09-api-error-contracts.md) | Validation matrix và HTTP error semantics | 1E |
| [10-reliability-observability.md](10-reliability-observability.md) | Deadline, log, metric, quota và vận hành | 1E |
| [11-testing-strategy.md](11-testing-strategy.md) | Test matrix và tiêu chí nghiệm thu | 1E |

## Thứ tự nguồn chuẩn và thay đổi

1. [OpenAPI](../openapi.yaml) quyết định path, method, payload và HTTP status; [SRS](../product-requirements.md) quyết định phạm vi/nghiệp vụ.
2. [ADR-001..009](../adr/README.md) là quyết định kiến trúc Accepted; [HLD](../architecture-overview.md) và [Data/Privacy](../data-and-privacy.md) bổ sung bối cảnh.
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
