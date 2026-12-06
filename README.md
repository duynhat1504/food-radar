# FoodRadar

Hệ thống tìm địa điểm ăn uống theo vị trí và gợi ý có giải thích, sử dụng dữ liệu do dự án sở hữu hoặc được cấp quyền sử dụng độc lập.

**Trạng thái:** Chủ dự án chấp thuận baseline thiết kế v1 ngày 04-12-2026; đợt rà soát 06-12-2026 có amendment **đã được chủ dự án phê duyệt ngày 06-12-2026** trong [báo cáo cuối](docs/architecture/final-design-review.md). V1 chưa có ứng dụng Spring Boot, technical spike Phase 0, kiểm thử runtime hay benchmark. ADR-001–009 là hồ sơ quyết định ban đầu; xem [danh mục ADR](docs/architecture/adr/README.md) và [báo cáo thay đổi](docs/history/change-report.md).

## Chức năng trong thiết kế đã chấp thuận

- Tìm kiếm trong bộ dữ liệu được chọn theo bán kính chính xác, tên/danh mục tiếng Việt, giá và giờ mở cửa đã được xác minh.
- Xếp hạng theo khoảng cách, điểm đánh giá đã điều chỉnh hoặc mức độ phù hợp có giải thích; có thể sử dụng tùy chọn đã lưu.
- Nhập bộ dữ liệu hợp pháp bằng job PostgreSQL bền vững, có thể tiếp tục sau lỗi.
- Giới hạn yêu cầu trên nhiều instance bằng Redis và cache chi tiết địa điểm nội bộ theo phiên bản.
- Tích hợp Google riêng, có điều kiện; giữ thứ tự và thông tin ghi công do nhà cung cấp yêu cầu.

```mermaid
flowchart LR
    Client[Ứng dụng khách] --> API[Spring Boot modular monolith]
    API --> DB[(PostgreSQL / PostGIS)]
    API --> Redis[(Redis: giới hạn và cache)]
    API --> Google[Google Places: có điều kiện]
    Worker[Worker nhập liệu: cùng artifact] --> DB
    API --> Metrics[Micrometer / Prometheus / Grafana]
```

Stack ứng viên: Java 25 LTS, Spring Boot 4, MVC/Security/Data JPA, SQL trực tiếp, Flyway, PostGIS, Redis, Modulith/ArchUnit, Testcontainers, WireMock và k6. Khả năng tương thích chính xác phải được kiểm chứng bằng bước khởi tạo tối thiểu nêu trong [đánh giá công nghệ](docs/engineering/technology-and-source-review.md).

## Kiểm tra tài liệu

Chưa có lệnh khởi chạy ứng dụng. Với Python 3.12 trở lên:

```sh
python -m venv .validation-deps/venv
# Kích hoạt môi trường này trong shell, sau đó:
python -m pip install -r requirements-docs.txt
python -m unittest discover -s tests -p 'validate_*.py' -v
python scripts/document_manifest.py --check
```

## Tài liệu kỹ thuật

Tài liệu hiện hành nằm trong `docs/requirements`, `docs/architecture`, `docs/data`, `docs/engineering`, `docs/operations` và `docs/planning`. `docs/history` lưu hồ sơ cũ; [OpenAPI hiện hành](docs/openapi.yaml) nằm riêng ở gốc `docs/`.

| Tài liệu | Nội dung |
|---|---|
| [Yêu cầu](docs/requirements/product-requirements.md) | Phạm vi, vai trò và tiêu chí nghiệm thu có thể đo |
| [Kiến trúc](docs/architecture/architecture-overview.md) / [danh mục ADR](docs/architecture/adr/README.md) | Ranh giới module, phương án và trạng thái phê duyệt |
| [OpenAPI v1 hiện hành](docs/openapi.yaml) / [danh mục LLD](docs/architecture/lld/README.md) | HTTP, SQL, giao dịch, Redis và worker |
| [Chiến lược nguồn dữ liệu](docs/data/data-source-strategy.md) | Quyền sử dụng, xuất xứ và giới hạn dữ liệu giả lập |
| [Lộ trình](docs/planning/implementation-roadmap.md) | Task, phụ thuộc, công sức và các kịch bản hoàn thành |
| [Kế hoạch benchmark](docs/engineering/performance-benchmark-plan.md) / [đánh giá gợi ý](docs/engineering/recommendation-evaluation.md) | Phép đo dự kiến; chưa có kết quả thực nghiệm |
| [Các tình huống kỹ thuật](docs/engineering/performance-case-studies.md) | Câu chuyện phỏng vấn chờ bằng chứng triển khai |
| [Mức sẵn sàng portfolio](docs/planning/portfolio-readiness.md) / [cổng phát hành](docs/operations/release-readiness.md) | Bằng chứng cần có trước khi đưa ra tuyên bố |

## Demo, kiểm thử và giới hạn hiện tại

**Chưa triển khai demo chạy thật.** Bằng chứng kiểm tra tĩnh có trong [Phase 0](docs/operations/phase0-validation.md); chúng không chứng minh tính bảo mật, độ đúng giao dịch hay hiệu năng. **Chưa đo benchmark.**

Bộ dữ liệu giả lập giúp phát triển mà không cần thông tin xác thực thật, nhưng không chứng minh độ bao phủ, độ mới hoặc mức phù hợp với người dùng của địa điểm thực. Nội dung Google không được đưa vào thuật toán xếp hạng riêng hay cache trong cơ sở dữ liệu/Redis. Quyền dùng dữ liệu công khai, ghi công, quyền riêng tư, kiểm soát chi phí và khôi phục là các cổng độc lập.

Mục tiêu là bằng chứng năng lực backend Cấp 2; vận hành Cấp 3 là giai đoạn riêng. Không áp đặt hạn 31-12. [Lộ trình](docs/planning/implementation-roadmap.md) chứa ước lượng mới đã được phê duyệt; các tệp Word cũ đã được xóa khỏi repo.
