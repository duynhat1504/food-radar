# Lộ trình triển khai FoodRadar

Trạng thái: **Đã chấp thuận** ngày 04-12-2026; bản đề xuất lập ngày 2026-12-01 (Asia/Saigon). Thay thế giả định kế hoạch 220 giờ/31-12-2026. Chưa tác vụ triển khai nào dưới đây được coi là hoàn thành chỉ vì kế hoạch đã được chấp thuận. Nguồn lực là một sinh viên phát triển cùng coding agent, không phải hai kỹ sư; không tùy tiện giảm ước lượng nhờ AI.

## Kịch bản công sức và năng lực thực hiện

Toàn bộ phạm vi dưới đây gồm 720 giờ công việc dự kiến + 120 giờ dự phòng = **840 giờ trong kịch bản khả dĩ**. Trong đó có giai đoạn vận hành/cloud 40 giờ cộng 10 giờ dự phòng; có thể đạt Level 2 mà không cần giai đoạn đó với khoảng **790 giờ**, nếu có bằng chứng nhiều instance/khôi phục cục bộ sạch. Cloud bị chậm không cản trở portfolio Level 2 được mô tả trung thực. Giai đoạn 0 vẫn gồm rà soát của chủ dự án và các spike cần làm sau lần sửa tài liệu này; chưa được tính là đã hoàn thành.

| Nhóm công sức | Lạc quan | Khả dĩ | Bi quan |
|---|---:|---:|---:|
| Triển khai | 200 | 260 | 310 |
| Học công nghệ | 70 | 90 | 130 |
| Rà soát mã | 60 | 70 | 90 |
| Kiểm thử | 90 | 110 | 150 |
| Gỡ lỗi | 45 | 70 | 100 |
| Tài liệu | 40 | 50 | 65 |
| Benchmark | 30 | 45 | 65 |
| Triển khai/khôi phục | 20 | 25 | 35 |
| Dự phòng | 95 | 120 | 155 |
| **Tổng giờ** | **650** | **840** | **1100** |

Các nhóm công việc này không chồng lặp, không cộng thêm vào giờ của từng giai đoạn. Tám giờ mỗi tác vụ đã gồm phần viết mã, học, rà soát, kiểm thử và tài liệu tương ứng. Kịch bản lạc quan giả định công cụ hoạt động và ít lỗi tích hợp; kịch bản bi quan tính thêm công học, xử lý môi trường, tranh chấp đồng thời và làm lại benchmark. Rà soát và gỡ lỗi là công việc thật của chủ dự án: đầu ra của agent không phải bằng chứng rà soát độc lập hay hiểu biết.

Giả định bắt đầu ngày 2026-12-01; năng lực là số giờ tập trung bền vững mỗi tuần, chưa tính nghỉ lễ/thi/vắng mặt. Ngày kết thúc = ngày bắt đầu + số tuần nguyên làm tròn lên của (tổng giờ/năng lực), theo UTC+7; chủ dự án phải cộng các tuần không thể làm việc. Chấp thuận giấy phép/cloud từ bên ngoài có thể kéo dài lịch trình không giới hạn và không được tính là giờ kỹ thuật.

| Năng lực | Lạc quan: giờ/tuần/ngày | Khả dĩ: giờ/tuần/ngày | Bi quan: giờ/tuần/ngày |
|---|---|---|---|
| 15h/week | 650h / 44wk / 2027-10-05 | 840h / 56wk / 2027-12-28 | 1100h / 74wk / 2028-05-02 |
| 25h/week | 650h / 26wk / 2027-06-01 | 840h / 34wk / 2027-07-27 | 1100h / 44wk / 2027-10-05 |
| 40h/week | 650h / 17wk / 2027-03-30 | 840h / 21wk / 2027-04-27 | 1100h / 28wk / 2027-06-15 |


## Quan hệ phụ thuộc, cột mốc và quy tắc hoàn thành

P0->P1->P2->P3->P4->P5; P6 cần P2/P3/P4 và hoàn tất trước khi làm việc với nhà cung cấp có phí/công khai; P7->P8->P9->P10->P12. P11 là phần mở rộng Level 3 tùy chọn sau P10. Số liệu cơ bản, bảo mật, kiểm thử tự động, chặn tốc độ và độ tin cậy bắt đầu từ P1/P2 rồi được cải tiến dần; P9 hoàn thiện dashboard, không phải lần đầu thêm quan sát hệ thống. Hàng đợi bền vững được xây ở P3, không đẩy sang P8. P8 chỉ gia cố luồng đã bền vững.

Cột mốc M1 (P1, 96 giờ cơ bản): luồng tìm kiếm không gian dùng dữ liệu tổng hợp chạy được, ghi rõ là thử nghiệm. M2 Level 1 (P0–P4, 336 giờ cơ bản + khoảng 60 giờ dự phòng): backend có bảo mật, nhập/tìm kiếm/yêu thích, CI và demo cục bộ tái lập được; có thể bắt đầu ứng tuyển với mô tả đúng phạm vi. M3 Level 2 (mọi giai đoạn trừ P11, 680 + 110 giờ dự phòng): Redis, xếp hạng, xử lý bền vững, bằng chứng đo tối ưu/lỗi/quan sát. M4 Level 3 bổ sung P11 và dữ liệu riêng tư thật có quyền sử dụng cùng bằng chứng vận hành. Sản phẩm công khai Level 4 có cổng pháp lý/người dùng/phản hồi riêng, không hứa ngày cố định.

P0 là việc thiết yếu cho tính đúng/bảo mật/cột mốc; P1 bổ sung chiều sâu quan trọng; P2 là mở rộng có điều kiện; P3 là cải tiến tương lai. Mức ưu tiên khác với mức nghiêm trọng: vi phạm về bảo mật/hỏng dữ liệu/giấy phép/giao dịch/hợp đồng luôn chặn bản phát hành bị ảnh hưởng. Phê duyệt tài liệu không đồng nghĩa tác vụ hoặc bản phát hành đã hoàn thành.

