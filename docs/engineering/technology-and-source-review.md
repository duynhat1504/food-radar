# Rà soát công nghệ và nguồn dữ liệu

Trạng thái: **Accepted** cho hồ sơ đánh giá ngày 04-12-2026. Đã tham khảo các trang chính thức ngày 01-12-2026. Các phiên bản dưới đây là ứng viên, chưa chứng minh tương thích bằng biên dịch. Ở P0.03 phải kiểm tra lại bản vá được hỗ trợ, CVE, image container và cách BOM giải dependency; ghi digest image và dependency tree chính xác trước khi triển khai. CI không dùng tag `latest` trôi nổi.

## Nền tảng ứng viên và phương án thay thế

| Hạng mục | Lựa chọn | Lý do và phương án đơn giản hơn | Kiểm chứng / xét lại |
|---|---|---|---|
| Java | Java 25 LTS từ bản phân phối OpenJDK còn bảo trì | Dự án mới cần thời hạn hỗ trợ dài; Java 21 là phương án dự phòng nếu công cụ vướng | Compiler/test/toolchain cùng bản build; kiểm tra giấy phép bản phân phối |
| Spring | Boot 4.0.10 + Modulith 2.0.x (ứng viên 2.0.5) | Cùng thế hệ với baseline Boot 4 đã công bố; Boot 4.2 mới hơn nhưng chưa cần | BOM/dependency tree, ánh xạ Jackson, kiểm tra Modulith, smoke Security/Testcontainers; cập nhật hỗ trợ lúc bootstrap |
| Web/dữ liệu/bảo mật | MVC, Security, Data JPA, JDBC client, Flyway theo Boot BOM | JPA cho CRUD người dùng; SQL trực tiếp cho truy vấn không gian/claim/COPY | Không trộn phiên bản framework thủ công; chưa dùng WebFlux/jOOQ khi chưa đo nhu cầu |
| PostgreSQL/PostGIS | Ứng viên PostgreSQL 17.12 + PostGIS 3.6.4 | Nhánh PostgreSQL được hỗ trợ và PostGIS tương thích; chưa chọn PG19 chỉ vì mới nhất | Pin digest image tương thích có sẵn; chạy `postgis_full_version()`, nâng Flyway và test không gian |
| Redis | Redis 8, chốt bản vá được hỗ trợ ở P0.03 | Cần cho limiter/cache; không dùng module search/vector Redis | Ghi lựa chọn giấy phép; test Lua/ACL/eviction với client tương ứng; không dùng `latest` |
| Kiểm thử | JUnit/Mockito/Testcontainers theo BOM; chốt WireMock/ArchUnit ở P0.03 | DB/Redis thật cho tranh chấp; HTTP stub cho phụ thuộc trả phí | Kiểm chứng Java 25 với runner đã chọn và schema |
| API | YAML OpenAPI 3.0.3 là nguồn chuẩn | Phù hợp công cụ hiện có; không tạo collection như nguồn chuẩn thứ hai | Kiểm tra toàn schema và ví dụ; chỉ sinh collection khi có request runtime hữu ích |
| Vận hành | Docker/Compose, GitHub Actions, Actuator/Micrometer, Prometheus/Grafana | Stack cục bộ và metric tái lập được | Scan image, giới hạn tài nguyên, chạy non-root; chưa cần Kubernetes |
| Độ tin cậy | Deadline HTTP/semaphore bulkhead trước; Resilience4j circuit breaker khi xác nhận tương thích Boot | Ít chính sách, không retry Google; tự bảo trì breaker là chi phí | WireMock storm và test breaker; bỏ thư viện nếu chi phí tương thích/bảo trì lớn hơn lợi ích |
| Trace | Micrometer tracing / OpenTelemetry export ở P9 | Nối HTTP với job; log/metric có từ P1 | Kiểm toán lấy mẫu, cardinality và che dữ liệu; exporter cục bộ tùy chọn |
| Cloud/Terraform | Chọn nhà cung cấp cloud ở P11; Terraform là mở rộng P2 | Chưa có tài nguyên cloud, một VM không cần module đa đám mây giả định | Bảng chi phí tháng, diễn tập restore; dùng IaC khi nhu cầu dựng lại hoặc drift thành vấn đề thật |

