# ADR-013: Job nhập liệu bền vững bằng PostgreSQL; hoãn broker và outbox

> Amendment **Approved by Owner ngày 06-12-2026** (06-12-2026): admission advisory lock nguyên tử cho giới hạn 100 job non-terminal, lifecycle cleanup/version/artifact và taxonomy seed bất biến được mô tả tại [LLD-14](../lld/14-ingestion-jobs.md), [LLD-08](../lld/08-database-design.md) và [ma trận retention](../../data/data-and-privacy.md). Bản Accepted 04-12-2026 bên dưới giữ nguyên hiệu lực lịch sử; amendment mới đã được chủ dự án chấp thuận.

- Trạng thái: **Accepted** — chủ dự án chấp thuận ngày 04-12-2026; đề xuất lập ngày 01-12-2026.
- Liên hệ: thay việc hoãn công việc nền ở ADR-006 cho thiết kế v1; vẫn giữ search đồng bộ và không retry Google.

## 1. Bối cảnh
Nhập liệu cần xác minh và nạp snapshot được cấp quyền lâu hơn deadline một request, đồng thời sống sót khi API/worker khởi động lại.
## 2. Vấn đề
Async trong bộ nhớ không bảo đảm công việc đã xếp hàng hay khôi phục chunk đã ghi một phần.
## 3. Yếu tố quyết định
Tính bền vững, idempotency, retry có giới hạn, vận hành vừa sức và khả năng hiển thị nguyên tử.
## 4. Phương án đã xét
CompletableFuture, virtual thread, @Async, Spring event, Modulith registry, hàng đợi DB, outbox, RabbitMQ, Kafka.
## 5. So sánh
| Phương án | Bền vững/giao nhận/thứ tự | Retry/backpressure/khôi phục | Chi phí vận hành |
|---|---|---|---|
| Future/virtual thread/@Async | Chỉ chạy song song trong process; mất khi crash | Cần executor có ngưỡng; không có sổ sau restart | Thấp, không phù hợp làm hàng đợi bền vững |
| Spring application event | Tham gia giao dịch đồng bộ hoặc best effort | Ngữ nghĩa lỗi listener; tự nó không khôi phục bền vững | Thấp |
| Modulith publication registry | Công bố trong giao dịch bền vững; vẫn phải xử lý trùng | Có trạng thái/gửi lại; vẫn cần tiến độ riêng | Vừa; tốt cho event nội bộ, không chọn cho state machine nhập liệu |
| Job PostgreSQL | Hàng đã commit, lần thử ít nhất một lần; tuần tự theo dataset | SKIP LOCKED, lease/fencing/checkpoint, worker pool có ngưỡng | Dùng DB có sẵn; tốn polling/lock/vacuum |
| Transactional outbox | Ý định công bố bền vững, có thể giao trùng | Poller, consumer idempotent và poison handling | Hữu ích khi phải công bố ra ngoài |
| RabbitMQ | Queue bền vững với confirm/ack; có thể giao lại | Prefetch/retry/DLQ có ngưỡng; thứ tự thay đổi khi giao lại | Thêm service và bài toán nhất quán DB–broker |
| Kafka | Log partition có thứ tự/replica/replay; tác dụng phụ vẫn cần dedupe | Quản lý partition, lag, schema, lưu giữ | Tốn nhất cho một workflow consumer |
## 6. Quyết định
Chọn `import_jobs` PostgreSQL với lease và fencing. Xử lý đầu vào bất biến thành từng chunk vào phiên bản dataset chưa công bố; kích hoạt phiên bản đó và đánh dấu job COMPLETED trong cùng giao dịch DB. Lỗi tạm thời retry theo exponential backoff/jitter có giới hạn. Chưa thêm broker, outbox hay bảng `processed_events`.
## 7. Lý do
Lệnh bền vững nằm cùng DB với dữ liệu. Chưa có tác dụng phụ bắt buộc vượt ranh giới DB: key cache bất biến, metadata quyết định phiên bản. Chỉ thêm outbox để vô hiệu hóa cache theo phiên bản sẽ tạo thêm cơ chế khôi phục không cần thiết.
## 8. Hệ quả
API chỉ cho operator tạo/xem/thử lại job, dùng 202, idempotency và tiến độ an toàn. Worker có thể là một vai trò của cùng artifact. Lần thử trùng có thể xảy ra; không tuyên bố exactly-once.
## 9. Đánh đổi
Polling hàng đợi dùng chung tài nguyên DB với search. Snapshot toàn phần tốn đĩa và trì hoãn công bố. Thông lượng bị DB giới hạn; process worker riêng chỉ cô lập CPU/heap. Hoãn hủy job thay vì cung cấp cách hủy dở dang thiếu an toàn.
## 10. Lưu ý triển khai
[LLD nhập liệu](../lld/14-ingestion-jobs.md) quy định state machine, phân quyền, file có ngưỡng, fencing, checkpoint và công bố. Nếu xuất hiện sự kiện ra ngoài, thêm outbox trong cùng giao dịch (event/aggregate/type/version/payload/time/status/attempt/next-retry), publisher có lease và consumer dedupe nguyên tử cùng tác dụng phụ. Việc gửi trước khi đánh dấu có thể tạo bản trùng nên phải vô hại; poison row chuyển xử lý thủ công sau số lần thử giới hạn. Không dual-write DB và broker khi chưa có cơ chế khôi phục.
## 11. Tiêu chí kiểm chứng
T-JOB-01..04: PENDING sống khi không có worker, hai claimer, lease hết hạn/worker cũ, crash sau chunk và trước công bố, DB outage/restart, retry job lỗi và xung đột idempotency. Trạng thái DB cuối quyết định đạt, không phải số lần gọi mock.
## 12. Điều kiện xét lại
Consumer độc lập cần giao nhận/replay; polling queue làm giảm OLTP đo được sau khi cô lập/tối ưu; hoặc lượng job vượt môi trường benchmark. Chọn RabbitMQ cho phân phối việc hay Kafka cho luồng event có thể replay chỉ khi có workload tương ứng; không cài cả hai mặc định.