Mỗi tác vụ là một phần việc 8 giờ được rà soát, có artifact triển khai/cấu hình/schema, test định danh, bằng chứng lệnh + commit và lời giải thích ngắn mà chủ dự án có thể bảo vệ. Nếu sau khảo sát dự kiến vượt 8 giờ, chia nhỏ trước khi viết mã; không bỏ bước rà soát để ép ước lượng. Các tác vụ trong mỗi giai đoạn mặc định tuần tự; tác vụ đầu phụ thuộc các cổng của giai đoạn trước. Các ca kiểm thử cụ thể nằm ở LLD-11 và ma trận truy vết. Chỉ GO khi mọi đầu ra/test đã liệt kê đều đạt; NO-GO chặn giai đoạn phụ thuộc tiếp theo, còn tài liệu và rà soát nguồn độc lập có thể tiếp tục. Không tác vụ nào được điền sẵn trạng thái Done.

## Giai đoạn 0 — Rà soát kiến trúc

Mục tiêu/phạm vi/đầu ra: Thiết kế v1 và các quyết định tương thích đã được rà soát. Điều kiện/quan hệ phụ thuộc: đã khảo sát repo và chủ dự án rà soát các quyết định đề xuất. Ước lượng: **40h**; rủi ro **CAO**. Kiểm thử bắt buộc: T-API-01,T-ARCH-01,T-DATA-01.

| Tác vụ | Ưu tiên | Công việc có thể đánh giá độc lập | Phụ thuộc | Nghiệm thu / bằng chứng | Giờ |
|---|---|---|---|---|---:|
| P0.01 | P0 | Rà soát phạm vi SRS/ADR và khác biệt hợp đồng so với bản thiết kế v1 ban đầu | chủ dự án rà soát phạm vi | Artifact + các assertion/báo cáo liên quan đến T-API-01; chủ dự án giải thích được diff | 8 |
| P0.02 | P0 | Kiểm tra giấy phép bộ dữ liệu và đặc tả bộ sinh dữ liệu tổng hợp | P0.01 | Artifact + các assertion/báo cáo liên quan đến T-API-01; chủ dự án giải thích được diff | 8 |
| P0.03 | P0 | Chốt BOM/image dự kiến và chạy spike tương thích tối thiểu | P0.02 | Artifact + các assertion/báo cáo liên quan đến T-API-01; chủ dự án giải thích được diff | 8 |
| P0.04 | P0 | Xác minh OpenAPI/ví dụ/schema và ranh giới mô hình đe dọa | P0.03 | Artifact + các assertion/báo cáo liên quan đến T-API-01; chủ dự án giải thích được diff | 8 |
| P0.05 | P0 | Ước lượng backlog, duyệt các cổng và ghi giả định chưa giải quyết | P0.04 | Artifact + các assertion/báo cáo liên quan đến T-API-01; chủ dự án giải thích được diff | 8 |

Điều kiện hoàn tất / GO: Thiết kế v1 và các quyết định tương thích đã được rà soát; T-API-01,T-ARCH-01,T-DATA-01 có bằng chứng gắn với commit/môi trường, đã rà soát hợp đồng và quyền sở hữu nguồn, không còn trở ngại phát hành áp dụng. NO-GO: thiếu bằng chứng runtime, bất biến không đạt hoặc chưa có phê duyệt bắt buộc. Bằng chứng portfolio: một luồng chạy được hoặc báo cáo tái lập được cho giai đoạn này; chỉ có tài liệu không chứng minh đã thực thi.

## Giai đoạn 1 — Nền tảng và luồng tìm kiếm xuyên suốt

Mục tiêu/phạm vi/đầu ra: Một luồng tìm kiếm HTTP PostGIS bằng dữ liệu tổng hợp, có CI và số liệu. Điều kiện/quan hệ phụ thuộc: P0 đạt GO. Ước lượng: **56h**; rủi ro **TRUNG BÌNH**. Kiểm thử bắt buộc: T-DB-01,T-GEO-01,T-ARCH-01.

| Tác vụ | Ưu tiên | Công việc có thể đánh giá độc lập | Phụ thuộc | Nghiệm thu / bằng chứng | Giờ |
|---|---|---|---|---|---:|
| P1.01 | P0 | Khởi tạo Java/Maven/MVC và hợp đồng các module | P0 | Artifact + các assertion/báo cáo liên quan đến T-DB-01; chủ dự án giải thích được diff | 8 |
| P1.02 | P0 | Dựng Compose PostGIS/Redis cục bộ và xác minh cấu hình | P1.01 | Artifact + các assertion/báo cáo liên quan đến T-DB-01; chủ dự án giải thích được diff | 8 |
| P1.03 | P0 | Thêm schema Flyway ban đầu cho catalog/identity và test migration | P1.02 | Artifact + các assertion/báo cáo liên quan đến T-DB-01; chủ dự án giải thích được diff | 8 |
| P1.04 | P0 | Sinh 1.000 địa điểm tổng hợp độc lập cùng seed/nguồn gốc | P1.03 | Artifact + các assertion/báo cáo liên quan đến T-DB-01; chủ dự án giải thích được diff | 8 |
| P1.05 | P0 | Triển khai projection tìm kiếm theo bán kính với nguồn chỉ định rõ | P1.04 | Artifact + các assertion/báo cáo liên quan đến T-DB-01; chủ dự án giải thích được diff | 8 |
| P1.06 | P0 | Nối xác thực HTTP, xử lý lỗi và luồng chạy xuyên suốt | P1.05 | Artifact + các assertion/báo cáo liên quan đến T-DB-01; chủ dự án giải thích được diff | 8 |
| P1.07 | P0 | Thêm kiểm tra kiến trúc trong CI, số liệu request và che thông tin nhạy cảm | P1.06 | Artifact + các assertion/báo cáo liên quan đến T-DB-01; chủ dự án giải thích được diff | 8 |

