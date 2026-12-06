# LLD 13 — Giới hạn yêu cầu bằng Redis và tính nhất quán cache

Cache projection phụ thuộc category/ranking phải có datasetVersion, taxonomyVersion và configurationVersion trong key; loader kiểm tra nguồn còn quyền, version còn phục vụ và taxonomy/config tương thích trước khi trả. TTL không thay thế revocation. Taxonomy v1 seed bất biến là đề xuất đã được chủ dự án phê duyệt ngày 06-12-2026; test dự kiến tạo mismatch và cache fill cũ sau retirement.

Trạng thái: **Accepted v1** ngày 04-12-2026, ADR-012. Trách nhiệm: admission phân tán và tăng tốc có thể bỏ, không nắm phiên, quyền nguồn hay ngân sách có thẩm quyền. Interface: `RateLimiter.consume(scope,subject,cost)->Allowed|Denied(retryAfter)|Unavailable`; `OwnedDetailCache.get/put(versionedKey,projection)`. Lớp nội bộ: TokenBucketScript, SubjectKeyFactory, DetailCacheLoader, BoundedFallback, ProviderBudgetAdmission (thuộc discovery và dùng bảng DB của discovery).

## Thuật toán giới hạn, key và tính nguyên tử

Token bucket có dung lượng B, tốc độ nạp r token/giây, mỗi lần tốn 1. Lưu `tokens,last_ms` trong một hash key; script lấy Redis TIME, đặt `now=max(now,last_ms)` để không nạp ngược thời gian, tính `tokens=min(B,tokens+(now-last_ms)*r/1000)`, chỉ tiêu thụ khi đủ, rồi ghi trạng thái và PEXPIRE. Khi từ chối, trả `ceil((1-tokens)/r)` giây; HTTP Retry-After tối thiểu 1. Bucket mới cho client thông thường đầy; bucket tốc độ nhà cung cấp khi thiếu trạng thái bắt đầu rỗng rồi nạp dần, tránh burst sau restart. TTL≥ceil(B/r)+60 giây, gia hạn mỗi thao tác; số học/đầu vào có giới hạn, mỗi script O(1). Mọi lời gọi dùng cùng SHA script; NOSCRIPT thì nạp và thử lại script (không phải thêm cuộc gọi provider). Script chỉ đụng một bucket; chạy trên Redis là nguyên tử nhưng không bền vững qua reset/failover.

Key `fr:<env>:rl:v1:<scope>:<hmac-subject>`; dùng HMAC cho IP/email/user với secret server có xoay, không dùng email/token/GPS thô. IP khách lấy từ socket, trừ khi peer trực tiếp nằm trong allowlist CIDR proxy; proxy phải ghi đè chuỗi forwarded. Từ chối header sai, không tin X-Forwarded-For do client tự gửi. Bucket auth theo tài khoản dùng HMAC email chuẩn hóa cộng bucket IP để giảm nhồi credential; phản hồi lỗi an toàn. Định danh HMAC vẫn là dữ liệu giả danh có nghĩa vụ lưu giữ.

| Scope | Đề xuất ban đầu | Khi admission/lỗi |
|---|---|---|
| Register/login | IP B10,r=1/6 giây và tài khoản B5,r=1/60 giây; cả hai phải đạt | Redis lỗi thì đóng 503 LIMITER_UNAVAILABLE; semaphore hash mật khẩu có ngưỡng 4 |
| Refresh | User/family B10,r=1/giây cộng giới hạn IP | Đóng 503; không tiêu thụ token khi bị từ chối |
| Logout/delete | User B5,r=1/giây | Redis outage dùng bộ giới hạn cục bộ B5,r=1/giây cộng pool DB; không chặn thu hồi chỉ vì Redis |
| Search/details/categories | User B30,r=1/giây; IP khách B20,r=0,5/giây | Lượt đọc owned rẻ dùng fallback cục bộ B10,r=0,2/giây + semaphore instance 10; Google đóng |
| Import/retry | Operator B2,r=1/60 giây, tối đa một job đang chạy/dataset | Đóng 503; queue PENDING/RETRYING tối đa 100 |
| Gọi Google ra ngoài | Bucket toàn cục riêng B5,r=2/giây cho mỗi method profile | Đóng 503; không trả 429 của user, không phải ngân sách tài chính |

Nhiều scope được tiêu thụ tuần tự, scope chặt nhất trước; scope sau từ chối có thể đã tốn token ở scope trước (admission bảo thủ), không hoàn token vì sẽ đua với request khác. Không hứa nguyên tử nhiều key hay giả định Redis Cluster. Đếm scope từ chối riêng. Các tốc độ này là cấu hình ban đầu để test, không phải dự báo lưu lượng.

## Admission chi phí nhà cung cấp bền vững

Limiter Redis theo client/giây tách khỏi quota và billing provider. Một giao dịch PostgreSQL ngắn reserve một cuộc gọi từ cả hai hàng `provider_budgets` ngày/tháng theo SKU profile đã chọn; khóa DAY trước MONTH theo thứ tự cố định, kiểm tra cap, tăng cả hai hoặc rollback. Thiếu hàng/cap/config thì đóng 503. Kỳ là ngày/tháng lịch UTC; kỳ billing và báo cáo provider thật được đối chiếu riêng. Không tự hoàn reservation khi timeout/kết quả chưa rõ hoặc crash sau reserve: dùng thiếu an toàn hơn chi quá mức. Một lần thử mỗi request search/details; người dùng retry tốn reservation mới. Process crash giữa reserve và HTTP mất capacity, không mất ngân sách bền vững. Không dựng lại ngân sách từ Redis hay metric ứng dụng.

