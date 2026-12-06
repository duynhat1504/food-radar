# Đặc tả yêu cầu FoodRadar (SRS v1)

**Rà soát 06-12-2026, đề xuất đã được chủ dự án phê duyệt ngày 06-12-2026:** `atTime` là thời điểm dự định đến (mặc định requestTime server) để xét lịch mở cửa trên snapshot hiện hành, không phải truy vấn lịch sử; quyền nguồn/active version/độ mới rating và giá xét tại requestTime. Phản hồi owned thêm taxonomyVersion để xác định seed bất biến đã dùng. Giới hạn 100 job nhập là tổng PENDING/RUNNING/RETRYING trên toàn hệ thống và phải được admission nguyên tử cả khi retry FAILED. Chi tiết trong [báo cáo cuối](../architecture/final-design-review.md); baseline Accepted 04-12-2026 giữ ngày chấp thuận cũ.

Trạng thái: **Accepted v1**, chủ dự án chấp thuận bản thiết kế lại ngày 04-12-2026; bản sửa lập ngày 01-12-2026. Bản thiết kế v1 trước khi sửa lưu trong Git tại `fad7a73`; ADR-010..015 đã được chấp thuận cho cùng v1. [OpenAPI](../openapi.yaml) là nguồn chuẩn cho cấu trúc HTTP; [ma trận truy vết](requirements-traceability-matrix.md) nối yêu cầu với thiết kế, task, test và bằng chứng. Chưa có mã ứng dụng v1.

## Sản phẩm, vai trò và phạm vi

Giúp người dùng tìm địa điểm ăn uống phù hợp vị trí, ý định và các điều kiện đã xác minh. TP.HCM là khu vực đánh giá ban đầu, không phải cam kết độ bao phủ. Chức năng lõi gồm tìm kiếm catalog, xem chi tiết, tùy chọn, yêu thích và xóa dữ liệu cá nhân. Phạm vi portfolio bổ sung Redis, nhập liệu bền vững, kiểm thử không gian/SQL/tranh chấp/lỗi và các nghiên cứu tối ưu có số đo. Phát hành công khai còn cần dữ liệu thật hợp pháp, ghi công, riêng tư và các cổng vận hành. Xếp hạng bằng học máy, đánh giá người dùng, đặt món/chỗ, thông báo, mã hóa địa chỉ và phân tích hành vi chỉ là khả năng tương lai có điều kiện.

Khách chọn nguồn/dataset và nhập tọa độ thủ công hoặc dùng GPS tùy chọn. Người dùng đã đăng nhập quản lý tùy chọn, yêu thích và tài khoản. Operator chỉ nhập artifact đã được chấp thuận, xem và thử lại job của mình. Chủ dự án phê duyệt quyền nguồn, ngân sách và phát hành. Vai trò operator được xác nhận từ DB, không nhận từ trường đăng ký hoặc chỉ tin JWT.

Luồng chính: khách tìm trên catalog đã chọn và nhận top-K/độ bao phủ được mô tả trung thực; người dùng chủ động dùng tùy chọn đã lưu và xem lý do/tín hiệu thiếu; người dùng lưu tham chiếu rồi mở chi tiết riêng; operator gửi artifact bất biến, theo dõi tiến độ, nhận bản công bố hoàn chỉnh hoặc lỗi kết thúc; người dùng xóa các hàng cá nhân và phiên bị vô hiệu sau commit.

## Yêu cầu