Điều kiện hoàn tất / GO: Một luồng tìm kiếm HTTP PostGIS bằng dữ liệu tổng hợp, có CI và số liệu; T-DB-01,T-GEO-01,T-ARCH-01 có bằng chứng gắn với commit/môi trường, đã rà soát hợp đồng và quyền sở hữu nguồn, không còn trở ngại phát hành áp dụng. NO-GO: thiếu bằng chứng runtime, bất biến không đạt hoặc chưa có phê duyệt bắt buộc. Bằng chứng portfolio: một luồng chạy được hoặc báo cáo tái lập được cho giai đoạn này; chỉ có tài liệu không chứng minh đã thực thi.

## Giai đoạn 2 — Định danh và miền người dùng

Mục tiêu/phạm vi/đầu ra: Xác thực/tùy chọn/yêu thích/xóa tài khoản với bằng chứng tranh chấp đồng thời thực tế. Điều kiện/quan hệ phụ thuộc: P1 đạt GO. Ước lượng: **96h**; rủi ro **CAO**. Kiểm thử bắt buộc: T-AUTH-01,T-AUTH-02,T-PREF-01,T-FAV-01,T-DELETE-01.

| Tác vụ | Ưu tiên | Công việc có thể đánh giá độc lập | Phụ thuộc | Nghiệm thu / bằng chứng | Giờ |
|---|---|---|---|---|---:|
| P2.01 | P0 | Triển khai chuẩn hóa email/mật khẩu và Argon2id/danh sách cấm | P1 | Artifact + các assertion/báo cáo liên quan đến T-AUTH-01; chủ dự án giải thích được diff | 8 |
| P2.02 | P0 | Triển khai test HTTP cho tranh chấp ràng buộc duy nhất khi đăng ký | P2.01 | Artifact + các assertion/báo cáo liên quan đến T-AUTH-01; chủ dự án giải thích được diff | 8 |
| P2.03 | P0 | Triển khai đăng nhập/lưu token family và cấp cookie sau commit an toàn | P2.02 | Artifact + các assertion/báo cáo liên quan đến T-AUTH-01; chủ dự án giải thích được diff | 8 |
| P2.04 | P0 | Triển khai xác minh chữ ký/claim JWT và phiên trong DB | P2.03 | Artifact + các assertion/báo cáo liên quan đến T-AUTH-01; chủ dự án giải thích được diff | 8 |
| P2.05 | P0 | Triển khai giao dịch tiêu thụ/luân chuyển refresh token | P2.04 | Artifact + các assertion/báo cáo liên quan đến T-AUTH-01; chủ dự án giải thích được diff | 8 |
| P2.06 | P0 | Triển khai commit kết quả replay và test refresh đồng thời | P2.05 | Artifact + các assertion/báo cáo liên quan đến T-AUTH-01; chủ dự án giải thích được diff | 8 |
| P2.07 | P0 | Triển khai logout và kiểm tra Origin/CSRF/cookie | P2.06 | Artifact + các assertion/báo cáo liên quan đến T-AUTH-01; chủ dự án giải thích được diff | 8 |
| P2.08 | P0 | Triển khai GET/ETag tùy chọn và PUT thay thế có so khớp phiên bản | P2.07 | Artifact + các assertion/báo cáo liên quan đến T-AUTH-01; chủ dự án giải thích được diff | 8 |
| P2.09 | P0 | Triển khai thêm/xóa tham chiếu yêu thích và test quyền sở hữu/duy nhất | P2.08 | Artifact + các assertion/báo cáo liên quan đến T-AUTH-01; chủ dự án giải thích được diff | 8 |
| P2.10 | P0 | Triển khai phân trang keyset có chữ ký và giới hạn danh sách yêu thích | P2.09 | Artifact + các assertion/báo cáo liên quan đến T-AUTH-01; chủ dự án giải thích được diff | 8 |
| P2.11 | P0 | Triển khai xóa tài khoản phối hợp và test rollback khi có lỗi | P2.10 | Artifact + các assertion/báo cáo liên quan đến T-AUTH-01; chủ dự án giải thích được diff | 8 |
| P2.12 | P0 | Thêm giới hạn chống lạm dụng cơ bản và rà soát đe dọa/hồi quy xác thực | P2.11 | Artifact + các assertion/báo cáo liên quan đến T-AUTH-01; chủ dự án giải thích được diff | 8 |

Điều kiện hoàn tất / GO: Xác thực/tùy chọn/yêu thích/xóa tài khoản với bằng chứng tranh chấp đồng thời thực tế; T-AUTH-01,T-AUTH-02,T-PREF-01,T-FAV-01,T-DELETE-01 có bằng chứng gắn với commit/môi trường, đã rà soát hợp đồng và quyền sở hữu nguồn, không còn trở ngại phát hành áp dụng. NO-GO: thiếu bằng chứng runtime, bất biến không đạt hoặc chưa có phê duyệt bắt buộc. Bằng chứng portfolio: một luồng chạy được hoặc báo cáo tái lập được cho giai đoạn này; chỉ có tài liệu không chứng minh đã thực thi.

## Giai đoạn 3 — Nền tảng dữ liệu và nhập liệu bền vững

Mục tiêu/phạm vi/đầu ra: Operator gửi snapshot; worker tiếp tục được và công bố nguyên tử. Điều kiện/quan hệ phụ thuộc: P2 đạt GO. Ước lượng: **80h**; rủi ro **CAO**. Kiểm thử bắt buộc: T-DATA-01,T-DATA-02,T-JOB-01,T-JOB-02,T-JOB-03.