Chủ dự án cấu hình cap từ bảng giá SKU có ngày và khoảng đệm thận trọng; bộ đếm giới hạn số cuộc gọi được admission, không bảo đảm tuyệt đối số tiền hóa đơn (thuế/dự án hoặc key khác/giá thay đổi). Chỉ cấp credential cho ứng dụng này, cấm caller ngoài kiểm soát, duy trì quota console provider và kill switch. HTTP nằm ngoài giao dịch DB. Redis restart/eviction không reset reservation bền vững. Test hai instance + worker restart phải xác nhận tổng lần thử ra ngoài được admission≤cap.

## Chiến lược cache và race

Use case được chọn là projection Details của địa điểm owned bất biến, gồm danh mục/giờ/xuất xứ và ghi công. Mọi request đều tra trạng thái nguồn/phiên bản hoạt động có thẩm quyền từ PostgreSQL **trước** cache. Key `fr:<env>:cache:details:v1:<datasetId>:<datasetVersion>:<placeId>`; JSON có schemaVersion, không dùng Java serialization; kích thước≤32 KiB. Chỉ cache trường catalog hợp pháp, không cache nội dung Google, preferences, session hay kết quả phân quyền. Cache synthetic chỉ ở namespace DEMO.

TTL 300 giây cộng jitter đều ±30 giây; phiên bản bất biến. Bản cập nhật công bố chỉ trở thành active **sau** commit DB. Reader đã bắt đầu ở V có thể trả V; cache fill đến muộn ghi V, không ghi đè V+1. Địa điểm không còn trong phiên bản active trả 404; nguồn bị rút/hết hạn trả 503 trước GET. Cách này xử lý race vô hiệu hóa trước commit và điền cache cũ mà không cần thông điệp invalidation tin cậy. Key phiên bản cũ tự hết hạn, xóa chủ động chỉ best effort. Không cache kết quả search/GPS chính xác. Cấu hình ranking nhỏ và bất biến lưu cục bộ; preferences/phiên luôn kiểm tra DB để nhất quán ngay request kế.

Cache miss dùng single-flight trong process và khóa SET NX PX2000 xuyên instance với token chủ sở hữu ngẫu nhiên; chỉ mở khóa bằng Lua compare-and-delete. Request chờ poll tối đa 100 ms rồi fallback DB có ngưỡng hoặc 503; khóa là tối ưu, không phải điều kiện tính đúng. Khi khóa hết hạn, hai reader có thể tải cùng projection bất biến mà không hại. Negative cache tối đa 15 giây chỉ cho địa điểm vắng trong phiên bản bất biến đã được phép, không cache lỗi auth/rút quyền. UUID sai được từ chối trước DB/Redis. Cardinality key và RAM negative key được giới hạn bởi maxmemory cache cùng giới hạn request.

```mermaid
sequenceDiagram
    participant R as Reader
    participant DB as Catalog DB
    participant C as Redis cache
    R->>DB: quyền + phiên bản active V
    R->>C: GET key(V)
    alt cache miss và loader được phép
        R->>C: khóa single-flight có ngưỡng
        R->>DB: dựng projection V bất biến
        R->>C: SET key(V), TTL+jitter
    else Redis timeout
        R->>DB: fallback projection có ngưỡng
    end
    R-->>R: trả dữ liệu của V đã chọn
```

## Cấu hình tài nguyên/lỗi

Ban đầu dùng hai process Redis: limiter 128 MiB/noeviction, cache 256 MiB/allkeys-lfu; giới hạn RAM có chừa allocator/overhead. Một process với nhiều logical DB **không** cô lập eviction policy. AOF cho limiter có thể cải thiện tính liên tục qua restart nhưng không biến token thành sổ chi phí. Timeout lệnh Redis 50 ms, pool/mức song song hữu hạn, không lặp retry trong mỗi HTTP request. Triển khai dùng TLS/ACL/mật khẩu; vai trò cache không đọc secret auth hoặc chạy lệnh admin tùy ý. Platform không mở Redis công khai.

Kết nối cache lỗi/timeout/restart/eviction → miss + fallback có ngưỡng. Limiter OOM/noeviction không ghi được → chính sách unavailable, không admission vô hạn. Theo dõi RAM/eviction/độ trễ lệnh/reset, lấy mẫu cardinality key nội bộ (không dùng key user làm nhãn metric). Chống stampede key nóng giúp tránh bão DB nhưng cần benchmark; jitter và semaphore fallback giảm cache avalanche. Dữ liệu cũ bất ngờ là lỗi phiên bản mutable và chặn phát hành.

## Test và nghiệm thu

T-REDIS-01: hit/miss/TTL/jitter/negative key, buộc thứ tự hai reader và mutator, fill cũ không làm bẩn phiên bản mới, rút quyền nguồn chặn nội dung cache. T-REDIS-02: hai API instance gửi request đồng bộ, tổng tiêu thụ≤B+r×t, Retry-After hợp lệ, chặn thời gian lùi, NOSCRIPT reset, từ chối giả IP. T-REDIS-03: stampede/key nóng/cạn RAM/restart, song song fallback DB có ngưỡng. T-REDIS-04: ACL/cô lập user/nguồn, không giá trị Google/riêng tư. T-COST-01: cap ngày/tháng đồng thời và Redis flush không vượt reservation. Dùng Redis Testcontainers và instance ứng dụng thật, hook đồng hồ/script có kiểm soát thay sleep. [Benchmark](../../engineering/performance-benchmark-plan.md) so join/CPU/độ trễ/RAM DB khi cache OFF/ON; không mặc định cache có lợi.
