# Sổ rủi ro kỹ thuật

**Bổ sung rà soát 06-12-2026, đã được duyệt ngày 06-12-2026:** admission job đồng thời có thể vượt 100 nếu một đường FAILED→RETRYING bỏ khóa; test 101 create/retry với PostgreSQL thật trước P3 GO. Cleanup có thể bị FK RESTRICT chặn hoặc xóa payload khi reader/job còn dùng; đo backlog, kiểm tra thứ tự khóa/FK, crash file deletion và restore receipt trước P8/P11 GO. Taxonomy đổi tại chỗ hoặc cache key thiếu version làm sai kết quả; giữ seed immutable, test mismatch trước P5/P6 GO. Technical spike/DDL chưa chạy là blocker Phase 0→P1; static PASS không hạ mức rủi ro runtime.

Trạng thái: **Accepted** cho hồ sơ rủi ro ngày 04-12-2026; bản đề xuất lập ngày 01-12-2026. Chủ dự án chịu trách nhiệm quyết định; “người triển khai” là chủ dự án có agent hỗ trợ, không phải nhóm review độc lập. Xác suất/tác động chỉ định tính trước khi có runtime. Vi phạm P0 chặn phần phát hành liên quan dù lịch trình thế nào.

| ID / nhóm | Rủi ro | Xác suất / tác động | Tín hiệu kích hoạt | Giảm thiểu / dự phòng | Người chịu trách nhiệm / cổng |
|---|---|---|---|---|---|
| R01 Quyền dữ liệu | Quyền từ đối tác/nguồn mở không đủ | Cao / nghiêm trọng | Thiếu văn bản cấp quyền/không rõ nguồn gốc | Tắt nguồn; tiếp tục synthetic; review bằng chứng | Chủ dự án / dữ liệu công khai |
| R02 Kinh doanh | Độ bao phủ/độ mới địa điểm thật thấp | Cao / cao | Nhiều query rỗng hoặc dữ kiện hết hạn trong pilot | Báo độ bao phủ; thu hẹp pilot; lấy dataset được phép | Chủ dự án / gợi ý công khai |
| R03 Kiến trúc | SQL xuyên module/chu trình contract | Trung bình / cao | Modulith/ArchUnit/review thất bại | Review quyền sở hữu, giảm shared model | Người triển khai / P1 |
| R04 Bảo mật | Thu hồi replay bị rollback | Trung bình / nghiêm trọng | Family còn hoạt động sau replay 401 | Kết quả có kiểu/test giao dịch | Người triển khai / P2 |
| R05 Tranh chấp | Khóa user nghẽn tài khoản nóng | Trung bình / trung bình | p95 chờ khóa >100 ms trong test user nóng | Đo, so khóa lifecycle/family chia sẻ cùng regression | Người triển khai / P10 |
| R06 Hiệu năng | Search không gian vùng dày quét quá nhiều | Cao / cao | p95 hoặc tỷ lệ từ chối do ngưỡng >5% query đại diện | Profile chỉ mục/query; yêu cầu thu hẹp; xấp xỉ chỉ khi có ADR mới/recall | Chủ dự án / P4/P10 |
| R07 Gợi ý | Điểm quy tắc ưu tiên sai hoặc dữ kiện thiếu | Cao / cao | Tập giữ lại suy giảm/lý do sai | Nhãn/ablation độc lập, baseline đơn giản hơn | Chủ dự án / P5/công khai |
| R08 Redis | Reset/eviction vượt giới hạn billing | Trung bình / nghiêm trọng | Mất trạng thái limiter khi có cuộc gọi | Bộ đếm DB bền vững; fail closed; test reset | Người triển khai / P6 |
| R09 Redis | Cache tăng trễ hoặc lộ nguồn đã rút quyền | Trung bình / cao | Không giảm tải DB hoặc rò nguồn | Metadata+key phiên bản; tắt cache nếu vô ích | Người triển khai / P6/P10 |
| R10 Async | Worker cũ công bố snapshot cũ | Trung bình / nghiêm trọng | Lease hết hạn/crash và worker đồng thời | Fencing/kiểm tra base version/giao dịch chunk | Người triển khai / P3 |
| R11 Async | Queue chiếm tài nguyên DB của API | Trung bình / cao | Tuổi queue/thời gian chờ pool tăng | Worker/pool có ngưỡng, tạm ngừng admission, process worker tùy chọn | Chủ dự án / P8/P10 |
| R12 Bảo mật | Import độc hại/quá lớn | Trung bình / nghiêm trọng | Hash sai/đi xuyên thư mục/archive | NDJSON bất biến đã staging, giới hạn, không URL mạng | Người triển khai / P3 |
| R13 Provider | Giá/chính sách thay đổi | Trung bình / cao | SKU/điều khoản đổi hoặc cap đạt 80% | Review profile/cap, kill switch, không dùng cache lách luật | Chủ dự án / live/công khai |
| R14 Hạ tầng | Mất host/DB duy nhất | Trung bình / nghiêm trọng | Lỗi đĩa/node | Backup mã hóa/restore; không nhận HA; dùng managed recovery nếu cần | Chủ dự án / Cấp 3 |
| R15 Riêng tư | Restore hồi sinh dữ liệu đã xóa | Trung bình / nghiêm trọng | Thiếu receipt mới sau khi mất dữ liệu | Restore cô lập; KHÔNG mở lại khi chưa đối chiếu xóa | Chủ dự án / Cấp 3/công khai |
| R16 Toolchain | Phiên bản ứng viên không tương thích/hết hỗ trợ | Trung bình / cao | Bước kiểm tra dependency/biên dịch/container thất bại | Pin/review ở P0; cặp Boot/Modulith được hỗ trợ; không tag trôi | Người triển khai / P0 |
| R17 Lịch trình | Học tập/thi cử vượt công suất | Cao / cao | Thực tế >1,5 lần ước tính, lỡ tuần | Ước tính lại theo luồng chạy, dùng dự phòng, dời ngày chứ không bỏ test | Chủ dự án / hằng tuần |
| R18 Bằng chứng | Test giả lập/đầu ra AI bị nhận là triển khai | Cao / cao | Tuyên bố thiếu commit/lệnh/báo cáo runtime | Tách static/runtime, sổ bằng chứng, thang đánh giá | Chủ dự án / mỗi milestone |
| R19 Quan sát | Cardinality/PII/log tràn | Trung bình / cao | Nhãn bị cấm hoặc đĩa/cardinality tăng mạnh | Allowlist, exporter có ngưỡng, test che dữ liệu | Người triển khai / P1/P9 |
| R20 Vận hành | Rollback migration làm hỏng dữ liệu | Trung bình / nghiêm trọng | Schema không tương thích/chỉ mục dở | Một runner, expand/contract, diễn tập restore, không sửa mò | Chủ dự án / P11 |

Rà soát sau từng milestone và mỗi cập nhật chính thức của provider/công nghệ. Chỉ ghi sự cố đã xảy ra/cách khắc phục thực tế khi có; sổ này không phải lịch sử sự cố. Quyết định chủ dự án còn mở: ADR-010..015, dataset thật/quyền/OSM, công suất/chi phí/khu vực triển khai, thời hạn lưu, prior/trọng số đặc trưng và phạm vi công khai. Chúng không chặn thiết kế/test synthetic, nhưng hành động live/công khai phụ thuộc vẫn chờ cổng.
