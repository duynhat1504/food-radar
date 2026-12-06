# Kế hoạch benchmark hiệu năng và đánh giá khi lỗi

Trạng thái: **Accepted** cho kế hoạch ngày 04-12-2026. Chưa chạy ứng dụng, load test hay benchmark SQL. Các ngưỡng là tạm thời, chưa phải số đo. ADR-014 quản lý thay đổi; chỉ benchmark môi trường owned/được phép, không load test Google Places thật.

Quy mô 1.000/10.000/100.000 (1.000.000 tùy chọn) là **benchmark query/search**, nạp bằng seeder đặc quyền chỉ ở môi trường benchmark cô lập, seed cố định, có source policy/provenance và version hợp lệ. Nó không phải giới hạn import API: đường nhập chức năng vẫn tối đa 50.000 dòng/artifact. Báo cáo tách thông lượng upload/admission, worker/chunk, bulk seeder, PostgreSQL query và search HTTP; không dùng thông lượng seeder làm bằng chứng của worker. Xem [chiến lược nguồn](../data/data-source-strategy.md).

## Môi trường tái lập được

Baseline B1: host/VM Linux chuyên dụng 8 vCPU, 16 GiB RAM, SSD; ứng dụng 2 vCPU/2 GiB (`-Xms1g -Xmx1g`), PostgreSQL 2 vCPU/4 GiB/shared_buffers 1 GiB, Redis limiter 128 MiB + cache 256 MiB, worker 1 vCPU/1 GiB, giám sát có giới hạn riêng. Bộ tạo tải ngoài 2 vCPU/4 GiB trên host/nhóm process riêng; ghi RTT mạng, băng thông và TLS/proxy. Đây là cấu hình đề xuất, không khẳng định hiện có phần cứng. Nếu máy chủ dự án khác, ghi profile B2 trước khi đo, không gán kết quả B1.

Pin OS/kernel, mẫu CPU/lõi, RAM/swap, loại đĩa/dung lượng trống/fsync, runtime container/digest/giới hạn, vendor/phiên bản/flag/GC Java, commit/build/schema/config ứng dụng, PostgreSQL/PostGIS/extension, cấu hình Redis, Hikari API10/worker4, HTTP pool20, worker2/chunk250, mô hình thread, phiên bản k6 và tài nguyên bộ tạo tải. Ghi trạng thái trang/cache nóng/lạnh, seed/hash/kích thước, đường mạng, thời điểm và đầu ra thô. Giữ lệnh reset/tái lập cùng báo cáo; không âm thầm restart giữa các lần so sánh.

## Dataset và thí nghiệm SQL

Seed độc lập cố định 42/31415/271828, quy mô 1k/10k/100k và 1 triệu tùy chọn khi đủ đĩa/RAM. Trộn vùng phân bố đều và điểm nóng địa lý; category long-tail, rating/count có ngưỡng, tỷ lệ thiếu giá/giờ/rating 0/10/40%, ID trùng giống và mâu thuẫn, tọa độ sai, điểm đúng tại r và r±0,01 m bằng PostGIS ST_Project. Code/hash/phiên bản dataset độc lập Google. Một triệu là thí nghiệm scale tường minh, không bắt buộc để tuyên bố Cấp 2.

So Java Haversine trên toàn hàng, SQL Haversine, PostGIS không chỉ mục không gian, PostGIS+GiST, projection ứng viên PostGIS chính xác + ranking Java, và tính điểm SQL tương đương. Đo khác biệt tính đúng (cầu so với spheroid), CPU/heap/byte mạng cùng độ trễ. Thử M=100/500/1000/5000 so với oracle toàn bộ ứng viên đủ điều kiện và top-K chính xác; nearest-M mất relevance trong trường hợp quán xa chất lượng cao đối kháng. Ngưỡng xấp xỉ vẫn OFF; mặc định từ chối khi >5.000 đủ điều kiện. Tỷ lệ từ chối vì truy vấn rộng báo riêng lỗi ngoài dự kiến.