| Tác vụ | Ưu tiên | Công việc có thể đánh giá độc lập | Phụ thuộc | Nghiệm thu / bằng chứng | Giờ |
|---|---|---|---|---|---:|
| P3.01 | P0 | Triển khai vùng đệm/kho đăng ký artifact kiểm soát kèm kiểm tra hash/kích thước | P2 | Artifact + các assertion/báo cáo liên quan đến T-DATA-01; chủ dự án giải thích được diff | 8 |
| P3.02 | P0 | Triển khai sổ cấp phép nguồn/bộ dữ liệu và cổng môi trường riêng tư | P3.01 | Artifact + các assertion/báo cáo liên quan đến T-DATA-01; chủ dự án giải thích được diff | 8 |
| P3.03 | P0 | Triển khai POST nhập dữ liệu của operator với idempotency bền vững | P3.02 | Artifact + các assertion/báo cáo liên quan đến T-DATA-01; chủ dự án giải thích được diff | 8 |
| P3.04 | P0 | Triển khai GET job riêng tư với schema tiến độ an toàn | P3.03 | Artifact + các assertion/báo cáo liên quan đến T-DATA-01; chủ dự án giải thích được diff | 8 |
| P3.05 | P0 | Triển khai nhận lease bằng SKIP LOCKED và executor worker có giới hạn | P3.04 | Artifact + các assertion/báo cáo liên quan đến T-DATA-01; chủ dự án giải thích được diff | 8 |
| P3.06 | P0 | Triển khai xác minh/chuẩn hóa NDJSON theo luồng | P3.05 | Artifact + các assertion/báo cáo liên quan đến T-DATA-01; chủ dự án giải thích được diff | 8 |
| P3.07 | P0 | Triển khai ID ổn định/xử lý trùng và giao dịch checkpoint theo lô | P3.06 | Artifact + các assertion/báo cáo liên quan đến T-DATA-01; chủ dự án giải thích được diff | 8 |
| P3.08 | P0 | Triển khai heartbeat/reaper/fencing với test hai worker | P3.07 | Artifact + các assertion/báo cáo liên quan đến T-DATA-01; chủ dự án giải thích được diff | 8 |
| P3.09 | P0 | Triển khai công bố snapshot hoàn chỉnh và rào phiên bản nền | P3.08 | Artifact + các assertion/báo cáo liên quan đến T-DATA-01; chủ dự án giải thích được diff | 8 |
| P3.10 | P0 | Gây lỗi worker/mất DB và xác minh dữ liệu dở dang không hiển thị | P3.09 | Artifact + các assertion/báo cáo liên quan đến T-DATA-01; chủ dự án giải thích được diff | 8 |

Điều kiện hoàn tất / GO: Operator gửi snapshot; worker tiếp tục được và công bố nguyên tử; T-DATA-01,T-DATA-02,T-JOB-01,T-JOB-02,T-JOB-03 có bằng chứng gắn với commit/môi trường, đã rà soát hợp đồng và quyền sở hữu nguồn, không còn trở ngại phát hành áp dụng. NO-GO: thiếu bằng chứng runtime, bất biến không đạt hoặc chưa có phê duyệt bắt buộc. Bằng chứng portfolio: một luồng chạy được hoặc báo cáo tái lập được cho giai đoạn này; chỉ có tài liệu không chứng minh đã thực thi.

## Giai đoạn 4 — Tìm kiếm không gian và tiếng Việt

Mục tiêu/phạm vi/đầu ra: Snapshot tìm kiếm nghiêm ngặt và bằng chứng đánh đổi giữa tìm văn bản/ứng viên. Điều kiện/quan hệ phụ thuộc: P3 đạt GO. Ước lượng: **64h**; rủi ro **CAO**. Kiểm thử bắt buộc: T-GEO-01,T-GEO-02,T-GEO-03.

| Tác vụ | Ưu tiên | Công việc có thể đánh giá độc lập | Phụ thuộc | Nghiệm thu / bằng chứng | Giờ |
|---|---|---|---|---|---:|
| P4.01 | P0 | Triển khai geography/projection bán kính và test oracle tại ranh giới | P3 | Artifact + các assertion/báo cáo liên quan đến T-GEO-01; chủ dự án giải thích được diff | 8 |
| P4.02 | P0 | Thêm chỉ mục GiST, phiên bản/loại/danh mục và lưu kế hoạch truy vấn | P4.01 | Artifact + các assertion/báo cáo liên quan đến T-GEO-01; chủ dự án giải thích được diff | 8 |
| P4.03 | P0 | Triển khai tìm theo tên/bí danh tiếng Việt đã chuẩn hóa | P4.02 | Artifact + các assertion/báo cáo liên quan đến T-GEO-01; chủ dự án giải thích được diff | 8 |
| P4.04 | P0 | Triển khai cờ thử nghiệm pg_trgm và test tập lỗi gõ | P4.03 | Artifact + các assertion/báo cáo liên quan đến T-GEO-01; chủ dự án giải thích được diff | 8 |
| P4.05 | P0 | Triển khai điều kiện cứng cho danh mục/điểm/số đánh giá trước giới hạn | P4.04 | Artifact + các assertion/báo cáo liên quan đến T-GEO-01; chủ dự án giải thích được diff | 8 |
| P4.06 | P0 | Triển khai điều kiện cứng cho tính hợp lệ của giá/ngân sách | P4.05 | Artifact + các assertion/báo cáo liên quan đến T-GEO-01; chủ dự án giải thích được diff | 8 |
| P4.07 | P0 | Triển khai điều kiện giờ mở cửa/lịch ngoại lệ/múi giờ trước giới hạn | P4.06 | Artifact + các assertion/báo cáo liên quan đến T-GEO-01; chủ dự án giải thích được diff | 8 |
| P4.08 | P0 | Triển khai quy tắc tràn cap 5001 và oracle ứng viên top-K chính xác | P4.07 | Artifact + các assertion/báo cáo liên quan đến T-GEO-01; chủ dự án giải thích được diff | 8 |

Điều kiện hoàn tất / GO: Snapshot tìm kiếm nghiêm ngặt và bằng chứng đánh đổi giữa tìm văn bản/ứng viên; T-GEO-01,T-GEO-02,T-GEO-03 có bằng chứng gắn với commit/môi trường, đã rà soát hợp đồng và quyền sở hữu nguồn, không còn trở ngại phát hành áp dụng. NO-GO: thiếu bằng chứng runtime, bất biến không đạt hoặc chưa có phê duyệt bắt buộc. Bằng chứng portfolio: một luồng chạy được hoặc báo cáo tái lập được cho giai đoạn này; chỉ có tài liệu không chứng minh đã thực thi.