[Lộ trình Java LTS](https://www.oracle.com/java/technologies/java-se-support-roadmap.html) xác định Java 25 là LTS. [Yêu cầu Boot 4.0](https://docs.spring.io/spring-boot/4.0/system-requirements.html) bao gồm Java 25. [Bản phát hành Modulith 2.0](https://spring.io/blog/2025/11/21/spring-modulith-2-0-ga-1-4-5-and-1-3-11-released/) xác lập baseline Boot 4; [repo chính thức](https://github.com/spring-projects/spring-modulith) cung cấp BOM ứng viên. Phụ lục hiện còn một dòng snapshot cũ nên không chứng minh mọi cặp bản vá. [Hỗ trợ PostgreSQL](https://www.postgresql.org/support/versioning/) và [tương thích PostGIS](https://www.postgis.net/development/compatibility/) ủng hộ các nhánh được chọn, không xác nhận Docker tag chưa thử. [Giấy phép Redis](https://redis.io/blog/agplv3/) bổ sung lựa chọn AGPLv3 từ Redis 8; ghi lựa chọn và nghĩa vụ triển khai.

## Bằng chứng nhà cung cấp và cách hiểu

| Nguồn chính thức | Quy tắc quan sát / hệ quả kỹ thuật |
|---|---|
| [Chính sách Places](https://developers.google.com/maps/documentation/places/web-service/policies) | Ngoại lệ lưu trữ và ghi công có giới hạn; chỉ giữ ID nhà cung cấp và hiển thị theo request. Cách trình bày danh sách/bản đồ phải được review riêng. |
| [Điều khoản Maps](https://cloud.google.com/maps-platform/terms) | Hạn chế scraping/nội dung dẫn xuất khiến Google không phù hợp làm mặc định cho tập dữ liệu xếp hạng owned. Quy tắc không xếp hạng lại/tự tính khoảng cách của FoodRadar là ranh giới sản phẩm thận trọng, không phải quyền mới. Kiểm tra điều khoản theo khu vực billing của tài khoản thực. |
| [Nearby](https://developers.google.com/maps/documentation/places/web-service/nearby-search), [Text](https://developers.google.com/maps/documentation/places/web-service/text-search), [trường dữ liệu](https://developers.google.com/maps/documentation/places/web-service/data-fields) | Phân biệt vòng tròn provider với location bias; FieldMask cố định; không dùng wildcard hay tự phân trang. |
| [Giá](https://developers.google.com/maps/billing-and-pricing/pricing) | Giá phụ thuộc SKU/tier/tài khoản; giữ bảng chi phí theo SKU có ngày, không suy ra ngân sách số đã được duyệt từ tài liệu. |
| [Bản quyền OSM](https://www.openstreetmap.org/copyright) | Nghĩa vụ ODbL về ghi công/chia sẻ tương tự cần review theo dataset; cơ sở dữ liệu ghép không tự do dùng vô điều kiện. |
| [Chính sách Nominatim](https://operations.osmfoundation.org/policies/nominatim/) | Dịch vụ công khai có giới hạn, cấm thu thập POI có hệ thống và autocomplete; không dùng làm backend nhập liệu. Dùng bản trích xuất được phép, không scrape geocoder công cộng. |
| [Khoảng cách PostGIS](https://postgis.net/docs/ST_DWithin.html) | Geography mặc định dùng mét/spheroid; lọc bounding box qua chỉ mục hỗ trợ điều kiện bán kính chính xác. |
| [pg_trgm](https://www.postgresql.org/docs/current/pgtrgm.html), [unaccent](https://www.postgresql.org/docs/current/unaccent.html) | Trigram và bỏ dấu hỗ trợ truy hồi; không chứng minh chất lượng tách từ tiếng Việt. |
| [PostgreSQL SELECT](https://www.postgresql.org/docs/17/sql-select.html) | SKIP LOCKED hữu ích cho worker queue, không bảo đảm snapshot nhất quán nói chung hoặc exactly-once. |
| [Redis Lua](https://redis.io/docs/latest/develop/programmability/eval-intro/) | Script nguyên tử phía server hỗ trợ cập nhật token bucket có ngưỡng; script chậm chặn việc khác. |
| [OWASP password storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html) | Tham số Argon2id cần hiệu chỉnh theo tài nguyên; test mật khẩu là cổng phát hành. |

Đã thử Orbit discovery theo quy trình kỹ thuật API Postman: trả đúng endpoint Nearby New cùng vài kết quả Text/autocomplete cũ. Bản tóm tắt Nearby dùng wildcard FieldMask, thiết kế này loại vì chi phí. Tài liệu nhà cung cấp chính thức ở trên là nguồn có thẩm quyền. `postman status` không được CLI đã cài hỗ trợ; chưa khởi tạo hay công bố Postman workspace. Không dùng credential nhà cung cấp hoặc gửi request Places tính phí.
