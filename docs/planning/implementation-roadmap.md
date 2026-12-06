# Lộ trình triển khai FoodRadar

Trạng thái: **Phạm vi đã chấp thuận** ngày 04-12-2026; ước lượng/điều kiện nghiệm thu sửa ngày 06-12-2026 đã được chủ dự án phê duyệt; bản đề xuất ban đầu lập ngày 2026-12-01 (Asia/Saigon). Chưa tác vụ triển khai nào hoàn thành chỉ vì thiết kế đã được chấp thuận. Nguồn lực là một sinh viên phát triển cùng coding agent, không phải hai kỹ sư; không tùy tiện giảm ước lượng nhờ AI.

## Kịch bản công sức và năng lực thực hiện

Rà soát bottom-up ngày 2026-12-06: **892 giờ baseline + 148 giờ dự phòng = 1040 giờ khả dĩ**. Phương án không làm P11 tùy chọn: 840 giờ baseline; khoảng 980 giờ khi phân bổ 88 giờ dự phòng. P11 không chặn Level 2; cloud/public có cổng riêng. Đây là ước lượng triển khai tương lai, không tính lại công soạn tài liệu đã hoàn tất.

| Kịch bản | Lạc quan | Khả dĩ | Bi quan |
|---|---:|---:|---:|
| Cơ sở | Ít lỗi tích hợp, năng suất tốt hơn ước lượng task | 892h task + 148h dự phòng | Học/tích hợp và benchmark làm lại nhiều hơn |
| **Tổng giờ** | **790** | **1040** | **1350** |

Ước lượng mỗi task bao gồm học, làm, review, test, gỡ lỗi và tài liệu cần thiết; các nhóm phân loại cũ không cộng chồng lên task. Task 2–4h nhỏ, 4–8h vừa, 8–16h phức tạp; vượt 16h phải tách trước khi làm. Spike có timebox và deliverable. Dự phòng 148h dành cho lỗi tích hợp và làm lại, không phải effort của task. Chênh +172h baseline so với 720h cũ chủ yếu do giao dịch/ingestion, bảo mật và benchmark đã bị ép cùng 8h. Không rút test để khớp deadline.

Dự báo mới giả định bắt đầu triển khai 2026-12-07 sau khi Phase 0 thực sự GO; đây là mốc mô phỏng, không hứa ngày GO. Ngày kết thúc = mốc này + làm tròn lên(tổng giờ/giờ tập trung mỗi tuần) tuần, chưa tính kỳ thi/nghỉ/chờ giấy phép. Chờ bên ngoài không phải effort kỹ thuật.

| Năng lực | Lạc quan: giờ/tuần/ngày | Khả dĩ: giờ/tuần/ngày | Bi quan: giờ/tuần/ngày |
|---|---|---|---|
| 15h/week | 790h / 53wk / 2027-12-13 | 1040h / 70wk / 2028-04-10 | 1350h / 90wk / 2028-08-28 |
| 25h/week | 790h / 32wk / 2027-07-19 | 1040h / 42wk / 2027-09-27 | 1350h / 54wk / 2027-12-20 |
| 40h/week | 790h / 20wk / 2027-04-26 | 1040h / 26wk / 2027-06-07 | 1350h / 34wk / 2027-08-02 |


## Quan hệ phụ thuộc, cột mốc và quy tắc hoàn thành

P0->P1->P2->P3->P4->P5; P6 cần P2/P3/P4 và hoàn tất trước khi làm việc với nhà cung cấp có phí/công khai; P7->P8->P9->P10->P12. P11 là phần mở rộng Level 3 tùy chọn sau P10. Số liệu cơ bản, bảo mật, kiểm thử tự động, chặn tốc độ và độ tin cậy bắt đầu từ P1/P2 rồi được cải tiến dần; P9 hoàn thiện dashboard, không phải lần đầu thêm quan sát hệ thống. Hàng đợi bền vững được xây ở P3, không đẩy sang P8. P8 chỉ gia cố luồng đã bền vững.

Các mốc portfolio độc lập được định nghĩa trong bảng bên dưới; mọi trạng thái hiện là NOT_RUN. P11 cloud tùy chọn không chặn mốc Level 2. Không diễn giải mốc tài liệu là ứng dụng đã chạy.

| Mốc | Task bắt buộc / baseline cộng dồn | Chức năng và kiểm chứng cần có | Bằng chứng công bố được / giới hạn |
|---|---:|---|---|
| M1 Geospatial Vertical Slice | P0–P1 / 104h | Spring/PostGIS, seed synthetic, query không gian, HTTP, CI; T-DB-01,T-GEO-01,T-ARCH-01 | Demo và test chạy thật; chỉ mô tả geospatial synthetic, chưa nhận bảo mật đầy đủ |
| M1.5 Secure Geospatial Backend | P0–P2 / 226h | M1 + auth/JWT/session, preferences, favorites, concurrency; T-AUTH-01/02,T-PREF-01,T-FAV-01,T-DELETE-01 | Repo/demo bảo mật đã test; chưa nhận nhập liệu bền vững |
| M2 Durable Data Platform | P0–P4 / 430h | Worker, lease/fencing/checkpoint/công bố, owned/synthetic search; T-DATA-01/02,T-JOB-01/02/03,T-GEO-01..03 | Video/log/DB state của restart và atomic publication; chưa nhận Redis hay ranking cá nhân hóa |
| M2.5 Recommendation & Redis | P0–P6 / 574h | Ranking, preferences, rate limit phân tán, version cache, hai instance; T-RANK-01,T-REDIS-01..04,T-COST-01 | Golden tests, concurrency và benchmark nhỏ có môi trường; chưa nhận phạm vi Level 2 đầy đủ |
| M3 Advanced Backend Portfolio | P0–P10 + P12, bỏ P11 / 840h | Google có cổng quyền, reliability, observability, benchmark, recovery, demo; các test bắt buộc P7–P10,P12 | Case study có lệnh/commit/giới hạn, có thể ghi CV theo bằng chứng thực; không cần cloud/public |
| M4 Production oriented | M3 + P11 / 892h | Cloud có phê duyệt, backup/restore, CI/CD và dữ liệu thật có quyền nếu dùng; T-OPS-01,T-SEC-01 | Bằng chứng vận hành và pháp lý riêng; không tự động đạt chỉ vì M3 |

Mỗi mốc cần GO của mọi phase/task trong hàng, evidence gắn commit/môi trường và xác nhận của chủ dự án; effort ở bảng là baseline, chưa cộng contingency. Mốc tuyển dụng không phải cổng phát hành công khai. Dự báo lại sau P1, P3, P6 và P10 từ giờ thực tế; không cam kết ngày theo kịch bản trên khi P0 chưa GO.

P0 là việc thiết yếu cho tính đúng/bảo mật/cột mốc; P1 bổ sung chiều sâu quan trọng; P2 là mở rộng có điều kiện; P3 là cải tiến tương lai. Mức ưu tiên khác với mức nghiêm trọng: vi phạm về bảo mật/hỏng dữ liệu/giấy phép/giao dịch/hợp đồng luôn chặn bản phát hành bị ảnh hưởng. Phê duyệt tài liệu không đồng nghĩa tác vụ hoặc bản phát hành đã hoàn thành.

Mỗi tác vụ có giờ dự kiến riêng và giới hạn tối đa 16h trước khi chia nhỏ; Definition of Done chung gồm review, test phù hợp, tài liệu/evidence và owner hiểu code. Cột nghiệm thu là điều kiện riêng của task; với phase sau P1, chi tiết sẽ được chốt lại sau spike tương ứng. Các task trong phase mặc định tuần tự; task đầu phụ thuộc cổng phase trước. Không điền sẵn Done hoặc PASS.

