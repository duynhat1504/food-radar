# Báo cáo thay đổi thiết kế backend FoodRadar

## Rà soát cuối 06-12-2026 (đã được chủ dự án chấp thuận)

Thêm [final-design-review.md](../architecture/final-design-review.md) với ma trận 14 issue, quyết định/amendment, đánh giá readiness và next action. Không xóa tài liệu lịch sử, không thêm mã ứng dụng, không commit/push. Các dòng dưới của báo cáo này là **hồ sơ thay đổi 01–04/12/2026**, gồm số giờ 720/840 và kết quả test 6/6 ở thời điểm đó; bản hiện hành là [roadmap](../planning/implementation-roadmap.md) và báo cáo mới. Hai tệp Word cũ đã bị người dùng xóa trước đợt rà soát này; không phải tài liệu hiện hành.

Tệp sửa: `README.md`, `MANIFEST.json`, `scripts/document_manifest.py`, `docs/architecture/design/schema.sql`, `docs/openapi.yaml`, SRS/architecture assessment/engineering risk register, roadmap, privacy/source/benchmark/recommendation/runbook/release/portfolio, ADR index + ADR-005/006/007/009/013, LLD-02/04/06/08/09/11/12/13/14, traceability JSON/Markdown, `tests/validate_contract.py`, `docs/operations/phase0-validation.md`, báo cáo này. Không có tệp xóa trong đợt này. Vấn đề P0-01..05 và P1-01..09 được liệt kê cụ thể trong báo cáo cuối; P1-06 còn cần refine các task sau spike.

Thay đổi quyết định đề xuất, chưa Accepted: advisory lock admission + 100 non-terminal; taxonomy seed bất biến suốt v1; cleanup theo FK/file verification/receipt; timestamp request so visit; phân loại 400/422; Phase 0 gate; re-estimate 892+148=1040h. Clarification: Flyway V1..V5 duy nhất, benchmark seeder tách import, ADR lịch sử có resolution note. OpenAPI thêm `taxonomyVersion` vào owned search response và mô tả thời gian/queue; schema thiết kế thêm `taxonomy_version`, `retired_at`, `file_deleted_at`. Đây là thay đổi hợp đồng/schema **trước implementation**, không phải migration đã chạy.

Static validation được mở rộng kiểm tra operation ID duy nhất, SRS/trace set, roadmap graph/giờ/ngày, response examples và link. Kết quả lệnh cuối trong [báo cáo cuối](../architecture/final-design-review.md) và [Phase 0](../operations/phase0-validation.md). Rủi ro còn lại: chủ dự án đã duyệt ngày 06-12-2026 amendment, compatibility/DDL spike NOT_RUN, 400/422 mapper chưa chạy, race admission/cleanup và restore chưa test; Phase 0 chưa GO, không nhận runtime PASS.

Lệnh thực chạy ngày 06-12-2026: `python -m unittest discover -s tests -p 'validate_*.py' -v` **9/9 PASS**; `python scripts/document_manifest.py --check` **62 hash PASS**; `git diff --check` **PASS**. Đây là kiểm tra tài liệu tĩnh; SQL execution, Java/PostgreSQL/Redis integration, security và benchmark **NOT_RUN**.

Ngày: 01-12-2026 (Asia/Saigon). Phạm vi: thiết kế, tài liệu và kiểm tra tĩnh trong repo. Bản checkout hiện không có ứng dụng Spring, hệ thống build, migration, Docker stack, CI hoặc API đã triển khai; tài liệu không khẳng định có kết quả chạy thật. Không tạo commit, push, tài nguyên cloud hay gọi API trả phí.

## Kết quả và quyết định

[SRS](../requirements/product-requirements.md), [HLD](../architecture/architecture-overview.md), [OpenAPI](../openapi.yaml) và [LLD](../architecture/lld/README.md) hiện mô tả **bản thiết kế lại của v1** với `/api/v1`, được chủ dự án chấp thuận ngày 04-12-2026. V1 chưa có ứng dụng hoặc client đã triển khai. Bản thiết kế OpenAPI v1 trước khi sửa được giữ nguyên từng byte trong [bản lưu](openapi-v1.yaml); commit `fad7a73` giữ nội dung ADR/LLD đã chấp thuận ban đầu. ADR-001..009 là hồ sơ quyết định ban đầu; ADR-010..015 đã được chấp thuận để điều chỉnh thiết kế v1, với phạm vi ghi trong [danh mục ADR](../architecture/adr/README.md). Redis và quy trình nhập dữ liệu bền vững thay đổi phạm vi MVP trong tài liệu, không tạo phiên bản sản phẩm mới.