## Giai đoạn 5 — Gợi ý có thể giải thích

Mục tiêu/phạm vi/đầu ra: Ba chế độ tất định, cá nhân hóa tường minh và quy trình đánh giá. Điều kiện/quan hệ phụ thuộc: P4 đạt GO. Ước lượng: **64h**; rủi ro **CAO**. Kiểm thử bắt buộc: T-RANK-01,T-RANK-02,T-RANK-03,T-EVAL-01.

| Tác vụ | Ưu tiên | Công việc có thể đánh giá độc lập | Phụ thuộc | Nghiệm thu / bằng chứng | Giờ |
|---|---|---|---|---|---:|
| P5.01 | P1 | Triển khai hợp đồng đủ điều kiện của ứng viên/ngữ cảnh/đặc trưng | P4 | Artifact + các assertion/báo cáo liên quan đến T-RANK-01; chủ dự án giải thích được diff | 8 |
| P5.02 | P1 | Triển khai chiến lược khoảng cách và điểm đánh giá Bayesian | P5.01 | Artifact + các assertion/báo cáo liên quan đến T-RANK-01; chủ dự án giải thích được diff | 8 |
| P5.03 | P1 | Triển khai chuẩn hóa độ liên quan, xác minh cấu hình và quản lý phiên bản | P5.02 | Artifact + các assertion/báo cáo liên quan đến T-RANK-01; chủ dự án giải thích được diff | 8 |
| P5.04 | P1 | Đọc tùy chọn tường minh qua hợp đồng module và xử lý cold start | P5.03 | Artifact + các assertion/báo cáo liên quan đến T-RANK-01; chủ dự án giải thích được diff | 8 |
| P5.05 | P1 | Triển khai bộ so sánh top-K ổn định và lý do dựa trên dữ kiện | P5.04 | Artifact + các assertion/báo cáo liên quan đến T-RANK-01; chủ dự án giải thích được diff | 8 |
| P5.06 | P1 | Thêm golden test cho giới hạn, tính đơn điệu, dữ liệu thiếu, phiên bản | P5.05 | Artifact + các assertion/báo cáo liên quan đến T-RANK-01; chủ dự án giải thích được diff | 8 |
| P5.07 | P1 | Tạo biểu mẫu/tập đánh giá độc lập và bộ đánh giá baseline | P5.06 | Artifact + các assertion/báo cáo liên quan đến T-RANK-01; chủ dự án giải thích được diff | 8 |
| P5.08 | P1 | Chạy ablation/độ nhạy trên dữ liệu tổng hợp hiện có; báo cáo thiếu hụt chất lượng thực | P5.07 | Artifact + các assertion/báo cáo liên quan đến T-RANK-01; chủ dự án giải thích được diff | 8 |

Điều kiện hoàn tất / GO: Ba chế độ tất định, cá nhân hóa tường minh và quy trình đánh giá; T-RANK-01,T-RANK-02,T-RANK-03,T-EVAL-01 có bằng chứng gắn với commit/môi trường, đã rà soát hợp đồng và quyền sở hữu nguồn, không còn trở ngại phát hành áp dụng. NO-GO: thiếu bằng chứng runtime, bất biến không đạt hoặc chưa có phê duyệt bắt buộc. Bằng chứng portfolio: một luồng chạy được hoặc báo cáo tái lập được cho giai đoạn này; chỉ có tài liệu không chứng minh đã thực thi.

## Giai đoạn 6 — Tính nhất quán Redis và xét duyệt yêu cầu dùng chung

Mục tiêu/phạm vi/đầu ra: Giới hạn trên hai instance và cache chi tiết theo phiên bản đã đo. Điều kiện/quan hệ phụ thuộc: P2 đạt GO, P3 đạt GO, P4 đạt GO. Ước lượng: **56h**; rủi ro **CAO**. Kiểm thử bắt buộc: T-REDIS-01,T-REDIS-02,T-REDIS-03,T-REDIS-04,T-COST-01.

| Tác vụ | Ưu tiên | Công việc có thể đánh giá độc lập | Phụ thuộc | Nghiệm thu / bằng chứng | Giờ |
|---|---|---|---|---|---:|
| P6.01 | P0 | Triển khai token bucket nguyên tử và test đồng hồ kiểm soát | P2,P3,P4 | Artifact + các assertion/báo cáo liên quan đến T-REDIS-01; chủ dự án giải thích được diff | 8 |
| P6.02 | P0 | Triển khai định danh trusted proxy/HMAC và phạm vi auth/search/import | P6.01 | Artifact + các assertion/báo cáo liên quan đến T-REDIS-01; chủ dự án giải thích được diff | 8 |
| P6.03 | P0 | Triển khai đặt chỗ ngân sách nhà cung cấp ngày/tháng bền vững | P6.02 | Artifact + các assertion/báo cáo liên quan đến T-REDIS-01; chủ dự án giải thích được diff | 8 |
| P6.04 | P0 | Triển khai cache chi tiết bất biến và kiểm tra metadata có thẩm quyền | P6.03 | Artifact + các assertion/báo cáo liên quan đến T-REDIS-01; chủ dự án giải thích được diff | 8 |
| P6.05 | P0 | Triển khai single-flight/TTL âm/jitter và fallback có giới hạn | P6.04 | Artifact + các assertion/báo cáo liên quan đến T-REDIS-01; chủ dự án giải thích được diff | 8 |
| P6.06 | P0 | Chạy test tranh chấp hai instance/reset/eviction/rút nguồn | P6.05 | Artifact + các assertion/báo cáo liên quan đến T-REDIS-01; chủ dự án giải thích được diff | 8 |
| P6.07 | P0 | So sánh cache TẮT/BẬT về hydration DB và độ trễ API | P6.06 | Artifact + các assertion/báo cáo liên quan đến T-REDIS-01; chủ dự án giải thích được diff | 8 |