## Giai đoạn 0 — Rà soát kiến trúc

Mục tiêu/phạm vi/đầu ra: chốt baseline tài liệu v1 và chạy spike tương thích tối thiểu. Điều kiện: đã khảo sát repo; các thay đổi invariant mới cần chủ dự án quyết định. Ước lượng: **40h**; rủi ro **CAO**. Cổng: kiểm tra tĩnh tài liệu; Java/BOM/Spring Boot/Modulith/Flyway/Testcontainers, PostgreSQL/PostGIS/pg_trgm/Redis và Spring Security smoke trên bản tối thiểu. T-API-01,T-ARCH-01,T-DATA-01 **chỉ** áp dụng các assertion tĩnh khả thi; phần runtime chuyển sang P1/P3 và các phase tương ứng, trạng thái NOT_RUN.

| Tác vụ | Ưu tiên | Công việc có thể đánh giá độc lập | Phụ thuộc | Nghiệm thu / bằng chứng | Giờ |
|---|---|---|---|---|---:|
| P0.01 | P0 | Rà soát phạm vi SRS/ADR và khác biệt hợp đồng so với bản thiết kế v1 ban đầu | chủ dự án rà soát phạm vi | Diff SRS/ADR/OpenAPI có danh sách quyết định hiện hành và đề xuất; mọi P0 có owner/status; báo cáo static T-API-01 gắn commit. | 4 |
| P0.02 | P0 | Kiểm tra giấy phép bộ dữ liệu và đặc tả bộ sinh dữ liệu tổng hợp | P0.01 | Sổ nguồn ghi giấy phép, quyền từng trường, môi trường, hạn, bằng chứng hash; generator synthetic có seed và cấm dữ liệu Google; owner duyệt nguồn dùng thử. | 6 |
| P0.03 | P0 | Chốt BOM/image và chạy spike Java/Spring/Modulith/Flyway/Testcontainers/Redis/Security | P0.02 | Spike timebox 12h: build tối thiểu và dependency tree khóa version/digest; kiểm chứng Java/BOM/Boot/Modulith/Flyway/Testcontainers/Redis/Security; log FAIL/NOT_RUN khi chưa chạy. | 12 |
| P0.04 | P0 | Xác minh OpenAPI/ví dụ/schema và chạy DDL thử trên DB PostGIS rỗng | P0.03 | Spike timebox 12h: validate OpenAPI/ví dụ/liên kết; chạy schema trên PostGIS rỗng, kiểm tra extension/FK/unique và Flyway order; lưu lệnh, image digest, kết quả. | 12 |
| P0.05 | P0 | Ước lượng backlog, duyệt các cổng và ghi giả định chưa giải quyết | P0.04 | Đối soát tổng giờ, phụ thuộc, P0 blocker và owner approval; chỉ GO khi spike/schema tĩnh có bằng chứng, runtime phase sau giữ NOT_RUN. | 6 |

Điều kiện hoàn tất / GO: static validation đạt; mọi spike tương thích và SQL thử nghiệm nêu trên có lệnh, phiên bản, kết quả gắn commit/môi trường; chủ dự án chấp thuận các amendment mới và không còn blocker cho P1. Chưa chạy spike thì P0 chưa GO. Không đòi full HTTP, kiến trúc Java hoàn chỉnh, ingestion, Redis concurrency hay benchmark trước khi có ứng dụng; các test đó NOT_RUN và thuộc phase triển khai. Bằng chứng portfolio P0 là báo cáo kỹ thuật tái lập được, không phải demo ứng dụng.

## Giai đoạn 1 — Nền tảng và luồng tìm kiếm xuyên suốt

Mục tiêu/phạm vi/đầu ra: Một luồng tìm kiếm HTTP PostGIS bằng dữ liệu tổng hợp, có CI và số liệu. Điều kiện/quan hệ phụ thuộc: P0 đạt GO. Ước lượng: **64h**; rủi ro **TRUNG BÌNH**. Kiểm thử bắt buộc: T-DB-01,T-GEO-01,T-ARCH-01.

| Tác vụ | Ưu tiên | Công việc có thể đánh giá độc lập | Phụ thuộc | Nghiệm thu / bằng chứng | Giờ |
|---|---|---|---|---|---:|
| P1.01 | P0 | Khởi tạo Java/Maven/MVC và hợp đồng các module | P0 | Build Java/MVC tối thiểu với hợp đồng module; ArchUnit/Modulith kiểm tra cạnh phụ thuộc; CI lưu log gắn commit. | 8 |
| P1.02 | P0 | Dựng Compose PostGIS/Redis cục bộ và xác minh cấu hình | P1.01 | Compose khởi động DB PostGIS và Redis từ checkout sạch; health/config không lộ secret; lưu digest và log smoke. | 8 |
| P1.03 | P0 | Thêm schema Flyway ban đầu cho catalog/identity và test migration | P1.02 | Flyway versions duy nhất đúng FK order; migrate DB rỗng và validate lại, kiểm tra constraint và seed taxonomy; test T-DB-01. | 12 |
| P1.04 | P0 | Sinh 1.000 địa điểm tổng hợp độc lập cùng seed/nguồn gốc | P1.03 | Generator cố định seed cho 1.000 địa điểm synthetic, provenance và ID ổn định; hai lần sinh có cùng hash, không nội dung Google. | 6 |
| P1.05 | P0 | Triển khai projection tìm kiếm theo bán kính với nguồn chỉ định rõ | P1.04 | Query geography giới hạn bán kính theo mét và nguồn/version ACTIVE; boundary oracle và EXPLAIN, không lẫn dataset; T-GEO-01. | 12 |
| P1.06 | P0 | Nối xác thực HTTP, xử lý lỗi và luồng chạy xuyên suốt | P1.05 | HTTP search đúng schema/source và 400/401/422/503 precedence; empty=200, request sai không gọi provider; T-API-02. | 10 |
| P1.07 | P0 | Thêm kiểm tra kiến trúc trong CI, số liệu request và che thông tin nhạy cảm | P1.06 | CI chạy kiểm tra module, DB integration và contract; metrics request hữu hạn nhãn, log redaction; lưu kết quả sạch gắn commit. | 8 |

Điều kiện hoàn tất / GO: Một luồng tìm kiếm HTTP PostGIS bằng dữ liệu tổng hợp, có CI và số liệu; T-DB-01,T-GEO-01,T-ARCH-01 có bằng chứng gắn với commit/môi trường, đã rà soát hợp đồng và quyền sở hữu nguồn, không còn trở ngại phát hành áp dụng. NO-GO: thiếu bằng chứng runtime, bất biến không đạt hoặc chưa có phê duyệt bắt buộc. Bằng chứng portfolio: một luồng chạy được hoặc báo cáo tái lập được cho giai đoạn này; chỉ có tài liệu không chứng minh đã thực thi.

## Giai đoạn 2 — Định danh và miền người dùng

Mục tiêu/phạm vi/đầu ra: Xác thực/tùy chọn/yêu thích/xóa tài khoản với bằng chứng tranh chấp đồng thời thực tế. Điều kiện/quan hệ phụ thuộc: P1 đạt GO. Ước lượng: **122h**; rủi ro **CAO**. Kiểm thử bắt buộc: T-AUTH-01,T-AUTH-02,T-PREF-01,T-FAV-01,T-DELETE-01.