Với từng query: EXPLAIN(ANALYZE,BUFFERS,FORMAT JSON), thời gian lập kế hoạch/thực thi, kiểu scan, hàng ước tính so với thực, hàng bị lọc/trả/số loop, shared/local hit/read, temp spill, sort, kích thước chỉ mục/bảng, CPU DB/chờ pool/khóa/deadlock. Ít nhất 5 lần lặp cho mỗi phân phối/bán kính (100 m, 1 km, 3 km, 5 km, 10 km), 3 lượt chạy độc lập; báo median/khoảng và từng lượt. ANALYZE sau nạp. Seqscan có thể tối ưu khi độ chọn lọc thấp; không tắt seqscan làm tối ưu production. Trước/sau dùng cùng SQL/dataset, chỉ đổi một yếu tố. Kiểm tra prepared plan có tham số trên đầu vào chọn lọc và rộng.

## Mô hình tải API

Giả thuyết sản phẩm ban đầu, chưa quan sát lưu lượng thật: 50% search owned, 15% Details owned, 10% đọc preferences, 10% đọc favorites, 5% ghi preferences/favorites, 4% login, 3% refresh, 2% search/details Google stub, 1% operator tạo/poll import. Đăng ký dùng fixture setup có giới hạn và test lạm dụng riêng, không tạo vô hạn user mới trong từng vòng. Đo thông lượng nhập job riêng, vì độ trễ HTTP 202 không phải độ trễ xử lý. Dùng nhiều user/phiên/cursor; profile user nóng riêng cố ý tuần tự hóa một tài khoản. Đủ vị trí/bộ lọc tìm kiếm khác nhau để không biến một query nóng thành đại diện sản phẩm.

Mô hình mở k6 constant-arrival-rate đo RPS được gửi và `dropped_iterations`; vòng lặp VU đóng đo phiên đồng thời, không hứa RPS. Ghi tỷ lệ request thực tế, pacing/think time, số mẫu từng endpoint, kiểm tra response và phân loại lỗi. Đặt maxVUs theo độ trễ/khoảng đệm; bộ tạo tải bão hòa làm kết luận capacity server không hợp lệ. Không giấu lượt drop hoặc lỗi bị loại. Workload nhà cung cấp dùng WireMock trễ xác định 100 ms cùng tail/lỗi tiêm vào; môi trường tải không dùng key thật.

| Tình huống | Lịch / quan sát | Quyết định |
|---|---|---|
| Smoke | 1 RPS, 2 phút, mọi operation | Kiểm tra chức năng trước khi tăng tải |
| Baseline | 5 RPS, 5 phút sau warmup 2 phút | Ngân sách từng operation và sàn tài nguyên |
| Trung bình | 50 RPS, 15 phút sau warmup 5 phút, 3 lần | Môi trường nghiệm thu tạm thời |
| Stress | 25/50/75/100 RPS, mỗi mức 5 phút | Tìm điểm vi phạm SLO/bão hòa đầu tiên, không tự nhận 100 RPS |
| Spike | 10→100 RPS trong 30 giây→10 trong 5 phút | Admission và khôi phục có ngưỡng |
| Soak | 25 RPS, 2 giờ sau warmup | Tăng heap/connection/queue/key và trôi GC |
| Điểm gãy | Tăng từng 25 RPS tới guardrail | Dừng khi lỗi ngoài dự kiến>10% trong 1 phút, CPU>95% trong 2 phút, đĩa trống<15% hoặc nguy cơ OOM |
| Hỗn hợp nhiều ghi | 30% mutation preference/favorite ở 25 RPS | Tác động khóa/pool/ghi DB |
| User nóng / tranh chấp | Đồng bộ refresh/logout/delete/favorites/ETag | Kiểm bất biến, không chỉ thông lượng |
| Key nóng / cache stampede | 100 client cùng miss một Details bất biến | Số loader có ngưỡng, độ trễ và khuếch đại DB |
| Điểm nóng địa lý | Vùng dày/truy vấn text lệch tại 50 RPS | Tỷ lệ từ chối rộng, planner và RAM |
| Bão timeout provider | Stub 100% trễ 2,5 giây/429/5xx trong 2 phút, có traffic owned | Cô lập và không tự retry cuộc gọi trả phí |
| Worker nền | Artifact 10k/50k, worker 1/2/4, đồng thời đọc 25 RPS | Hàng/giây, ảnh hưởng API, tuổi job, khôi phục |
| Nhiều instance | 2 API ở tổng 50 RPS + worker | Rate/budget/session/cache dùng chung, không tự nhận gấp đôi capacity |
| Khôi phục | Kill API/worker; ngắt Redis/DB; restore | Bất biến và thời gian hồi phục trước phase sau |