| ID | Loại / ưu tiên | Yêu cầu | Nghiệm thu đo được |
|---|---|---|---|
| FR-SOURCE-01 | Lõi P0 | Chọn rõ GOOGLE_DISCOVERY / OWNED_DATA / SYNTHETIC | Sai cấu trúc 400, không tương thích 422 trước khi gọi ra ngoài, nguồn không sẵn sàng 503; không tự chuyển hoặc trộn nguồn |
| FR-GEO-01 | Lõi P0 | Bán kính WGS84 100..10000 m | Predicate PostGIS chính xác; ranh giới r±0,01 m; không làm tròn trước lọc |
| FR-TEXT-01 | Lõi P1 | Tìm tên/ẩm thực/danh mục tiếng Việt | Bộ kiểm tra dấu/alias cố định; trigram tùy chọn có giới hạn; không tự nhận chất lượng ngữ nghĩa |
| FR-FILTER-01 | Lõi P0 | Điều kiện bắt buộc dựa trên dữ kiện xác minh | Rating/giá/giờ thiếu hoặc hết hạn không vượt điều kiện đã yêu cầu; không tự nới lỏng |
| FR-RANK-01 | Lõi P1 | DISTANCE/RATING/RELEVANCE | Cùng snapshot/ngữ cảnh/cấu hình cho thứ tự giống nhau; điểm [0,1]; mọi lý do đều đúng dữ kiện |
| FR-PERSONAL-01 | Lõi P1 | Cá nhân hóa tường minh | Cần phiên hợp lệ + RELEVANCE; tùy chọn không vượt bộ lọc cứng; nêu rõ cold start |
| FR-CATALOG-01 | Lõi P0 | Catalog/danh mục có phiên bản | Chỉ truy vấn phiên bản đang hoạt động và được cấp quyền; không trình bày dữ liệu giả lập như dữ liệu thật |
| FR-IMPORT-01 | Kỹ thuật P0 | Operator nhập liệu bền vững | Trả 202 sau commit; cùng key/body cho cùng job; khác body trả 409; trạng thái/thử lại riêng tư |
| FR-JOB-01 | Kỹ thuật P0 | Khôi phục và công bố nguyên tử | Crash/nhận lại job không đếm trùng chunk hoặc lộ dữ liệu chưa hoàn chỉnh; worker cũ không được công bố |
| FR-GOOGLE-01 | Lõi P0 | Tìm kiếm Google theo chính sách riêng | Nearby hình tròn/Text PROVIDER_BIAS_ONLY; thứ tự provider; một lần thử; không tự tính điểm/khoảng cách/cache |
| FR-AUTH-01 | Lõi P0 | Đăng ký/đăng nhập/xoay token/đăng xuất | Mật khẩu 15..128 ký tự Unicode, blocklist/Argon2id, kiểm tra phiên; thu hồi khi replay phải commit trước 401 |
| FR-PREF-01 | Lõi P0 | Tùy chọn cá nhân có phiên bản | GET có ETag, kể cả trạng thái rỗng phiên bản 0; PUT cần If-Match tương ứng, nếu không trả 412/428; không mất cập nhật |
| FR-FAV-01 | Lõi P0 | Yêu thích chỉ lưu tham chiếu | Tham chiếu duy nhất/user, keyset tối đa 100 mục, quyền sở hữu trả 404, không gọi Details hàng loạt |
| FR-DELETE-01 | Lõi P0 | Xóa tài khoản nguyên tử | Dữ liệu cá nhân trong DB chính hoặc xóa hết hoặc rollback hết; 204 sau commit; xác thực sau đó 401 |
| NFR-ARCH-01 | Kỹ thuật P0 | Quyền sở hữu không có chu trình | Modulith/ArchUnit và review SQL: không import nội bộ/repository của module khác |
| NFR-SEC-01 | Lõi P0 | Phân quyền, đầu vào và bí mật | Kiểm thử BOLA, CSRF, Origin, JWT, operator; không ghi secret/GPS/query thô vào telemetry |
| NFR-REDIS-01 | Kỹ thuật P0 | Limiter dùng chung và cache hợp lệ | Hai replica cùng một bucket; test race/reset/lỗi; đo so sánh cache |
| NFR-COST-01 | Lõi P0 | Ngân sách nhà cung cấp bền vững | Admission đồng thời/reset không vượt cap bền vững; CLIENT_RATE_LIMITED 429 khác PROVIDER_QUOTA_EXHAUSTED 503 |
| NFR-RELIABLE-01 | Lõi P0 | Công việc có giới hạn và cô lập lỗi | Google tối đa một lần thử, deadline tối đa 4 giây cộng dung sai test; fallback cache có giới hạn; không trả rỗng như thành công giả |
| NFR-PERF-01 | Kỹ thuật P1 | Bằng chứng tải tái lập được | Ghi môi trường benchmark, phân vị đầy đủ/lỗi/bão hòa/kế hoạch truy vấn |
| NFR-EVAL-01 | Kỹ thuật P1 | Đánh giá gợi ý trung thực | Nhãn độc lập trên tập giữ lại để đánh giá relevance; kết quả giả lập chỉ chứng minh tính đúng |
| NFR-OBS-01 | Kỹ thuật P0 | Quan sát từ luồng chạy đầu tiên | Tám dashboard, nhãn hữu hạn, test che dữ liệu và cảnh báo có cách xử lý |
| NFR-OPS-01 | Công khai P0 / portfolio P1 | Bằng chứng triển khai/khôi phục | Checkout sạch, nhiều instance, thử migration/restore, đối chiếu xóa dữ liệu |
| NFR-DATA-01 | Công khai P0 | Quyền dùng/lưu giữ/rút quyền | Bằng chứng nguồn, xuất xứ từng trường, ghi công/riêng tư; không công bố dữ liệu thiếu giấy phép |

