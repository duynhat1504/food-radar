# LLD 10 — Ranh giới độ tin cậy và quan sát hệ thống

Trạng thái: **Accepted v1** ngày 04-12-2026, ADR-012/013/014. Trách nhiệm: giới hạn tác động của lỗi và giúp chẩn đoán được. Các interface kỹ thuật gồm Deadline, RateLimiter, RequestContext và telemetry; ánh xạ lỗi theo nguồn nằm ở application/API. Không bọc mọi use case trong một decorator retry chung.

## Cấu hình tài nguyên và deadline

| Tài nguyên | Giới hạn ban đầu | Khi lỗi |
|---|---|---|
| HTTP search/details | Toàn request 4 giây | Timeout/lỗi capacity có kiểu; không giả thành 200 rỗng |
| Google | Kết nối 500 ms/đọc 2 giây/toàn adapter 3 giây; pool 20/semaphore 20/không xếp hàng | Một lần thử; circuit/bulkhead 503, timeout 504 |
| PostgreSQL | Search 750 ms; mutation 2 giây; chờ khóa 250 ms | Rollback trước 503; không trả thành công khi commit chưa rõ |
| Hikari | API 10 mỗi instance, worker 4; DB tối đa 60 gồm dự phòng vận hành | Lấy connection tối đa 1 giây, sau đó 503; đo thời gian chờ |
| Redis | Lệnh 50 ms, pool có ngưỡng | Từ chối/fallback theo từng use case trong LLD-13 |
| Worker | 2 job đang chạy, chunk 250, lease 30 giây/heartbeat 10 giây, tối đa 5 lần thử | Retry có giới hạn, checkpoint và fencing |
| Tắt ứng dụng | Ngừng admission/claim, đợi tối đa 20 giây | Lease khôi phục job còn lại; liveness process không phụ thuộc sức khỏe bên ngoài |

Không giữ giao dịch khi chờ Google/Redis hoặc hash mật khẩu. Không retry search; retry job nội bộ cần checkpoint/lease idempotent. Circuit breaker chỉ tác động Google, không làm ngắt mọi module. PostgreSQL lỗi chặn thao tác cần nguồn có thẩm quyền; lỗi cache/Google tùy chọn không được cản xóa tài khoản. Semaphore fallback owned ngăn Redis outage làm cạn pool DB. Đo chi phí kiểm tra phiên trong DB, không thay bằng cache thu hồi cũ.

```mermaid
sequenceDiagram
    participant A as API
    participant B as Bulkhead/breaker
    participant G as Google stub/provider
    A->>B: request đã admission, có deadline
    alt đầy hoặc circuit mở
        B-->>A: 503 PROVIDER_BUSY
    else được phép
        B->>G: một lần thử
        G-->>B: phản hồi hoặc timeout
        B-->>A: kết quả có kiểu, trả permit
    end
```

Log JSON có cấu trúc với requestId, operationId, kết quả, thời gian và nhãn nguồn/strategy/config hữu hạn. JobId chỉ có thể là khóa đối chiếu log đã che và có thời hạn, không phải nhãn metric. Không ghi email/userId/query thô/GPS chính xác/token/key/payload provider vào log/trace/baggage. Endpoint Actuator riêng tư; chỉ trả health tối thiểu công khai, metric/admin yêu cầu mạng riêng và xác thực. Không tin trace/request ID do client gửi để chèn trường log. [Kế hoạch quan sát](../../operations/observability-plan.md) có tám dashboard và ngưỡng hành động.

Liveness phản ánh khả năng điều khiển process, không gọi Google/Redis/DB. Readiness API cần DB/schema/config và trạng thái khả năng nguồn; Google tùy chọn không tham gia. Redis outage báo degraded nhưng quyết định admission theo từng endpoint. Readiness worker cần DB/artifact; lúc tắt hoàn tất chunk hoặc để lease hết hạn. Redis không che lỗi DB/node.

T-RELIABLE-01 tạo bão Google 429/5xx/trễ/ngắt kết nối trong khi request owned/auth chạy đồng thời; permit/pool trở về giới hạn. T-REDIS-03 kiểm tra outage/stampede, T-JOB-02/03 kiểm tra crash, T-OPS-01 restart/restore, T-OBS-01 kiểm toán log/span/metric. Đo p95, lỗi và khôi phục theo workload; [benchmark](../../engineering/performance-benchmark-plan.md) nêu nghiệm thu/tiêm lỗi. Chưa có bằng chứng runtime thì chưa tuyên bố khả năng chịu lỗi.