| Tác vụ | Ưu tiên | Công việc có thể đánh giá độc lập | Phụ thuộc | Nghiệm thu / bằng chứng | Giờ |
|---|---|---|---|---|---:|
| P2.01 | P0 | Triển khai chuẩn hóa email/mật khẩu và Argon2id/danh sách cấm | P1 | Đầu ra: Triển khai chuẩn hóa email/mật khẩu và Argon2id/danh sách cấm; kiểm chứng HTTP/DB cho auth, quyền sở hữu và rollback qua T-AUTH-01; lưu trạng thái/lệnh gắn commit. | 10 |
| P2.02 | P0 | Triển khai test HTTP cho tranh chấp ràng buộc duy nhất khi đăng ký | P2.01 | Đầu ra: Triển khai test HTTP cho tranh chấp ràng buộc duy nhất khi đăng ký; kiểm chứng HTTP/DB cho auth, quyền sở hữu và rollback qua T-AUTH-01; lưu trạng thái/lệnh gắn commit. | 6 |
| P2.03 | P0 | Triển khai đăng nhập/lưu token family và cấp cookie sau commit an toàn | P2.02 | Đầu ra: Triển khai đăng nhập/lưu token family và cấp cookie sau commit an toàn; kiểm chứng HTTP/DB cho auth, quyền sở hữu và rollback qua T-AUTH-01; lưu trạng thái/lệnh gắn commit. | 12 |
| P2.04 | P0 | Triển khai xác minh chữ ký/claim JWT và phiên trong DB | P2.03 | Đầu ra: Triển khai xác minh chữ ký/claim JWT và phiên trong DB; kiểm chứng HTTP/DB cho auth, quyền sở hữu và rollback qua T-AUTH-01; lưu trạng thái/lệnh gắn commit. | 12 |
| P2.05 | P0 | Triển khai giao dịch tiêu thụ/luân chuyển refresh token | P2.04 | Đầu ra: Triển khai giao dịch tiêu thụ/luân chuyển refresh token; kiểm chứng HTTP/DB cho auth, quyền sở hữu và rollback qua T-AUTH-01; lưu trạng thái/lệnh gắn commit. | 12 |
| P2.06 | P0 | Triển khai commit kết quả replay và test refresh đồng thời | P2.05 | Đầu ra: Triển khai commit kết quả replay và test refresh đồng thời; kiểm chứng HTTP/DB cho auth, quyền sở hữu và rollback qua T-AUTH-01; lưu trạng thái/lệnh gắn commit. | 10 |
| P2.07 | P0 | Triển khai logout và kiểm tra Origin/CSRF/cookie | P2.06 | Đầu ra: Triển khai logout và kiểm tra Origin/CSRF/cookie; kiểm chứng HTTP/DB cho auth, quyền sở hữu và rollback qua T-AUTH-01; lưu trạng thái/lệnh gắn commit. | 8 |
| P2.08 | P0 | Triển khai GET/ETag tùy chọn và PUT thay thế có so khớp phiên bản | P2.07 | Đầu ra: Triển khai GET/ETag tùy chọn và PUT thay thế có so khớp phiên bản; kiểm chứng HTTP/DB cho auth, quyền sở hữu và rollback qua T-AUTH-01; lưu trạng thái/lệnh gắn commit. | 10 |
| P2.09 | P0 | Triển khai thêm/xóa tham chiếu yêu thích và test quyền sở hữu/duy nhất | P2.08 | Đầu ra: Triển khai thêm/xóa tham chiếu yêu thích và test quyền sở hữu/duy nhất; kiểm chứng HTTP/DB cho auth, quyền sở hữu và rollback qua T-AUTH-01; lưu trạng thái/lệnh gắn commit. | 8 |
| P2.10 | P0 | Triển khai phân trang keyset có chữ ký và giới hạn danh sách yêu thích | P2.09 | Đầu ra: Triển khai phân trang keyset có chữ ký và giới hạn danh sách yêu thích; kiểm chứng HTTP/DB cho auth, quyền sở hữu và rollback qua T-AUTH-01; lưu trạng thái/lệnh gắn commit. | 10 |
| P2.11 | P0 | Triển khai xóa tài khoản phối hợp và test rollback khi có lỗi | P2.10 | Đầu ra: Triển khai xóa tài khoản phối hợp và test rollback khi có lỗi; kiểm chứng HTTP/DB cho auth, quyền sở hữu và rollback qua T-AUTH-01; lưu trạng thái/lệnh gắn commit. | 14 |
| P2.12 | P0 | Thêm giới hạn chống lạm dụng cơ bản và rà soát đe dọa/hồi quy xác thực | P2.11 | Đầu ra: Thêm giới hạn chống lạm dụng cơ bản và rà soát đe dọa/hồi quy xác thực; kiểm chứng HTTP/DB cho auth, quyền sở hữu và rollback qua T-AUTH-01; lưu trạng thái/lệnh gắn commit. | 10 |

Điều kiện hoàn tất / GO: Xác thực/tùy chọn/yêu thích/xóa tài khoản với bằng chứng tranh chấp đồng thời thực tế; T-AUTH-01,T-AUTH-02,T-PREF-01,T-FAV-01,T-DELETE-01 có bằng chứng gắn với commit/môi trường, đã rà soát hợp đồng và quyền sở hữu nguồn, không còn trở ngại phát hành áp dụng. NO-GO: thiếu bằng chứng runtime, bất biến không đạt hoặc chưa có phê duyệt bắt buộc. Bằng chứng portfolio: một luồng chạy được hoặc báo cáo tái lập được cho giai đoạn này; chỉ có tài liệu không chứng minh đã thực thi.

## Giai đoạn 3 — Nền tảng dữ liệu và nhập liệu bền vững

Mục tiêu/phạm vi/đầu ra: Operator gửi snapshot; worker tiếp tục được và công bố nguyên tử. Điều kiện/quan hệ phụ thuộc: P2 đạt GO. Ước lượng: **124h**; rủi ro **CAO**. Kiểm thử bắt buộc: T-DATA-01,T-DATA-02,T-JOB-01,T-JOB-02,T-JOB-03.