## Chính sách nguồn và chức năng

| Khả năng | GOOGLE_DISCOVERY | OWNED_DATA | SYNTHETIC |
|---|---|---|---|
| datasetId | Từ chối | Bắt buộc, dataset thật đang hoạt động và hợp pháp | Bắt buộc, dataset demo cô lập |
| Điểm/khoảng cách tính riêng | Không | Có | Có, chỉ mô phỏng |
| Bán kính | Nearby theo vòng tròn nhà cung cấp / Text thiên về vị trí | PostGIS chính xác | PostGIS chính xác |
| Query | Ngữ nghĩa Text của nhà cung cấp | Tên/danh mục/ẩm thực đã xác minh | Cùng bộ máy nội bộ |
| Điều kiện rating/mở cửa/ngân sách/danh mục | 422; chỉ placeType với Nearby | Không rõ thì không đạt điều kiện | Cùng quy tắc |
| Cá nhân hóa | 422 | Người dùng xác thực và chủ động bật | Chủ động bật trong demo |
| Xếp hạng | PROVIDER_ORDER | DISTANCE/RATING/RELEVANCE | Tương tự |
| Lưu/cache nội dung | Không, ngoại lệ Place ID | Chỉ trường được cấp quyền | Cho phép fixture độc lập |
| Gợi ý địa điểm thật công khai | Cổng nhà cung cấp | Cổng quyền và chất lượng | Không bao giờ |

Search trả `limit` kết quả đầu (mặc định 20, tối đa 50 cho owned, 20 cho Google), không phân trang. Xếp hạng mọi ứng viên đủ điều kiện tới 5.000; hơn 5.000 trả 422 SEARCH_TOO_BROAD, không âm thầm cắt theo N địa điểm gần nhất. `candidateCount` là số ứng viên đã đánh giá, không phải số quán trong thành phố. `isExhaustive=false` mô tả độ bao phủ ngoài đời; `candidatePoolComplete=true` chỉ mô tả việc tính toán đầy đủ trong dataset/bộ lọc đã chọn.

`query` tối đa 120 ký tự Unicode trước khi trim; null tường minh là không hợp lệ, chuỗi rỗng được xem như không có query. `maxBudgetVnd` là điều kiện cứng chỉ khi có khoảng giá ước tính theo người đã xác minh và `priceMaxVnd<=budget`, không phải cam kết giá từng món. Lọc giờ mở cửa cần lịch/ngoại lệ còn hiệu lực ở thời điểm được chọn. Tùy chọn ăn kiêng là nhãn mềm, không bảo đảm tránh dị ứng. Phản hồi gửi lại `evaluatedAt` cùng phiên bản dataset/cấu hình/preferences để tái lập kết quả.

## Chỉ tiêu phi chức năng tạm thời và cổng nghiệm thu

Mục tiêu: tìm kiếm owned p95≤300 ms/p99≤750 ms ở tải hỗn hợp 50 RPS trên 100.000 bản ghi giả lập và tối đa 5.000 ứng viên đủ điều kiện trong cấu hình B1; tìm kiếm qua Google stub p95≤500 ms với upstream trễ 100 ms. Lỗi ngoài dự kiến <1%; giới hạn có chủ đích được tách riêng. [Kế hoạch benchmark](../engineering/performance-benchmark-plan.md) quy định tài nguyên, thời lượng, số lần lặp, mục tiêu cache/job. Mục tiêu chưa phải kết quả hay SLA.

Lỗi bảo mật, sai lệch dữ liệu, giao dịch không nhất quán, giấy phép và hợp đồng API chặn milestone tương ứng. Chưa đạt hiệu năng thì không tuyên bố thành tích tới khi sửa hoặc điều chỉnh phạm vi có bằng chứng. Có thể trình bày Cấp 1 trước khi xong toàn bộ lộ trình; Cấp 2 là mục tiêu chính. Billing Google live, tài nguyên cloud và phát hành công khai là quyết định riêng của chủ dự án; xem [cổng phát hành](../operations/release-readiness.md).
