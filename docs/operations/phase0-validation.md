# FoodRadar Giai đoạn 0 – Bằng chứng kiểm tra

## Rà soát tĩnh 06-12-2026 — Phase 0 chưa GO

Đợt rà soát cuối cập nhật [14 vấn đề](../architecture/final-design-review.md), OpenAPI/schema thiết kế/roadmap và validator. Unittest tĩnh **9/9 PASS**, manifest **62 hash PASS**, `git diff --check` **PASS** ngày 06-12-2026; lệnh/môi trường/giới hạn ở cuối báo cáo đó. Tất cả test runtime trong ma trận vẫn **NOT_RUN**. P0.03/P0.04 technical spike (Java/BOM/Spring/Modulith/Flyway/Testcontainers/PostGIS/Redis/Security, SQL DDL/extension và Jackson 400/422) **NOT_RUN**; chưa có bằng chứng compatibility hoặc chạy schema. Chủ dự án đã duyệt amendment mới ngày 06-12-2026. Vì vậy Phase 0 **NO-GO để chuyển P1** cho tới khi các gate trong [roadmap](../planning/implementation-roadmap.md) đạt. Các số 6/6, 16/16 bên dưới là bằng chứng lịch sử tại ngày ghi tương ứng, không phải kết quả của lần sửa này.

## Rà soát tĩnh bản thiết kế lại v1 — 2026-12-01

Lệnh: dùng Python kèm các phụ thuộc trong `requirements-docs.txt`, chạy `python -m unittest discover -s tests -p validate_contract.py -v`. Kết quả: **đạt 6/6**. Bộ kiểm tra xác minh cấu trúc OpenAPI 3.0.3, danh mục 17 operation, sự tách biệt request theo nguồn, liên kết của 24 yêu cầu đến ADR/LLD/operation/bảng/tác vụ/test, các liên kết nội bộ, 90 tác vụ trong roadmap và dấu mốc của ADR/schema đề xuất. `scripts/document_manifest.py --check` xác minh hàm băm của các tệp được biên soạn sau lần ghi cuối. Đây chỉ là kiểm tra tĩnh; mọi kiểm thử nghiệm thu runtime trong ma trận truy vết vẫn **NOT_RUN**. Bộ kiểm tra quy tắc mô phỏng cũ gồm 16 test đã được thay vì gắn với `/api/v1` và mô phỏng hành vi, không kiểm thử một bản triển khai thật.

Giới hạn đã biết: chưa có ứng dụng/bản build Java, chưa chạy Flyway, chưa có container PostgreSQL/PostGIS/Redis, kiểm thử tích hợp HTTP, benchmark, lượt gọi Google, triển khai hoặc cấp phép dữ liệu. `docs/architecture/design/schema.sql` là mô hình vật lý đề xuất, chưa phải migration đã kiểm thử. Khả năng tương thích của package bên ngoài và giá dịch vụ cần được xác minh bằng spike triển khai có khóa phiên bản. Bằng chứng lịch sử dưới đây mô tả v1 tại ngày ghi nhận.

## Rà soát tĩnh bản thiết kế v1 ban đầu trong lịch sử

**Ngày:** 2026-11-09

## Công việc đã thực hiện

- `FoodRadar_All_ADRs.md` từng được tạo để rà soát; đã bỏ khỏi bộ tài liệu gọn này để tránh lặp nội dung ADR.
- Liên kết và tham chiếu OpenAPI được kiểm tra lại trên bộ tài liệu gọn khi đóng gói.
- `python -m unittest discover -s tests -p validate_contract.py -v`: **đạt 16/16** kiểm tra unit/quy tắc/hợp đồng tĩnh ở chế độ offline tại thời điểm đó.
- Phân tích YAML bằng PyYAML; kiểm tra 13 operation OpenAPI riêng biệt trên 10 path; mọi đích `$ref` nội bộ đều tồn tại.

## Phạm vi của bằng chứng kiểm tra

**Đã xác minh offline:** cấu trúc API tĩnh, định tuyến mô phỏng và quy tắc lọc không hỗ trợ, metadata bán kính/vùng phủ rõ ràng, thuộc tính điểm thuộc nguồn sở hữu được mô phỏng, quy tắc không chấm điểm Google, yêu cầu xác thực/CSRF và phân loại mã lỗi.

**Chưa xác minh:** ứng dụng Spring Boot thật (chưa được cung cấp), schema PostgreSQL/PostGIS dùng trong sản xuất, API Google Places thật, cấu hình thanh toán/quota Google, độ trễ/độ chính xác thực tế của nhà cung cấp, nhãn hiệu trên giao diện, chấp thuận pháp lý/nhà cung cấp, thực thi PowerShell trên Windows và benchmark tải k6. Không có hoặc sử dụng thông tin xác thực API trong lần rà soát này.

## Bảo toàn nguồn

Bộ tài liệu chỉ chứa các ADR riêng lẻ mới nhất đã chỉnh sửa và tài liệu hỗ trợ hiện hành. Các tệp ZIP cũ và bản chụp rà soát được loại trừ. Cả chín ADR được chủ dự án chấp thuận ngày 2026-11-20; việc đó không thay đổi giới hạn xác minh nêu trên.