| Tác vụ | Ưu tiên | Công việc có thể đánh giá độc lập | Phụ thuộc | Nghiệm thu / bằng chứng | Giờ |
|---|---|---|---|---|---:|
| P3.01 | P0 | Triển khai vùng đệm/kho đăng ký artifact kiểm soát kèm kiểm tra hash/kích thước | P2 | Đầu ra: Triển khai vùng đệm/kho đăng ký artifact kiểm soát kèm kiểm tra hash/kích thước; kiểm chứng PostgreSQL thật cho job, lease/checkpoint và active pointer qua T-DATA-01; lưu trạng thái/lệnh gắn commit. | 12 |
| P3.02 | P0 | Triển khai sổ cấp phép nguồn/bộ dữ liệu và cổng môi trường riêng tư | P3.01 | Đầu ra: Triển khai sổ cấp phép nguồn/bộ dữ liệu và cổng môi trường riêng tư; kiểm chứng PostgreSQL thật cho job, lease/checkpoint và active pointer qua T-DATA-01; lưu trạng thái/lệnh gắn commit. | 10 |
| P3.03 | P0 | Triển khai POST nhập dữ liệu của operator với idempotency bền vững | P3.02 | POST create dùng cùng Idempotency-Key/payload trả job cũ; khác payload 409; admission advisory lock giữ tổng non-terminal≤100 và 503 khi đầy; 101 kết nối thật, rollback/restart và trạng thái DB cuối qua T-JOB-01. | 14 |
| P3.04 | P0 | Triển khai GET job riêng tư với schema tiến độ an toàn | P3.03 | Đầu ra: Triển khai GET job riêng tư với schema tiến độ an toàn; kiểm chứng PostgreSQL thật cho job, lease/checkpoint và active pointer qua T-DATA-01; lưu trạng thái/lệnh gắn commit. | 6 |
| P3.05 | P0 | Triển khai nhận lease bằng SKIP LOCKED và executor worker có giới hạn | P3.04 | PENDING đủ điều kiện được claim/commit RUNNING với lease owner/generation; hai worker không cùng generation; claim commit trước parse; test PostgreSQL hai connection và DB state qua T-JOB-02. | 12 |
| P3.06 | P0 | Triển khai xác minh/chuẩn hóa NDJSON theo luồng | P3.05 | Đầu ra: Triển khai xác minh/chuẩn hóa NDJSON theo luồng; kiểm chứng PostgreSQL thật cho job, lease/checkpoint và active pointer qua T-DATA-01; lưu trạng thái/lệnh gắn commit. | 12 |
| P3.07 | P0 | Triển khai ID ổn định/xử lý trùng và giao dịch checkpoint theo lô | P3.06 | Đầu ra: Triển khai ID ổn định/xử lý trùng và giao dịch checkpoint theo lô; kiểm chứng PostgreSQL thật cho job, lease/checkpoint và active pointer qua T-DATA-01; lưu trạng thái/lệnh gắn commit. | 16 |
| P3.08 | P0 | Triển khai heartbeat/reaper/fencing với test hai worker | P3.07 | Đầu ra: Triển khai heartbeat/reaper/fencing với test hai worker; kiểm chứng PostgreSQL thật cho job, lease/checkpoint và active pointer qua T-DATA-01; lưu trạng thái/lệnh gắn commit. | 16 |
| P3.09 | P0 | Triển khai công bố snapshot hoàn chỉnh và rào phiên bản nền | P3.08 | Publication kiểm tra quyền/base version/fencing sau khóa source→dataset→job; chỉ một ACTIVE, ghi retired_at và job COMPLETED cùng commit; tiêm crash, T-JOB-03. | 14 |
| P3.10 | P0 | Gây lỗi worker/mất DB và xác minh dữ liệu dở dang không hiển thị | P3.09 | Đầu ra: Gây lỗi worker/mất DB và xác minh dữ liệu dở dang không hiển thị; kiểm chứng PostgreSQL thật cho job, lease/checkpoint và active pointer qua T-DATA-01; lưu trạng thái/lệnh gắn commit. | 12 |

Điều kiện hoàn tất / GO: Operator gửi snapshot; worker tiếp tục được và công bố nguyên tử; T-DATA-01,T-DATA-02,T-JOB-01,T-JOB-02,T-JOB-03 có bằng chứng gắn với commit/môi trường, đã rà soát hợp đồng và quyền sở hữu nguồn, không còn trở ngại phát hành áp dụng. NO-GO: thiếu bằng chứng runtime, bất biến không đạt hoặc chưa có phê duyệt bắt buộc. Bằng chứng portfolio: một luồng chạy được hoặc báo cáo tái lập được cho giai đoạn này; chỉ có tài liệu không chứng minh đã thực thi.

## Giai đoạn 4 — Tìm kiếm không gian và tiếng Việt

Mục tiêu/phạm vi/đầu ra: Snapshot tìm kiếm nghiêm ngặt và bằng chứng đánh đổi giữa tìm văn bản/ứng viên. Điều kiện/quan hệ phụ thuộc: P3 đạt GO. Ước lượng: **80h**; rủi ro **CAO**. Kiểm thử bắt buộc: T-GEO-01,T-GEO-02,T-GEO-03.

| Tác vụ | Ưu tiên | Công việc có thể đánh giá độc lập | Phụ thuộc | Nghiệm thu / bằng chứng | Giờ |
|---|---|---|---|---|---:|
| P4.01 | P0 | Triển khai geography/projection bán kính và test oracle tại ranh giới | P3 | Đầu ra: Triển khai geography/projection bán kính và test oracle tại ranh giới; kiểm chứng oracle ứng viên đầy đủ, ranh giới/điều kiện cứng và EXPLAIN qua T-GEO-01; lưu trạng thái/lệnh gắn commit. | 12 |
| P4.02 | P0 | Thêm chỉ mục GiST, phiên bản/loại/danh mục và lưu kế hoạch truy vấn | P4.01 | Đầu ra: Thêm chỉ mục GiST, phiên bản/loại/danh mục và lưu kế hoạch truy vấn; kiểm chứng oracle ứng viên đầy đủ, ranh giới/điều kiện cứng và EXPLAIN qua T-GEO-01; lưu trạng thái/lệnh gắn commit. | 8 |
| P4.03 | P0 | Triển khai tìm theo tên/bí danh tiếng Việt đã chuẩn hóa | P4.02 | Đầu ra: Triển khai tìm theo tên/bí danh tiếng Việt đã chuẩn hóa; kiểm chứng oracle ứng viên đầy đủ, ranh giới/điều kiện cứng và EXPLAIN qua T-GEO-01; lưu trạng thái/lệnh gắn commit. | 10 |
| P4.04 | P0 | Triển khai cờ thử nghiệm pg_trgm và test tập lỗi gõ | P4.03 | Đầu ra: Triển khai cờ thử nghiệm pg_trgm và test tập lỗi gõ; kiểm chứng oracle ứng viên đầy đủ, ranh giới/điều kiện cứng và EXPLAIN qua T-GEO-01; lưu trạng thái/lệnh gắn commit. | 6 |
| P4.05 | P0 | Triển khai điều kiện cứng cho danh mục/điểm/số đánh giá trước giới hạn | P4.04 | Đầu ra: Triển khai điều kiện cứng cho danh mục/điểm/số đánh giá trước giới hạn; kiểm chứng oracle ứng viên đầy đủ, ranh giới/điều kiện cứng và EXPLAIN qua T-GEO-01; lưu trạng thái/lệnh gắn commit. | 12 |
| P4.06 | P0 | Triển khai điều kiện cứng cho tính hợp lệ của giá/ngân sách | P4.05 | Đầu ra: Triển khai điều kiện cứng cho tính hợp lệ của giá/ngân sách; kiểm chứng oracle ứng viên đầy đủ, ranh giới/điều kiện cứng và EXPLAIN qua T-GEO-01; lưu trạng thái/lệnh gắn commit. | 8 |
| P4.07 | P0 | Triển khai điều kiện giờ mở cửa/lịch ngoại lệ/múi giờ trước giới hạn | P4.06 | Giờ mở cửa xét requestedVisitTime từ lịch/ngoại lệ, quyền/rating/giá xét requestTime; qua đêm/DST/ngoài lịch cho unknown; oracle T-GEO-02. | 14 |
| P4.08 | P0 | Triển khai quy tắc tràn cap 5001 và oracle ứng viên top-K chính xác | P4.07 | Đầu ra: Triển khai quy tắc tràn cap 5001 và oracle ứng viên top-K chính xác; kiểm chứng oracle ứng viên đầy đủ, ranh giới/điều kiện cứng và EXPLAIN qua T-GEO-01; lưu trạng thái/lệnh gắn commit. | 10 |

Điều kiện hoàn tất / GO: Snapshot tìm kiếm nghiêm ngặt và bằng chứng đánh đổi giữa tìm văn bản/ứng viên; T-GEO-01,T-GEO-02,T-GEO-03 có bằng chứng gắn với commit/môi trường, đã rà soát hợp đồng và quyền sở hữu nguồn, không còn trở ngại phát hành áp dụng. NO-GO: thiếu bằng chứng runtime, bất biến không đạt hoặc chưa có phê duyệt bắt buộc. Bằng chứng portfolio: một luồng chạy được hoặc báo cáo tái lập được cho giai đoạn này; chỉ có tài liệu không chứng minh đã thực thi.