Kiến trúc đích là modular monolith, cho phép vai trò API/worker triển khai riêng, dùng PostgreSQL/PostGIS, hai vai trò Redis cho giới hạn yêu cầu và cache, cùng worker nhập liệu có lease lưu trong PostgreSQL. Luồng Google hiển thị theo thứ tự nhà cung cấp, không cache hoặc xếp hạng nội dung Google. Luồng dữ liệu sở hữu/giả lập có thể xếp hạng riêng khi có quyền phù hợp. Tìm kiếm nội bộ áp dụng mọi bộ lọc bắt buộc trước ngưỡng an toàn 5.000 ứng viên; vượt ngưỡng trả lỗi rõ ràng. Các ADR/LLD quy định đặc trưng xếp hạng, dữ liệu thiếu, phiên bản, cách xử lý lỗi Redis, fencing job, tranh chấp phiên đăng nhập và cổng quyền dữ liệu. [SQL thiết kế](../architecture/design/schema.sql) chưa phải Flyway migration đã được chạy.

## Bộ tài liệu để rà soát

| Hạng mục | Tài liệu chính |
|---|---|
| Đánh giá kiến trúc/phương án | [Đánh giá](architecture-assessment.md), [công nghệ và nguồn](../engineering/technology-and-source-review.md), ADR-010..015 |
| Yêu cầu và hợp đồng API | SRS, OpenAPI v1, [ma trận truy vết](../requirements/requirements-traceability-matrix.md) (24 dòng) |
| Thiết kế vật lý và module | HLD, LLD-01..14, SQL thiết kế, [chiến lược nguồn](../data/data-source-strategy.md) |
| Bảo mật, riêng tư và độ tin cậy | [Mô hình đe dọa](../engineering/security-threat-model.md), [dữ liệu và riêng tư](../data/data-and-privacy.md), [sổ rủi ro](../engineering/engineering-risk-register.md) (20 rủi ro) |
| Vận hành | [Benchmark](../engineering/performance-benchmark-plan.md), [quan sát hệ thống](../operations/observability-plan.md), [runbook](../operations/deployment-runbook.md), [điều kiện phát hành](../operations/release-readiness.md) |
| Lộ trình và portfolio | [Lộ trình](../planning/implementation-roadmap.md) (90 task, mỗi task 8 giờ; 840 giờ kịch bản khả dĩ gồm dự phòng), [tình huống kỹ thuật](../engineering/performance-case-studies.md) (6 kế hoạch), [thang đánh giá portfolio](../planning/portfolio-readiness.md) |
| Tính toàn vẹn của bộ tài liệu | [Manifest](../../MANIFEST.json), [công cụ tạo manifest](../../scripts/document_manifest.py), [kiểm tra tĩnh](../../tests/validate_contract.py) |

## Tương thích và thay đổi hợp đồng API

Bản thiết kế `/api/v1` hiện hành thay đổi request/response so với bản v1 đã lưu: buộc chỉ rõ chế độ nguồn và dataset ID cho tìm kiếm nội bộ/giả lập, bổ sung job nhập liệu/danh mục và phiên bản của tùy chọn người dùng, đồng thời chuyển phân trang yêu thích sang con trỏ keyset có chữ ký. Vì chưa có server/client v1 được triển khai, đây là thay đổi tài liệu trước khi viết mã; không cần migration API hay chạy song song hai phiên bản. Java 25, Spring Boot 4.0.x, Spring Modulith 2.0.x, PostgreSQL 17/PostGIS 3.6 và Redis 8 là **các phiên bản ứng viên**; phải xác nhận bằng dự án tối thiểu có thể biên dịch và chạy container trước khi triển khai.

## Kiểm tra và giới hạn

Lệnh kiểm tra tĩnh: Python đi kèm runtime với các gói trong `requirements-docs.txt`, chạy `python -m unittest discover -s tests -p validate_contract.py -v`: **6/6 đạt** ngày 01-12-2026. Kiểm tra xác nhận cấu trúc OpenAPI 3.0.3 cùng các liên kết operation, nguồn, truy vết và tài liệu nội bộ. `git diff --check` không phát hiện lỗi khoảng trắng. OpenAPI lưu trữ giống hệt `git show HEAD:docs/openapi.yaml` theo từng byte (SHA-256 `b161cf5b8a3c71ea49caa4088576a137b28bf8a6653932b7973915d5649c7042`). Ba tệp Word/Markdown tham chiếu vốn chưa được Git theo dõi không bị sửa và được loại khỏi manifest.

Toàn bộ 36 tình huống kiểm thử runtime dự kiến và các tình huống hiệu năng đều **NOT_RUN**. Chưa có bằng chứng cấp quyền cho bộ dữ liệu địa điểm thực, Google live/billing/hiển thị hay phê duyệt phát hành công khai. Bước tiếp theo là chốt phiên bản dependency qua bản chạy tối thiểu rồi theo các cổng của lộ trình đã chấp thuận. Các mốc ngày ước tính giả định số giờ cố định mỗi tuần, chưa tính gián đoạn hoặc thời gian chờ phê duyệt bên ngoài.
