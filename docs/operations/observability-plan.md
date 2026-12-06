# Kế hoạch quan sát hệ thống

Trạng thái: **Accepted** cho kế hoạch ngày 04-12-2026, ADR-014; bắt đầu từ P1, mở rộng cùng chức năng và hoàn tất ở P9. Mục tiêu là quan sát quyết định/lỗi mà không thu lịch sử tìm kiếm nhạy cảm. Interface gồm timer/counter Micrometer, logger có cấu trúc và OTel span lấy mẫu tùy chọn; kho metric không chứa sự thật nghiệp vụ.

## Tín hiệu và dashboard

| Dashboard | Tín hiệu / chiều dữ liệu hữu hạn | Câu hỏi cần trả lời |
|---|---|---|
| Ứng dụng | Tốc độ, bucket độ trễ/p50/p95/p99/max, inflight, lỗi theo operationId/nhóm status | Use case nào chậm hoặc lỗi? |
| JVM | CPU/RSS/heap/nonheap, GC pause, số thread | Áp lực cấp phát/GC/thread? |
| PostgreSQL | Thời gian truy vấn/chờ pool, connection, giao dịch/khóa/deadlock, buffer/read/temp/disk | Nghẽn ở query, khóa hay pool? |
| Redis | Hit/miss, độ trễ lệnh, RAM/eviction/expiry/reset, từ chối limiter theo scope | Cache có ích hay admission đang lỗi? |
| Discovery/recommendation | Bucket số ứng viên, tràn/rỗng, thời gian ranking theo strategy/nguồn | Ngưỡng truy hồi hay thuật toán tốn thời gian? |
| Provider | Số lần thử/timeout/quota/circuit/bulkhead theo method và SKU profile đã duyệt | Lỗi provider hay hệ thống nội bộ? |
| Job | Số job/tuổi job cũ nhất, trạng thái, thời gian chunk, hàng/giây, retry/lease hết hạn | Công việc đang khôi phục hay bị kẹt? |
| Bảo mật/giới hạn | Auth thất bại/replay/CSRF/từ chối vai trò/giới hạn theo endpoint/scope | Lạm dụng hay client lỗi? |

Chỉ cho phép nhãn: operationId, statusClass, sourceMode, strategy (3), jobState (5), failureCode có ngưỡng, providerMethod/SKU profile, vai trò instance; nhãn phiên bản chỉ cho tập phiên bản đang hoạt động hữu hạn. Không dùng requestId/jobId/userId/PlaceID/query/GPS/email/token hay thông điệp exception làm nhãn. Exemplar trace ID chỉ qua instrumentation kiểm soát, không tạo nhãn cardinality cao. Endpoint metric riêng tư có xác thực/hạn chế mạng; health bỏ chi tiết nhạy cảm.

Log gồm timestamp, level, requestId tương quan được tạo, operation, phase, outcome và duration; jobId riêng tư dùng khi xử lý sự cố nếu cần và giữ 7 ngày. Không ghi body thô, tọa độ chính xác, query, email, token/cookie/key hoặc JSON provider kể cả trong exception HTTP debug. OTel span nối HTTP→admission nguồn→DB/ranking/provider và claim→chunk→publish; allowlist baggage loại đầu vào người dùng. Job chỉ lưu request ID an toàn có thời hạn nếu triển khai; MDC cục bộ process được xóa trong finally và truyền tường minh, không để lộ SecurityContext cho worker. Lấy mẫu ban đầu 10%, hạn chế lấy mẫu lỗi để tránh ngập khi outage; mỗi sự kiện log tối đa 4 KiB.

## Cảnh báo và xử lý

| Điều kiện / thời lượng | Mức độ | Cách xử lý |
|---|---|---|
| Search p95>300 ms ở tải gần B1 đã chấp nhận trong 10 phút | Cảnh báo | Xem phân phối ứng viên/kế hoạch DB/pool và so benchmark |
| 5xx ngoài dự kiến >5% trong 5 phút, ít nhất 100 request | Nghiêm trọng | Xem phụ thuộc, giảm admission; không trả kết quả giả lập thay thế |
| Pool DB >90% và p95 chờ >100 ms trong 5 phút | Cảnh báo | Xem giao dịch dài/khóa; hạn chế worker |
| Redis RAM >80% trong 10 phút hoặc lỗi ghi limiter >0 trong 1 phút | Nghiêm trọng với limiter | Xác nhận fail-closed, key/TTL, khôi phục capacity; không bật chế độ không giới hạn toàn cục |
| Job đủ điều kiện cũ nhất >15 phút trong 5 phút | Cảnh báo | Xem worker/lease/nguồn/artifact; không tùy tiện reset checkpoint |
| Số job lỗi tăng hoặc lease cũ lặp 3 lần | Cảnh báo | Xem mã lỗi an toàn, sửa rồi chủ dự án retry có giới hạn |
| Reservation provider bền vững ≥80% cap ngày | Cảnh báo | Dự báo dùng, tắt profile trường tốn phí; chủ dự án duyệt cap mới |
| Số lần thử > số search được admission trong 1 phút | Nghiêm trọng | Tắt provider và tìm retry ẩn |
| Replay refresh >10 lần/phút trong 5 phút | Cảnh báo | Kiểm tra tranh chấp client/lạm dụng qua log đã che; không tắt cơ chế thu hồi |
| Thiếu backup >26 giờ hoặc lần diễn tập restore cuối >30 ngày | Nghiêm trọng nếu public | Dừng phát hành, sửa backup và thử restore |

Các ngưỡng là tạm thời và đặt theo môi trường; cảnh báo job 15 phút đến trước mục tiêu hoàn tất batch 90 phút. Chủ dự án tự trực môi trường portfolio, không cam kết SLA 24/7. Mỗi cảnh báo nối runbook và có fixture test; công việc này chưa cấu hình thông báo ra ngoài.

## Lỗi, cấu hình và nghiệm thu

Exporter telemetry lỗi không được chặn giao dịch nghiệp vụ; queue có ngưỡng/bộ đếm drop, không có buffer log vô hạn. Scrape mỗi 15 giây, ban đầu giữ 7 ngày trên đĩa có ngưỡng; bản xuất bằng chứng riêng đã khử nhạy cảm. T-OBS-01 thu log/span/metric cho thành công và lỗi tiêm vào, kiểm tra allowlist trường/cardinality và tương quan qua worker. Kích hoạt cảnh báo thử và quan sát khôi phục. Đo instrumentation bật/tắt nếu chi phí đáng kể. Chưa tuyên bố dashboard hay cảnh báo đã triển khai.