Điều kiện hoàn tất / GO: Giới hạn trên hai instance và cache chi tiết theo phiên bản đã đo; T-REDIS-01,T-REDIS-02,T-REDIS-03,T-REDIS-04,T-COST-01 có bằng chứng gắn với commit/môi trường, đã rà soát hợp đồng và quyền sở hữu nguồn, không còn trở ngại phát hành áp dụng. NO-GO: thiếu bằng chứng runtime, bất biến không đạt hoặc chưa có phê duyệt bắt buộc. Bằng chứng portfolio: một luồng chạy được hoặc báo cáo tái lập được cho giai đoạn này; chỉ có tài liệu không chứng minh đã thực thi.

## Giai đoạn 7 — Nhà cung cấp bên ngoài và độ tin cậy

Mục tiêu/phạm vi/đầu ra: Adapter Google có cổng kiểm soát và cô lập lỗi tài nguyên. Điều kiện/quan hệ phụ thuộc: P5 đạt GO, P6 đạt GO. Ước lượng: **48h**; rủi ro **CAO**. Kiểm thử bắt buộc: T-GOOGLE-01,T-RELIABLE-01,T-COST-01.

| Tác vụ | Ưu tiên | Công việc có thể đánh giá độc lập | Phụ thuộc | Nghiệm thu / bằng chứng | Giờ |
|---|---|---|---|---|---:|
| P7.01 | P0 | Triển khai ánh xạ request Google Nearby/Text với tập trường cố định | P5,P6 | Artifact + các assertion/báo cáo liên quan đến T-GOOGLE-01; chủ dự án giải thích được diff | 8 |
| P7.02 | P0 | Triển khai Details và response ghi nguồn theo nguồn dữ liệu | P7.01 | Artifact + các assertion/báo cáo liên quan đến T-GOOGLE-01; chủ dự án giải thích được diff | 8 |
| P7.03 | P0 | Triển khai ánh xạ timeout/lỗi HTTP cùng assertion chỉ gọi một lần | P7.02 | Artifact + các assertion/báo cáo liên quan đến T-GOOGLE-01; chủ dự án giải thích được diff | 8 |
| P7.04 | P0 | Triển khai semaphore/pool/circuit và hủy khi quá deadline | P7.03 | Artifact + các assertion/báo cáo liên quan đến T-GOOGLE-01; chủ dự án giải thích được diff | 8 |
| P7.05 | P0 | Chạy bão lỗi nhà cung cấp đồng thời với luồng nguồn sở hữu/xác thực | P7.04 | Artifact + các assertion/báo cáo liên quan đến T-GOOGLE-01; chủ dự án giải thích được diff | 8 |
| P7.06 | P0 | Rà soát bảng chi phí/công tắc ngắt và quy trình smoke test thật có điều kiện | P7.05 | Artifact + các assertion/báo cáo liên quan đến T-GOOGLE-01; chủ dự án giải thích được diff | 8 |

Điều kiện hoàn tất / GO: Adapter Google có cổng kiểm soát và cô lập lỗi tài nguyên; T-GOOGLE-01,T-RELIABLE-01,T-COST-01 có bằng chứng gắn với commit/môi trường, đã rà soát hợp đồng và quyền sở hữu nguồn, không còn trở ngại phát hành áp dụng. NO-GO: thiếu bằng chứng runtime, bất biến không đạt hoặc chưa có phê duyệt bắt buộc. Bằng chứng portfolio: một luồng chạy được hoặc báo cáo tái lập được cho giai đoạn này; chỉ có tài liệu không chứng minh đã thực thi.

## Giai đoạn 8 — Gia cố luồng xử lý bền vững

Mục tiêu/phạm vi/đầu ra: Hoàn thiện retry/khôi phục/lưu giữ có giới hạn; không thêm broker khi chưa cần. Điều kiện/quan hệ phụ thuộc: P3 đạt GO, P6 đạt GO, P7 đạt GO. Ước lượng: **32h**; rủi ro **CAO**. Kiểm thử bắt buộc: T-JOB-02,T-JOB-03,T-JOB-04.

| Tác vụ | Ưu tiên | Công việc có thể đánh giá độc lập | Phụ thuộc | Nghiệm thu / bằng chứng | Giờ |
|---|---|---|---|---|---:|
| P8.01 | P0 | Triển khai chuyển trạng thái retry job lỗi có giới hạn và đúng quyền | P3,P6,P7 | Artifact + các assertion/báo cáo liên quan đến T-JOB-02; chủ dự án giải thích được diff | 8 |
| P8.02 | P0 | Test bản ghi độc/hash sai/quyền hết hạn và phiên bản nền cũ | P8.01 | Artifact + các assertion/báo cáo liên quan đến T-JOB-02; chủ dự án giải thích được diff | 8 |
| P8.03 | P0 | Triển khai dọn dữ liệu theo thời hạn và tắt worker an toàn | P8.02 | Artifact + các assertion/báo cáo liên quan đến T-JOB-02; chủ dự án giải thích được diff | 8 |
| P8.04 | P0 | Rà soát consumer sự kiện và ghi quyết định không dùng outbox hoặc ADR mới khi cần | P8.03 | Artifact + các assertion/báo cáo liên quan đến T-JOB-02; chủ dự án giải thích được diff | 8 |

Điều kiện hoàn tất / GO: Hoàn thiện retry/khôi phục/lưu giữ có giới hạn; không thêm broker khi chưa cần; T-JOB-02,T-JOB-03,T-JOB-04 có bằng chứng gắn với commit/môi trường, đã rà soát hợp đồng và quyền sở hữu nguồn, không còn trở ngại phát hành áp dụng. NO-GO: thiếu bằng chứng runtime, bất biến không đạt hoặc chưa có phê duyệt bắt buộc. Bằng chứng portfolio: một luồng chạy được hoặc báo cáo tái lập được cho giai đoạn này; chỉ có tài liệu không chứng minh đã thực thi.

## Giai đoạn 9 — Hoàn thiện quan sát hệ thống

