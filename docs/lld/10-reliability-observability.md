# FoodRadar — LLD 10: Độ tin cậy và khả năng quan sát

> **Trạng thái:** Được chủ dự án chấp thuận · Giai đoạn 1E · Theo [SRS](../product-requirements.md), [ADR-006](../adr/0006-sync-and-async-processing.md), [ADR-007](../adr/0007-redis-caching.md).

## 1. Deadline và giới hạn tài nguyên

Luồng Search đồng bộ. Đề xuất cấu hình khởi đầu để kiểm thử: connect Google 500 ms, đọc/phản hồi 2 s, deadline adapter Search 3 s, tổng request Search 4 s; Details có deadline riêng 4 s. Giá trị phải đo lại với provider thực, ghi trong config có giới hạn và không được coi là SLO cam kết. Tổng deadline bao gồm xếp hàng tại bulkhead, gọi ngoài và serialize; timeout bên trong phải ngắn hơn deadline bên ngoài. Hủy cuộc gọi khi client ngắt nếu HTTP client hỗ trợ; không giữ transaction DB khi đợi Google.

HTTP connection pool, số outbound đồng thời và hàng chờ phải hữu hạn; khi hết chỗ, từ chối nhanh theo mã lỗi dịch vụ đã duyệt, không tạo thread vô hạn. Mỗi user Search tối đa một outbound Google Search attempt kể cả 5xx/timeout; tắt automatic retry ở client, proxy và interceptor. Không phân trang Google Search MVP. Rate limit FoodRadar theo guest IP/user ở biên → 429 `CLIENT_RATE_LIMITED`; quota Google → 503, không trộn. Có budget/feature flag để tắt Google trước khi phát sinh chi phí khi cấu hình/hạn mức không đạt. Details là thao tác riêng có ngân sách riêng.

Không dùng Redis, Kafka/RabbitMQ hoặc `@Async` cho luồng Search. Owned query dùng DB statement timeout ngắn hơn deadline tổng; khi chưa có nguồn hợp pháp, trả 503 sớm. Khi provider lỗi, không fallback sang dữ liệu synthetic hoặc tự biến lỗi thành 200 rỗng. 200 rỗng chỉ có nghĩa truy xuất thành công nhưng không có ứng viên.

## 2. Transaction và lỗi

HTTP gọi Google không nằm trong `@Transactional`. Các thao tác ghi user dùng giao dịch PostgreSQL ngắn, thứ tự khóa `users → refresh_sessions → preferences/favorites` theo [08-database-design.md](08-database-design.md). Xóa tài khoản rollback toàn bộ khi một bước thất bại; 204 chỉ sau commit. Refresh rotation/replay và duplicate favorite có kiểm thử race. Không retry tự động transaction có side effect khi chưa chứng minh idempotency. Mapping status/code tập trung ở [09-api-error-contracts.md](09-api-error-contracts.md).

## 3. Log và metric

Mỗi request có `requestId` UUID; log cấu trúc gồm thời điểm, operationId, sourceMode/retrievalMode, trạng thái, thời gian, mã lỗi, số outbound call, phiên bản scoring và cờ feature gate. Không ghi tọa độ GPS chính xác, query thô nếu có thể chứa PII, email, password, access/refresh/CSRF token, API key, Place payload, Google response hoặc Place ID làm metric label. Log server về SQLSTATE/constraint chỉ trong kênh nội bộ đã che dữ liệu. Metrics có cardinality hữu hạn: request count, p50/p95/p99 latency theo endpoint/source, provider method/SKU profile/call count, timeout/quota/5xx, empty result rate, DB pool wait và refresh replay count. Tách stub vs live trong dashboard để không đánh đồng.

Trace span chỉ chứa tên operation, requestId và trạng thái; không thêm GPS vào baggage/URL. Redaction test bắt log ở cả happy path, exception và HTTP client debug mode; tắt wire logging payload production. Log retention, backup retention và quyền truy cập phải được chốt trong chính sách dữ liệu trước public release.

## 4. Báo động và vận hành

Alert khi quota/budget gần ngưỡng, Google 503/504 tăng, outbound count >1/search, DB pool cạn, refresh replay tăng bất thường. Google billing alert chỉ cảnh báo, không phải hard cap; cần quota backend và feature kill switch. Mỗi deploy ghi phiên bản schema Flyway, API và scoreVersion; không đưa secret vào health endpoint. Health/readiness phân biệt ứng dụng/DB và provider tùy chọn, để Google lỗi không khiến quy trình xóa tài khoản bị báo sai.

## 5. Nghiệm thu

WireMock lỗi chậm/5xx/quota chứng minh deadline, một call và mã lỗi; load test với stub ở 10/50/100 RPS ghi CPU, memory, pool wait, p95 và error rate. NFR thử nghiệm từ SRS là p95 nội bộ <300 ms ở 50 RPS với stub, chưa đạt cho đến khi có báo cáo cấu hình máy và kết quả chạy. Audit log không có secret/GPS/raw payload; live provider latency/billing đo riêng sau khi được phép. Public release còn cần attribution, Privacy/Terms, giấy phép và bằng chứng test thực tế.