## Giai đoạn 5 — Gợi ý có thể giải thích

Mục tiêu/phạm vi/đầu ra: Ba chế độ tất định, cá nhân hóa tường minh và quy trình đánh giá. Điều kiện/quan hệ phụ thuộc: P4 đạt GO. Ước lượng: **70h**; rủi ro **CAO**. Kiểm thử bắt buộc: T-RANK-01,T-RANK-02,T-RANK-03,T-EVAL-01.

| Tác vụ | Ưu tiên | Công việc có thể đánh giá độc lập | Phụ thuộc | Nghiệm thu / bằng chứng | Giờ |
|---|---|---|---|---|---:|
| P5.01 | P1 | Triển khai hợp đồng đủ điều kiện của ứng viên/ngữ cảnh/đặc trưng | P4 | Đầu ra: Triển khai hợp đồng đủ điều kiện của ứng viên/ngữ cảnh/đặc trưng; kiểm chứng golden score/order/reason, dữ liệu thiếu và config version qua T-RANK-01; lưu trạng thái/lệnh gắn commit. | 8 |
| P5.02 | P1 | Triển khai chiến lược khoảng cách và điểm đánh giá Bayesian | P5.01 | Đầu ra: Triển khai chiến lược khoảng cách và điểm đánh giá Bayesian; kiểm chứng golden score/order/reason, dữ liệu thiếu và config version qua T-RANK-01; lưu trạng thái/lệnh gắn commit. | 10 |
| P5.03 | P1 | Triển khai chuẩn hóa độ liên quan, xác minh cấu hình và quản lý phiên bản | P5.02 | Đầu ra: Triển khai chuẩn hóa độ liên quan, xác minh cấu hình và quản lý phiên bản; kiểm chứng golden score/order/reason, dữ liệu thiếu và config version qua T-RANK-01; lưu trạng thái/lệnh gắn commit. | 10 |
| P5.04 | P1 | Đọc tùy chọn tường minh qua hợp đồng module và xử lý cold start | P5.03 | Đầu ra: Đọc tùy chọn tường minh qua hợp đồng module và xử lý cold start; kiểm chứng golden score/order/reason, dữ liệu thiếu và config version qua T-RANK-01; lưu trạng thái/lệnh gắn commit. | 8 |
| P5.05 | P1 | Triển khai bộ so sánh top-K ổn định và lý do dựa trên dữ kiện | P5.04 | Đầu ra: Triển khai bộ so sánh top-K ổn định và lý do dựa trên dữ kiện; kiểm chứng golden score/order/reason, dữ liệu thiếu và config version qua T-RANK-01; lưu trạng thái/lệnh gắn commit. | 10 |
| P5.06 | P1 | Thêm golden test cho giới hạn, tính đơn điệu, dữ liệu thiếu, phiên bản | P5.05 | Đầu ra: Thêm golden test cho giới hạn, tính đơn điệu, dữ liệu thiếu, phiên bản; kiểm chứng golden score/order/reason, dữ liệu thiếu và config version qua T-RANK-01; lưu trạng thái/lệnh gắn commit. | 8 |
| P5.07 | P1 | Tạo biểu mẫu/tập đánh giá độc lập và bộ đánh giá baseline | P5.06 | Đầu ra: Tạo biểu mẫu/tập đánh giá độc lập và bộ đánh giá baseline; kiểm chứng golden score/order/reason, dữ liệu thiếu và config version qua T-RANK-01; lưu trạng thái/lệnh gắn commit. | 8 |
| P5.08 | P1 | Chạy ablation/độ nhạy trên dữ liệu tổng hợp hiện có; báo cáo thiếu hụt chất lượng thực | P5.07 | Đầu ra: Chạy ablation/độ nhạy trên dữ liệu tổng hợp hiện có; báo cáo thiếu hụt chất lượng thực; kiểm chứng golden score/order/reason, dữ liệu thiếu và config version qua T-RANK-01; lưu trạng thái/lệnh gắn commit. | 8 |

Điều kiện hoàn tất / GO: Ba chế độ tất định, cá nhân hóa tường minh và quy trình đánh giá; T-RANK-01,T-RANK-02,T-RANK-03,T-EVAL-01 có bằng chứng gắn với commit/môi trường, đã rà soát hợp đồng và quyền sở hữu nguồn, không còn trở ngại phát hành áp dụng. NO-GO: thiếu bằng chứng runtime, bất biến không đạt hoặc chưa có phê duyệt bắt buộc. Bằng chứng portfolio: một luồng chạy được hoặc báo cáo tái lập được cho giai đoạn này; chỉ có tài liệu không chứng minh đã thực thi.

## Giai đoạn 6 — Tính nhất quán Redis và xét duyệt yêu cầu dùng chung

Mục tiêu/phạm vi/đầu ra: Giới hạn trên hai instance và cache chi tiết theo phiên bản đã đo. Điều kiện/quan hệ phụ thuộc: P2 đạt GO, P3 đạt GO, P4 đạt GO. Ước lượng: **74h**; rủi ro **CAO**. Kiểm thử bắt buộc: T-REDIS-01,T-REDIS-02,T-REDIS-03,T-REDIS-04,T-COST-01.

| Tác vụ | Ưu tiên | Công việc có thể đánh giá độc lập | Phụ thuộc | Nghiệm thu / bằng chứng | Giờ |
|---|---|---|---|---|---:|
| P6.01 | P0 | Triển khai token bucket nguyên tử và test đồng hồ kiểm soát | P2,P3,P4 | Đầu ra: Triển khai token bucket nguyên tử và test đồng hồ kiểm soát; kiểm chứng hai instance và Redis/DB state cho limiter, cache/version/quyền nguồn qua T-REDIS-01; lưu trạng thái/lệnh gắn commit. | 12 |
| P6.02 | P0 | Triển khai định danh trusted proxy/HMAC và phạm vi auth/search/import | P6.01 | Đầu ra: Triển khai định danh trusted proxy/HMAC và phạm vi auth/search/import; kiểm chứng hai instance và Redis/DB state cho limiter, cache/version/quyền nguồn qua T-REDIS-01; lưu trạng thái/lệnh gắn commit. | 8 |
| P6.03 | P0 | Triển khai đặt chỗ ngân sách nhà cung cấp ngày/tháng bền vững | P6.02 | Đầu ra: Triển khai đặt chỗ ngân sách nhà cung cấp ngày/tháng bền vững; kiểm chứng hai instance và Redis/DB state cho limiter, cache/version/quyền nguồn qua T-REDIS-01; lưu trạng thái/lệnh gắn commit. | 10 |
| P6.04 | P0 | Triển khai cache chi tiết bất biến và kiểm tra metadata có thẩm quyền | P6.03 | Key có dataset/taxonomy/config version; loader kiểm tra quyền và version còn phục vụ; fill cũ không vượt revocation/retirement; T-REDIS-01. | 12 |
| P6.05 | P0 | Triển khai single-flight/TTL âm/jitter và fallback có giới hạn | P6.04 | Đầu ra: Triển khai single-flight/TTL âm/jitter và fallback có giới hạn; kiểm chứng hai instance và Redis/DB state cho limiter, cache/version/quyền nguồn qua T-REDIS-01; lưu trạng thái/lệnh gắn commit. | 10 |
| P6.06 | P0 | Chạy test tranh chấp hai instance/reset/eviction/rút nguồn | P6.05 | Đầu ra: Chạy test tranh chấp hai instance/reset/eviction/rút nguồn; kiểm chứng hai instance và Redis/DB state cho limiter, cache/version/quyền nguồn qua T-REDIS-01; lưu trạng thái/lệnh gắn commit. | 14 |
| P6.07 | P0 | So sánh cache TẮT/BẬT về hydration DB và độ trễ API | P6.06 | Đầu ra: So sánh cache TẮT/BẬT về hydration DB và độ trễ API; kiểm chứng hai instance và Redis/DB state cho limiter, cache/version/quyền nguồn qua T-REDIS-01; lưu trạng thái/lệnh gắn commit. | 8 |