Mục tiêu/phạm vi/đầu ra: Tám dashboard và cảnh báo có hành động đã kiểm thử. Điều kiện/quan hệ phụ thuộc: P5 đạt GO, P6 đạt GO, P7 đạt GO, P8 đạt GO. Ước lượng: **40h**; rủi ro **TRUNG BÌNH**. Kiểm thử bắt buộc: T-OBS-01.

| Tác vụ | Ưu tiên | Công việc có thể đánh giá độc lập | Phụ thuộc | Nghiệm thu / bằng chứng | Giờ |
|---|---|---|---|---|---:|
| P9.01 | P1 | Hoàn thiện dashboard HTTP/JVM và bảo mật với nhãn hữu hạn | P5,P6,P7,P8 | Artifact + các assertion/báo cáo liên quan đến T-OBS-01; chủ dự án giải thích được diff | 8 |
| P9.02 | P1 | Hoàn thiện dashboard DB/Redis pool/lock/cache | P9.01 | Artifact + các assertion/báo cáo liên quan đến T-OBS-01; chủ dự án giải thích được diff | 8 |
| P9.03 | P1 | Hoàn thiện dashboard discovery/nhà cung cấp/job | P9.02 | Artifact + các assertion/báo cáo liên quan đến T-OBS-01; chủ dự án giải thích được diff | 8 |
| P9.04 | P1 | Thêm tương quan OTel lấy mẫu và test che dữ liệu khi exporter lỗi | P9.03 | Artifact + các assertion/báo cáo liên quan đến T-OBS-01; chủ dự án giải thích được diff | 8 |
| P9.05 | P1 | Thử ngưỡng cảnh báo và liên kết hành động trong runbook | P9.04 | Artifact + các assertion/báo cáo liên quan đến T-OBS-01; chủ dự án giải thích được diff | 8 |

Điều kiện hoàn tất / GO: Tám dashboard và cảnh báo có hành động đã kiểm thử; T-OBS-01 có bằng chứng gắn với commit/môi trường, đã rà soát hợp đồng và quyền sở hữu nguồn, không còn trở ngại phát hành áp dụng. NO-GO: thiếu bằng chứng runtime, bất biến không đạt hoặc chưa có phê duyệt bắt buộc. Bằng chứng portfolio: một luồng chạy được hoặc báo cáo tái lập được cho giai đoạn này; chỉ có tài liệu không chứng minh đã thực thi.

## Giai đoạn 10 — Kỹ thuật hiệu năng

Mục tiêu/phạm vi/đầu ra: Báo cáo trước/sau có thể lặp lại cùng giới hạn năng lực. Điều kiện/quan hệ phụ thuộc: P9 đạt GO. Ước lượng: **80h**; rủi ro **CAO**. Kiểm thử bắt buộc: T-PERF-01,T-PERF-02,T-PERF-03,T-PERF-04.

| Tác vụ | Ưu tiên | Công việc có thể đánh giá độc lập | Phụ thuộc | Nghiệm thu / bằng chứng | Giờ |
|---|---|---|---|---|---:|
| P10.01 | P1 | Cố định môi trường B1/hash dữ liệu và cấu hình bộ tạo tải | P9 | Artifact + các assertion/báo cáo liên quan đến T-PERF-01; chủ dự án giải thích được diff | 8 |
| P10.02 | P1 | Sinh tập 10k/100k dữ liệu lệch, thiếu và ở ranh giới | P10.01 | Artifact + các assertion/báo cáo liên quan đến T-PERF-01; chủ dự án giải thích được diff | 8 |
| P10.03 | P1 | So sánh phương án không gian và bộ đệm/kế hoạch EXPLAIN | P10.02 | Artifact + các assertion/báo cáo liên quan đến T-PERF-01; chủ dự án giải thích được diff | 8 |
| P10.04 | P1 | Chạy tối ưu truy vấn trước/sau và ghi bằng chứng tính đúng | P10.03 | Artifact + các assertion/báo cáo liên quan đến T-PERF-01; chủ dự án giải thích được diff | 8 |
| P10.05 | P1 | Chạy so sánh cache/hot-key/stampede và báo cáo bộ nhớ | P10.04 | Artifact + các assertion/báo cáo liên quan đến T-PERF-01; chủ dự án giải thích được diff | 8 |
| P10.06 | P1 | Chạy tải hỗn hợp trung bình/stress/spike/điểm gãy | P10.05 | Artifact + các assertion/báo cáo liên quan đến T-PERF-01; chủ dự án giải thích được diff | 8 |
| P10.07 | P1 | Chạy kịch bản tải kéo dài/người dùng nóng/giao dịch đồng thời | P10.06 | Artifact + các assertion/báo cáo liên quan đến T-PERF-01; chủ dự án giải thích được diff | 8 |
| P10.08 | P1 | Chạy nghiên cứu thông lượng/khôi phục nhập dữ liệu và cô lập nhà cung cấp | P10.07 | Artifact + các assertion/báo cáo liên quan đến T-PERF-01; chủ dự án giải thích được diff | 8 |
| P10.09 | P1 | Chạy benchmark lỗi/khôi phục nhiều instance và phân tích nút thắt | P10.08 | Artifact + các assertion/báo cáo liên quan đến T-PERF-01; chủ dự án giải thích được diff | 8 |
| P10.10 | P1 | Lặp lại kiểm thử hồi quy các yếu tố thay đổi và ghi giới hạn trung thực | P10.09 | Artifact + các assertion/báo cáo liên quan đến T-PERF-01; chủ dự án giải thích được diff | 8 |

Điều kiện hoàn tất / GO: Báo cáo trước/sau có thể lặp lại cùng giới hạn năng lực; T-PERF-01,T-PERF-02,T-PERF-03,T-PERF-04 có bằng chứng gắn với commit/môi trường, đã rà soát hợp đồng và quyền sở hữu nguồn, không còn trở ngại phát hành áp dụng. NO-GO: thiếu bằng chứng runtime, bất biến không đạt hoặc chưa có phê duyệt bắt buộc. Bằng chứng portfolio: một luồng chạy được hoặc báo cáo tái lập được cho giai đoạn này; chỉ có tài liệu không chứng minh đã thực thi.

