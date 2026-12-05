# Báo cáo thay đổi thiết kế backend FoodRadar

Ngày: 01-12-2026 (Asia/Saigon). Phạm vi: thiết kế, tài liệu và kiểm tra tĩnh trong repo. Bản checkout hiện không có ứng dụng Spring, hệ thống build, migration, Docker stack, CI hoặc API đã triển khai; tài liệu không khẳng định có kết quả chạy thật. Không tạo commit, push, tài nguyên cloud hay gọi API trả phí.

## Kết quả và quyết định

[SRS](product-requirements.md), [HLD](architecture-overview.md), [OpenAPI](openapi.yaml) và [LLD](lld/README.md) hiện mô tả **bản thiết kế lại của v1** với `/api/v1`, được chủ dự án chấp thuận ngày 04-12-2026. V1 chưa có ứng dụng hoặc client đã triển khai. Bản thiết kế OpenAPI v1 trước khi sửa được giữ nguyên từng byte trong [bản lưu](history/openapi-v1.yaml); commit `fad7a73` giữ nội dung ADR/LLD đã chấp thuận ban đầu. ADR-001..009 là hồ sơ quyết định ban đầu; ADR-010..015 đã được chấp thuận để điều chỉnh thiết kế v1, với phạm vi ghi trong [danh mục ADR](adr/README.md). Redis và quy trình nhập dữ liệu bền vững thay đổi phạm vi MVP trong tài liệu, không tạo phiên bản sản phẩm mới.

Kiến trúc đích là modular monolith, cho phép vai trò API/worker triển khai riêng, dùng PostgreSQL/PostGIS, hai vai trò Redis cho giới hạn yêu cầu và cache, cùng worker nhập liệu có lease lưu trong PostgreSQL. Luồng Google hiển thị theo thứ tự nhà cung cấp, không cache hoặc xếp hạng nội dung Google. Luồng dữ liệu sở hữu/giả lập có thể xếp hạng riêng khi có quyền phù hợp. Tìm kiếm nội bộ áp dụng mọi bộ lọc bắt buộc trước ngưỡng an toàn 5.000 ứng viên; vượt ngưỡng trả lỗi rõ ràng. Các ADR/LLD quy định đặc trưng xếp hạng, dữ liệu thiếu, phiên bản, cách xử lý lỗi Redis, fencing job, tranh chấp phiên đăng nhập và cổng quyền dữ liệu. [SQL thiết kế](design/schema.sql) chưa phải Flyway migration đã được chạy.

## Bộ tài liệu để rà soát

| Hạng mục | Tài liệu chính |
|---|---|
| Đánh giá kiến trúc/phương án | [Đánh giá](architecture-assessment.md), [công nghệ và nguồn](technology-and-source-review.md), ADR-010..015 |
| Yêu cầu và hợp đồng API | SRS, OpenAPI v1, [ma trận truy vết](requirements-traceability-matrix.md) (24 dòng) |
| Thiết kế vật lý và module | HLD, LLD-01..14, SQL thiết kế, [chiến lược nguồn](data-source-strategy.md) |
| Bảo mật, riêng tư và độ tin cậy | [Mô hình đe dọa](security-threat-model.md), [dữ liệu và riêng tư](data-and-privacy.md), [sổ rủi ro](engineering-risk-register.md) (20 rủi ro) |
| Vận hành | [Benchmark](performance-benchmark-plan.md), [quan sát hệ thống](observability-plan.md), [runbook](deployment-runbook.md), [điều kiện phát hành](release-readiness.md) |
| Lộ trình và portfolio | [Lộ trình](implementation-roadmap.md) (90 task, mỗi task 8 giờ; 840 giờ kịch bản khả dĩ gồm dự phòng), [tình huống kỹ thuật](performance-case-studies.md) (6 kế hoạch), [thang đánh giá portfolio](portfolio-readiness.md) |
| Tính toàn vẹn của bộ tài liệu | [Manifest](../MANIFEST.json), [công cụ tạo manifest](../scripts/document_manifest.py), [kiểm tra tĩnh](../tests/validate_contract.py) |

## Tương thích và thay đổi hợp đồng API

Bản thiết kế `/api/v1` hiện hành thay đổi request/response so với bản v1 đã lưu: buộc chỉ rõ chế độ nguồn và dataset ID cho tìm kiếm nội bộ/giả lập, bổ sung job nhập liệu/danh mục và phiên bản của tùy chọn người dùng, đồng thời chuyển phân trang yêu thích sang con trỏ keyset có chữ ký. Vì chưa có server/client v1 được triển khai, đây là thay đổi tài liệu trước khi viết mã; không cần migration API hay chạy song song hai phiên bản. Java 25, Spring Boot 4.0.x, Spring Modulith 2.0.x, PostgreSQL 17/PostGIS 3.6 và Redis 8 là **các phiên bản ứng viên**; phải xác nhận bằng dự án tối thiểu có thể biên dịch và chạy container trước khi triển khai.

## Kiểm tra và giới hạn

Lệnh kiểm tra tĩnh: Python đi kèm runtime với các gói trong `requirements-docs.txt`, chạy `python -m unittest discover -s tests -p validate_contract.py -v`: **6/6 đạt** ngày 01-12-2026. Kiểm tra xác nhận cấu trúc OpenAPI 3.0.3 cùng các liên kết operation, nguồn, truy vết và tài liệu nội bộ. `git diff --check` không phát hiện lỗi khoảng trắng. OpenAPI lưu trữ giống hệt `git show HEAD:docs/openapi.yaml` theo từng byte (SHA-256 `b161cf5b8a3c71ea49caa4088576a137b28bf8a6653932b7973915d5649c7042`). Ba tệp Word/Markdown tham chiếu vốn chưa được Git theo dõi không bị sửa và được loại khỏi manifest.

Toàn bộ 36 tình huống kiểm thử runtime dự kiến và các tình huống hiệu năng đều **NOT_RUN**. Chưa có bằng chứng cấp quyền cho bộ dữ liệu địa điểm thực, Google live/billing/hiển thị hay phê duyệt phát hành công khai. Bước tiếp theo là chốt phiên bản dependency qua bản chạy tối thiểu rồi theo các cổng của lộ trình đã chấp thuận. Các mốc ngày ước tính giả định số giờ cố định mỗi tuần, chưa tính gián đoạn hoặc thời gian chờ phê duyệt bên ngoài.