Điều kiện hoàn tất / GO: Giới hạn trên hai instance và cache chi tiết theo phiên bản đã đo; T-REDIS-01,T-REDIS-02,T-REDIS-03,T-REDIS-04,T-COST-01 có bằng chứng gắn với commit/môi trường, đã rà soát hợp đồng và quyền sở hữu nguồn, không còn trở ngại phát hành áp dụng. NO-GO: thiếu bằng chứng runtime, bất biến không đạt hoặc chưa có phê duyệt bắt buộc. Bằng chứng portfolio: một luồng chạy được hoặc báo cáo tái lập được cho giai đoạn này; chỉ có tài liệu không chứng minh đã thực thi.

## Giai đoạn 7 — Nhà cung cấp bên ngoài và độ tin cậy

Mục tiêu/phạm vi/đầu ra: Adapter Google có cổng kiểm soát và cô lập lỗi tài nguyên. Điều kiện/quan hệ phụ thuộc: P5 đạt GO, P6 đạt GO. Ước lượng: **52h**; rủi ro **CAO**. Kiểm thử bắt buộc: T-GOOGLE-01,T-RELIABLE-01,T-COST-01.

| Tác vụ | Ưu tiên | Công việc có thể đánh giá độc lập | Phụ thuộc | Nghiệm thu / bằng chứng | Giờ |
|---|---|---|---|---|---:|
| P7.01 | P0 | Triển khai ánh xạ request Google Nearby/Text với tập trường cố định | P5,P6 | Đầu ra: Triển khai ánh xạ request Google Nearby/Text với tập trường cố định; kiểm chứng WireMock cho số call, timeout, ghi công và cô lập lỗi qua T-GOOGLE-01; lưu trạng thái/lệnh gắn commit. | 10 |
| P7.02 | P0 | Triển khai Details và response ghi nguồn theo nguồn dữ liệu | P7.01 | Đầu ra: Triển khai Details và response ghi nguồn theo nguồn dữ liệu; kiểm chứng WireMock cho số call, timeout, ghi công và cô lập lỗi qua T-GOOGLE-01; lưu trạng thái/lệnh gắn commit. | 8 |
| P7.03 | P0 | Triển khai ánh xạ timeout/lỗi HTTP cùng assertion chỉ gọi một lần | P7.02 | Đầu ra: Triển khai ánh xạ timeout/lỗi HTTP cùng assertion chỉ gọi một lần; kiểm chứng WireMock cho số call, timeout, ghi công và cô lập lỗi qua T-GOOGLE-01; lưu trạng thái/lệnh gắn commit. | 8 |
| P7.04 | P0 | Triển khai semaphore/pool/circuit và hủy khi quá deadline | P7.03 | Đầu ra: Triển khai semaphore/pool/circuit và hủy khi quá deadline; kiểm chứng WireMock cho số call, timeout, ghi công và cô lập lỗi qua T-GOOGLE-01; lưu trạng thái/lệnh gắn commit. | 10 |
| P7.05 | P0 | Chạy bão lỗi nhà cung cấp đồng thời với luồng nguồn sở hữu/xác thực | P7.04 | Đầu ra: Chạy bão lỗi nhà cung cấp đồng thời với luồng nguồn sở hữu/xác thực; kiểm chứng WireMock cho số call, timeout, ghi công và cô lập lỗi qua T-GOOGLE-01; lưu trạng thái/lệnh gắn commit. | 10 |
| P7.06 | P0 | Rà soát bảng chi phí/công tắc ngắt và quy trình smoke test thật có điều kiện | P7.05 | Đầu ra: Rà soát bảng chi phí/công tắc ngắt và quy trình smoke test thật có điều kiện; kiểm chứng WireMock cho số call, timeout, ghi công và cô lập lỗi qua T-GOOGLE-01; lưu trạng thái/lệnh gắn commit. | 6 |

Điều kiện hoàn tất / GO: Adapter Google có cổng kiểm soát và cô lập lỗi tài nguyên; T-GOOGLE-01,T-RELIABLE-01,T-COST-01 có bằng chứng gắn với commit/môi trường, đã rà soát hợp đồng và quyền sở hữu nguồn, không còn trở ngại phát hành áp dụng. NO-GO: thiếu bằng chứng runtime, bất biến không đạt hoặc chưa có phê duyệt bắt buộc. Bằng chứng portfolio: một luồng chạy được hoặc báo cáo tái lập được cho giai đoạn này; chỉ có tài liệu không chứng minh đã thực thi.

## Giai đoạn 8 — Gia cố luồng xử lý bền vững

Mục tiêu/phạm vi/đầu ra: Hoàn thiện retry/khôi phục/lưu giữ có giới hạn; không thêm broker khi chưa cần. Điều kiện/quan hệ phụ thuộc: P3 đạt GO, P6 đạt GO, P7 đạt GO. Ước lượng: **42h**; rủi ro **CAO**. Kiểm thử bắt buộc: T-JOB-02,T-JOB-03,T-JOB-04.

| Tác vụ | Ưu tiên | Công việc có thể đánh giá độc lập | Phụ thuộc | Nghiệm thu / bằng chứng | Giờ |
|---|---|---|---|---|---:|
| P8.01 | P0 | Triển khai chuyển trạng thái retry job lỗi có giới hạn và đúng quyền | P3,P6,P7 | FAILED→RETRYING lấy admission trước dataset/job; queue đầy 503 không đổi state, artifact hết hạn 409; retry đồng thời và idempotent 202 qua T-JOB-04. | 12 |
| P8.02 | P0 | Test bản ghi độc/hash sai/quyền hết hạn và phiên bản nền cũ | P8.01 | Đầu ra: Test bản ghi độc/hash sai/quyền hết hạn và phiên bản nền cũ; kiểm chứng race/failure injection cho retry/cleanup và active snapshot qua T-JOB-02; lưu trạng thái/lệnh gắn commit. | 10 |
| P8.03 | P0 | Triển khai dọn dữ liệu theo thời hạn và tắt worker an toàn | P8.02 | Cleanup batch≤100, không xóa ACTIVE/job có lease; purge payload trước row FK, file xác minh trước file_deleted_at; tiêm crash/retry/publication race qua T-DATA-02/T-JOB-04. | 16 |
| P8.04 | P0 | Rà soát consumer sự kiện và ghi quyết định không dùng outbox hoặc ADR mới khi cần | P8.03 | Đầu ra: Rà soát consumer sự kiện và ghi quyết định không dùng outbox hoặc ADR mới khi cần; kiểm chứng race/failure injection cho retry/cleanup và active snapshot qua T-JOB-02; lưu trạng thái/lệnh gắn commit. | 4 |

Điều kiện hoàn tất / GO: Hoàn thiện retry/khôi phục/lưu giữ có giới hạn; không thêm broker khi chưa cần; T-JOB-02,T-JOB-03,T-JOB-04 có bằng chứng gắn với commit/môi trường, đã rà soát hợp đồng và quyền sở hữu nguồn, không còn trở ngại phát hành áp dụng. NO-GO: thiếu bằng chứng runtime, bất biến không đạt hoặc chưa có phê duyệt bắt buộc. Bằng chứng portfolio: một luồng chạy được hoặc báo cáo tái lập được cho giai đoạn này; chỉ có tài liệu không chứng minh đã thực thi.