## Metric và nghiệm thu tạm thời

Ứng dụng: thông lượng gửi/chấp nhận/hoàn tất, p50/p95/p99/max theo operation, timeout/từ chối/inflight; tách 400/401/409/412/422/429 dự kiến khỏi 5xx ngoài dự kiến. JVM: heap/nonheap/RSS/CPU/GC pause/thread. DB: độ trễ query/giao dịch, connection active/idle, chờ pool/khóa/deadlock, buffer/IO/temp. Redis: hit/miss, độ trễ lệnh/RAM/eviction/expiry/từ chối. Job: hàng/giây, tổng thời gian, độ sâu/tuổi queue, retry/lỗi/khôi phục lease. Google stub: lần thử/method/SKU-profile, độ trễ/lỗi/circuit; chi phí trả phí thật chỉ từ smoke/tài khoản được phép riêng.

| Mục tiêu | Điều kiện chính xác | Tiêu chí đạt ban đầu, chưa đạt thực tế |
|---|---|---|
| Search owned | B1, 100k, hỗn hợp 50 RPS, ≤5000 đủ điều kiện, 3×15 phút | p95≤300 ms, p99≤750 ms, lỗi bất ngờ<1%, không dropped iteration |
| Search Google stub | B1, upstream cố định 100 ms, cùng hỗn hợp | p95≤500 ms; không hứa độ trễ Google thật |
| Cache Details | 100k, Details 20 RPS, 80% từ 100 địa điểm nóng, 10 phút, 3 lượt sau warmup | hit≥75%, giảm≥50% query dựng chi tiết; p95 không tệ hơn>10%; không rò nguồn/phiên bản |
| Import | B1, NDJSON 50k hàng hợp lệ, worker2, đồng thời hỗn hợp owned 25 RPS | ≥100 hàng nhận/giây, job<10 phút, search p95≤450 ms; nếu không thì điều tra trước khi tuyên bố |
| Tuổi queue | ≤10 lần nhập 50k ở thông lượng đo≥100 hàng/giây, không thêm job mới, worker2 | Job chờ cũ nhất<90 phút; ngưỡng cảnh báo thấp hơn, không tăng vô hạn ở tải gửi |
| Phục hồi crash | Capacity pending, lease30 giây, heartbeat10 giây, poll1 giây | Claim lại job bị crash đủ điều kiện≤45 giây sau mất; không công bố một phần/đếm trùng |
| Phục hồi phụ thuộc | Tiêm outage 2 phút rồi khôi phục, B1 25 RPS | Lỗi có ngưỡng và về ổn định≤60 giây; không bão cuộc gọi ra |
| Dữ liệu/bảo mật | Mọi tình huống | 0 vi phạm bán kính/auth/quyền sở hữu/nguyên tử/giấy phép |

Chỉ loại warmup khi đã khai trước, vẫn báo biểu đồ giai đoạn đó. Dùng khoảng tin cậy/bootstrap cho so sánh lần chạy độc lập khi mẫu đủ, không giả mọi request là độc lập thống kê. Không đạt mục tiêu phải có chẩn đoán đo được và sửa mục tiêu có ngày, không âm thầm đổi ngưỡng rồi báo đạt. Có thể giữ cache OFF nếu không có lợi ích đáng kể; limiter vẫn bắt buộc.

## Tiêm lỗi và artifact bằng chứng

Tiêm Google trễ/429/5xx/ngắt, Redis timeout/restart/OOM, PostgreSQL cạn pool/tranh chấp hàng/ngắt DB, job trùng/bị claim lại, kill worker trước/sau checkpoint/công bố, API restart và spike lưu lượng. Quan sát deadline, trả permit, backpressure, bất biến DB và khôi phục. Test broker/outbox là N/A khi không chọn, không phải PASS.

Thư mục bằng chứng dự kiến `evidence/<commit>/<scenario>/`: JSON môi trường, manifest dataset, script k6 + tóm tắt/chuỗi thời gian thô, EXPLAIN JSON, dashboard/export, log lệnh, lỗi, so sánh trước/sau và giới hạn. Không tạo báo cáo rỗng đánh dấu đạt. [Kế hoạch tình huống](performance-case-studies.md) có bốn nghiên cứu tối ưu và sáu câu chuyện phỏng vấn.