## Giai đoạn 11 — Sẵn sàng vận hành và cloud tùy chọn

Mục tiêu/phạm vi/đầu ra: Bằng chứng triển khai/khôi phục tái lập được; cloud có cổng duyệt. Điều kiện/quan hệ phụ thuộc: P10 đạt GO. Ước lượng: **40h**; rủi ro **CAO**. Kiểm thử bắt buộc: T-OPS-01,T-SEC-01.

| Tác vụ | Ưu tiên | Công việc có thể đánh giá độc lập | Phụ thuộc | Nghiệm thu / bằng chứng | Giờ |
|---|---|---|---|---|---:|
| P11.01 | P0 | Gia cố image nonroot/proxy/secret và endpoint vận hành riêng tư | P10 | Artifact + các assertion/báo cáo liên quan đến T-OPS-01; chủ dự án giải thích được diff | 8 |
| P11.02 | P0 | Triển khai một runner migration và diễn tập rollback expand-contract | P11.01 | Artifact + các assertion/báo cáo liên quan đến T-OPS-01; chủ dự án giải thích được diff | 8 |
| P11.03 | P0 | Triển khai sao lưu mã hóa và diễn tập khôi phục/đối soát xóa dữ liệu | P11.02 | Artifact + các assertion/báo cáo liên quan đến T-OPS-01; chủ dự án giải thích được diff | 8 |
| P11.04 | P2 | Chọn chi phí/kiến trúc cloud với chủ dự án; chỉ triển khai sau khi được phép | P11.03 | Artifact + các assertion/báo cáo liên quan đến T-OPS-01; chủ dự án giải thích được diff | 8 |
| P11.05 | P0 | Xác minh mô hình hai API cộng worker, smoke test staging CI/CD và khôi phục | P11.04 | Artifact + các assertion/báo cáo liên quan đến T-OPS-01; chủ dự án giải thích được diff | 8 |

Điều kiện hoàn tất / GO: Bằng chứng triển khai/khôi phục tái lập được; cloud có cổng duyệt; T-OPS-01,T-SEC-01 có bằng chứng gắn với commit/môi trường, đã rà soát hợp đồng và quyền sở hữu nguồn, không còn trở ngại phát hành áp dụng. NO-GO: thiếu bằng chứng runtime, bất biến không đạt hoặc chưa có phê duyệt bắt buộc. Bằng chứng portfolio: một luồng chạy được hoặc báo cáo tái lập được cho giai đoạn này; chỉ có tài liệu không chứng minh đã thực thi.

## Giai đoạn 12 — Phát hành bằng chứng portfolio

Mục tiêu/phạm vi/đầu ra: Demo Level 2 và case study có thể tái lập độc lập. Điều kiện/quan hệ phụ thuộc: P10 đạt GO. Ước lượng: **24h**; rủi ro **TRUNG BÌNH**. Kiểm thử bắt buộc: T-API-01,T-SEC-01,T-PERF-01.

| Tác vụ | Ưu tiên | Công việc có thể đánh giá độc lập | Phụ thuộc | Nghiệm thu / bằng chứng | Giờ |
|---|---|---|---|---|---:|
| P12.01 | P1 | Chạy nghiệm thu tích hợp/bảo mật đầy đủ từ checkout sạch | P10 | Artifact + các assertion/báo cáo liên quan đến T-API-01; chủ dự án giải thích được diff | 8 |
| P12.02 | P1 | Hoàn thiện sáu case study có bằng chứng, README/demo và câu chữ CV | P12.01 | Artifact + các assertion/báo cáo liên quan đến T-API-01; chủ dự án giải thích được diff | 8 |
| P12.03 | P1 | Chủ dự án rà soát cổng/vấn đề còn lại và gắn tag phát hành khi được phép | P12.02 | Artifact + các assertion/báo cáo liên quan đến T-API-01; chủ dự án giải thích được diff | 8 |

Điều kiện hoàn tất / GO: Demo Level 2 và case study có thể tái lập độc lập; T-API-01,T-SEC-01,T-PERF-01 có bằng chứng gắn với commit/môi trường, đã rà soát hợp đồng và quyền sở hữu nguồn, không còn trở ngại phát hành áp dụng. NO-GO: thiếu bằng chứng runtime, bất biến không đạt hoặc chưa có phê duyệt bắt buộc. Bằng chứng portfolio: một luồng chạy được hoặc báo cáo tái lập được cho giai đoạn này; chỉ có tài liệu không chứng minh đã thực thi.

## Dự báo lại và dự phòng rủi ro

Ghi giờ thực tế cho triển khai/học/rà soát/test/gỡ lỗi của mỗi tác vụ; hằng tuần so sánh ước lượng còn lại với các phần việc đã hoàn tất và đo được. Khi một tác vụ đạt 1,5 lần ước lượng, dừng để tìm nguyên nhân, chia nhỏ hoặc ước lượng lại. Giữ 120 giờ dự phòng cho tích hợp liên module, công cụ, xử lý đồng thời, dữ liệu và làm lại benchmark; không dùng để thêm tính năng. Dự báo lại sau P1, P3, P6 và P10, nêu giả định cũ/mới. Các tuần thi phải giảm năng lực rõ ràng; không mặc định làm cuối tuần hay tăng ca.

Trở ngại bên ngoài: bằng chứng giấy phép, rà soát pháp lý/ghi nguồn, thông tin xác thực/thanh toán Google thật và ngân sách cloud. Khi bị chặn, tiếp tục công việc với dữ liệu tổng hợp/WireMock. Bộ phân tích nhập OSM tùy chọn, tìm kiếm gần đúng, đa dạng hóa/ML/LLM, broker/outbox, Terraform và HA là phần bổ sung P2/P3, cần ước lượng/quyết định mới. Không giấu chúng trong dự phòng. Tác vụ cloud ở P11 chỉ được phép khi có yêu cầu triển khai/vận hành sau này và đã rà soát chi phí cụ thể.