## Giai đoạn 9 — Hoàn thiện quan sát hệ thống

Mục tiêu/phạm vi/đầu ra: Tám dashboard và cảnh báo có hành động đã kiểm thử. Điều kiện/quan hệ phụ thuộc: P5 đạt GO, P6 đạt GO, P7 đạt GO, P8 đạt GO. Ước lượng: **34h**; rủi ro **TRUNG BÌNH**. Kiểm thử bắt buộc: T-OBS-01.

| Tác vụ | Ưu tiên | Công việc có thể đánh giá độc lập | Phụ thuộc | Nghiệm thu / bằng chứng | Giờ |
|---|---|---|---|---|---:|
| P9.01 | P1 | Hoàn thiện dashboard HTTP/JVM và bảo mật với nhãn hữu hạn | P5,P6,P7,P8 | Đầu ra: Hoàn thiện dashboard HTTP/JVM và bảo mật với nhãn hữu hạn; kiểm chứng dashboard/trace đã che PII và alert dẫn runbook qua T-OBS-01; lưu trạng thái/lệnh gắn commit. | 6 |
| P9.02 | P1 | Hoàn thiện dashboard DB/Redis pool/lock/cache | P9.01 | Đầu ra: Hoàn thiện dashboard DB/Redis pool/lock/cache; kiểm chứng dashboard/trace đã che PII và alert dẫn runbook qua T-OBS-01; lưu trạng thái/lệnh gắn commit. | 6 |
| P9.03 | P1 | Hoàn thiện dashboard discovery/nhà cung cấp/job | P9.02 | Đầu ra: Hoàn thiện dashboard discovery/nhà cung cấp/job; kiểm chứng dashboard/trace đã che PII và alert dẫn runbook qua T-OBS-01; lưu trạng thái/lệnh gắn commit. | 8 |
| P9.04 | P1 | Thêm tương quan OTel lấy mẫu và test che dữ liệu khi exporter lỗi | P9.03 | Đầu ra: Thêm tương quan OTel lấy mẫu và test che dữ liệu khi exporter lỗi; kiểm chứng dashboard/trace đã che PII và alert dẫn runbook qua T-OBS-01; lưu trạng thái/lệnh gắn commit. | 8 |
| P9.05 | P1 | Thử ngưỡng cảnh báo và liên kết hành động trong runbook | P9.04 | Đầu ra: Thử ngưỡng cảnh báo và liên kết hành động trong runbook; kiểm chứng dashboard/trace đã che PII và alert dẫn runbook qua T-OBS-01; lưu trạng thái/lệnh gắn commit. | 6 |

Điều kiện hoàn tất / GO: Tám dashboard và cảnh báo có hành động đã kiểm thử; T-OBS-01 có bằng chứng gắn với commit/môi trường, đã rà soát hợp đồng và quyền sở hữu nguồn, không còn trở ngại phát hành áp dụng. NO-GO: thiếu bằng chứng runtime, bất biến không đạt hoặc chưa có phê duyệt bắt buộc. Bằng chứng portfolio: một luồng chạy được hoặc báo cáo tái lập được cho giai đoạn này; chỉ có tài liệu không chứng minh đã thực thi.

## Giai đoạn 10 — Kỹ thuật hiệu năng

Mục tiêu/phạm vi/đầu ra: Báo cáo trước/sau có thể lặp lại cùng giới hạn năng lực. Điều kiện/quan hệ phụ thuộc: P9 đạt GO. Ước lượng: **110h**; rủi ro **CAO**. Kiểm thử bắt buộc: T-PERF-01,T-PERF-02,T-PERF-03,T-PERF-04.

| Tác vụ | Ưu tiên | Công việc có thể đánh giá độc lập | Phụ thuộc | Nghiệm thu / bằng chứng | Giờ |
|---|---|---|---|---|---:|
| P10.01 | P1 | Cố định môi trường B1/hash dữ liệu và cấu hình bộ tạo tải | P9 | Đầu ra: Cố định môi trường B1/hash dữ liệu và cấu hình bộ tạo tải; kiểm chứng before/after với seed, config, độ đúng và latency qua T-PERF-01; lưu trạng thái/lệnh gắn commit. | 8 |
| P10.02 | P1 | Sinh tập 10k/100k dữ liệu lệch, thiếu và ở ranh giới | P10.01 | Đầu ra: Sinh tập 10k/100k dữ liệu lệch, thiếu và ở ranh giới; kiểm chứng before/after với seed, config, độ đúng và latency qua T-PERF-01; lưu trạng thái/lệnh gắn commit. | 12 |
| P10.03 | P1 | So sánh phương án không gian và bộ đệm/kế hoạch EXPLAIN | P10.02 | Đầu ra: So sánh phương án không gian và bộ đệm/kế hoạch EXPLAIN; kiểm chứng before/after với seed, config, độ đúng và latency qua T-PERF-01; lưu trạng thái/lệnh gắn commit. | 12 |
| P10.04 | P1 | Chạy tối ưu truy vấn trước/sau và ghi bằng chứng tính đúng | P10.03 | Đầu ra: Chạy tối ưu truy vấn trước/sau và ghi bằng chứng tính đúng; kiểm chứng before/after với seed, config, độ đúng và latency qua T-PERF-01; lưu trạng thái/lệnh gắn commit. | 12 |
| P10.05 | P1 | Chạy so sánh cache/hot-key/stampede và báo cáo bộ nhớ | P10.04 | Đầu ra: Chạy so sánh cache/hot-key/stampede và báo cáo bộ nhớ; kiểm chứng before/after với seed, config, độ đúng và latency qua T-PERF-01; lưu trạng thái/lệnh gắn commit. | 10 |
| P10.06 | P1 | Chạy tải hỗn hợp trung bình/stress/spike/điểm gãy | P10.05 | Đầu ra: Chạy tải hỗn hợp trung bình/stress/spike/điểm gãy; kiểm chứng before/after với seed, config, độ đúng và latency qua T-PERF-01; lưu trạng thái/lệnh gắn commit. | 12 |
| P10.07 | P1 | Chạy kịch bản tải kéo dài/người dùng nóng/giao dịch đồng thời | P10.06 | Đầu ra: Chạy kịch bản tải kéo dài/người dùng nóng/giao dịch đồng thời; kiểm chứng before/after với seed, config, độ đúng và latency qua T-PERF-01; lưu trạng thái/lệnh gắn commit. | 12 |
| P10.08 | P1 | Chạy nghiên cứu thông lượng/khôi phục nhập dữ liệu và cô lập nhà cung cấp | P10.07 | Đầu ra: Chạy nghiên cứu thông lượng/khôi phục nhập dữ liệu và cô lập nhà cung cấp; kiểm chứng before/after với seed, config, độ đúng và latency qua T-PERF-01; lưu trạng thái/lệnh gắn commit. | 12 |
| P10.09 | P1 | Chạy benchmark lỗi/khôi phục nhiều instance và phân tích nút thắt | P10.08 | Đầu ra: Chạy benchmark lỗi/khôi phục nhiều instance và phân tích nút thắt; kiểm chứng before/after với seed, config, độ đúng và latency qua T-PERF-01; lưu trạng thái/lệnh gắn commit. | 12 |
| P10.10 | P1 | Lặp lại kiểm thử hồi quy các yếu tố thay đổi và ghi giới hạn trung thực | P10.09 | Đầu ra: Lặp lại kiểm thử hồi quy các yếu tố thay đổi và ghi giới hạn trung thực; kiểm chứng before/after với seed, config, độ đúng và latency qua T-PERF-01; lưu trạng thái/lệnh gắn commit. | 8 |

Điều kiện hoàn tất / GO: Báo cáo trước/sau có thể lặp lại cùng giới hạn năng lực; T-PERF-01,T-PERF-02,T-PERF-03,T-PERF-04 có bằng chứng gắn với commit/môi trường, đã rà soát hợp đồng và quyền sở hữu nguồn, không còn trở ngại phát hành áp dụng. NO-GO: thiếu bằng chứng runtime, bất biến không đạt hoặc chưa có phê duyệt bắt buộc. Bằng chứng portfolio: một luồng chạy được hoặc báo cáo tái lập được cho giai đoạn này; chỉ có tài liệu không chứng minh đã thực thi.

## Giai đoạn 11 — Sẵn sàng vận hành và cloud tùy chọn

Mục tiêu/phạm vi/đầu ra: Bằng chứng triển khai/khôi phục tái lập được; cloud có cổng duyệt. Điều kiện/quan hệ phụ thuộc: P10 đạt GO. Ước lượng: **52h**; rủi ro **CAO**. Kiểm thử bắt buộc: T-OPS-01,T-SEC-01.

| Tác vụ | Ưu tiên | Công việc có thể đánh giá độc lập | Phụ thuộc | Nghiệm thu / bằng chứng | Giờ |
|---|---|---|---|---|---:|
| P11.01 | P0 | Gia cố image nonroot/proxy/secret và endpoint vận hành riêng tư | P10 | Đầu ra: Gia cố image nonroot/proxy/secret và endpoint vận hành riêng tư; kiểm chứng restore cô lập, quyền và log khôi phục qua T-OPS-01; lưu trạng thái/lệnh gắn commit. | 10 |
| P11.02 | P0 | Triển khai một runner migration và diễn tập rollback expand-contract | P11.01 | Đầu ra: Triển khai một runner migration và diễn tập rollback expand-contract; kiểm chứng restore cô lập, quyền và log khôi phục qua T-OPS-01; lưu trạng thái/lệnh gắn commit. | 10 |
| P11.03 | P0 | Triển khai sao lưu mã hóa và diễn tập khôi phục/đối soát xóa dữ liệu | P11.02 | Đầu ra: Triển khai sao lưu mã hóa và diễn tập khôi phục/đối soát xóa dữ liệu; kiểm chứng restore cô lập, quyền và log khôi phục qua T-OPS-01; lưu trạng thái/lệnh gắn commit. | 14 |
| P11.04 | P2 | Chọn chi phí/kiến trúc cloud với chủ dự án; chỉ triển khai sau khi được phép | P11.03 | Đầu ra: Chọn chi phí/kiến trúc cloud với chủ dự án; chỉ triển khai sau khi được phép; kiểm chứng restore cô lập, quyền và log khôi phục qua T-OPS-01; lưu trạng thái/lệnh gắn commit. | 6 |
| P11.05 | P0 | Xác minh mô hình hai API cộng worker, smoke test staging CI/CD và khôi phục | P11.04 | Đầu ra: Xác minh mô hình hai API cộng worker, smoke test staging CI/CD và khôi phục; kiểm chứng restore cô lập, quyền và log khôi phục qua T-OPS-01; lưu trạng thái/lệnh gắn commit. | 12 |

Điều kiện hoàn tất / GO: Bằng chứng triển khai/khôi phục tái lập được; cloud có cổng duyệt; T-OPS-01,T-SEC-01 có bằng chứng gắn với commit/môi trường, đã rà soát hợp đồng và quyền sở hữu nguồn, không còn trở ngại phát hành áp dụng. NO-GO: thiếu bằng chứng runtime, bất biến không đạt hoặc chưa có phê duyệt bắt buộc. Bằng chứng portfolio: một luồng chạy được hoặc báo cáo tái lập được cho giai đoạn này; chỉ có tài liệu không chứng minh đã thực thi.

## Giai đoạn 12 — Phát hành bằng chứng portfolio

Mục tiêu/phạm vi/đầu ra: Demo Level 2 và case study có thể tái lập độc lập. Điều kiện/quan hệ phụ thuộc: P10 đạt GO. Ước lượng: **28h**; rủi ro **TRUNG BÌNH**. Kiểm thử bắt buộc: T-API-01,T-SEC-01,T-PERF-01.

| Tác vụ | Ưu tiên | Công việc có thể đánh giá độc lập | Phụ thuộc | Nghiệm thu / bằng chứng | Giờ |
|---|---|---|---|---|---:|
| P12.01 | P1 | Chạy nghiệm thu tích hợp/bảo mật đầy đủ từ checkout sạch | P10 | Từ checkout sạch chạy HTTP/DB/Redis/security suites theo release gate; lưu commit/image digest/log lỗi, không gán PASS cho test chưa chạy. | 12 |
| P12.02 | P1 | Hoàn thiện sáu case study có bằng chứng, README/demo và câu chữ CV | P12.01 | Đầu ra: Hoàn thiện sáu case study có bằng chứng, README/demo và câu chữ CV; kiểm chứng checkout sạch, case study có commit/lệnh và owner review qua T-API-01; lưu trạng thái/lệnh gắn commit. | 10 |
| P12.03 | P1 | Chủ dự án rà soát cổng/vấn đề còn lại và gắn tag phát hành khi được phép | P12.02 | Đầu ra: Chủ dự án rà soát cổng/vấn đề còn lại và gắn tag phát hành khi được phép; kiểm chứng checkout sạch, case study có commit/lệnh và owner review qua T-API-01; lưu trạng thái/lệnh gắn commit. | 6 |

Điều kiện hoàn tất / GO: Demo Level 2 và case study có thể tái lập độc lập; T-API-01,T-SEC-01,T-PERF-01 có bằng chứng gắn với commit/môi trường, đã rà soát hợp đồng và quyền sở hữu nguồn, không còn trở ngại phát hành áp dụng. NO-GO: thiếu bằng chứng runtime, bất biến không đạt hoặc chưa có phê duyệt bắt buộc. Bằng chứng portfolio: một luồng chạy được hoặc báo cáo tái lập được cho giai đoạn này; chỉ có tài liệu không chứng minh đã thực thi.

## Dự báo lại và dự phòng rủi ro

Ghi giờ thực tế cho triển khai/học/rà soát/test/gỡ lỗi của mỗi tác vụ; hằng tuần so sánh ước lượng còn lại với các phần việc đã hoàn tất và đo được. Khi một tác vụ đạt 1,5 lần ước lượng, dừng để tìm nguyên nhân, chia nhỏ hoặc ước lượng lại. Giữ 148 giờ dự phòng cho tích hợp liên module, công cụ, xử lý đồng thời, dữ liệu và làm lại benchmark; không dùng để thêm tính năng. Dự báo lại sau P1, P3, P6 và P10, nêu giả định cũ/mới. Các tuần thi phải giảm năng lực rõ ràng; không mặc định làm cuối tuần hay tăng ca.

Trở ngại bên ngoài: bằng chứng giấy phép, rà soát pháp lý/ghi nguồn, thông tin xác thực/thanh toán Google thật và ngân sách cloud. Khi bị chặn, tiếp tục công việc với dữ liệu tổng hợp/WireMock. Bộ phân tích nhập OSM tùy chọn, tìm kiếm gần đúng, đa dạng hóa/ML/LLM, broker/outbox, Terraform và HA là phần bổ sung P2/P3, cần ước lượng/quyết định mới. Không giấu chúng trong dự phòng. Tác vụ cloud ở P11 chỉ được phép khi có yêu cầu triển khai/vận hành sau này và đã rà soát chi phí cụ thể.
