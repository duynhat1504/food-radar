# Đánh giá kiến trúc hiện tại và tóm tắt quyết định

**Lưu ý hiệu lực:** các con số 840h/720h và tham chiếu Word bên dưới là hồ sơ đánh giá tại ngày ghi nhận, trước khi người dùng xóa Word và trước rà soát 06-12-2026. Xem [roadmap hiện hành](../planning/implementation-roadmap.md) và [báo cáo rà soát cuối](../architecture/final-design-review.md) cho ước lượng/điều kiện mới. Không thay ngày hoặc kết quả lịch sử.

Ngày rà soát: 01-12-2026 (Asia/Saigon). Phạm vi: thiết kế và kế hoạch triển khai. Chủ dự án chấp thuận các quyết định đích ngày 04-12-2026; bằng chứng triển khai vẫn chưa có.

## Bằng chứng từ repo

Đã kiểm tra nhánh `main` cục bộ tại `fad7a73` (`docs: plan`), remote `https://github.com/duynhat1504/food-radar.git`. Không fetch, cũng không khẳng định HEAD cục bộ trùng remote. Các tệp đã được Git theo dõi ban đầu không có thay đổi. Hai bản kế hoạch Word cũ được xem như tư liệu tham khảo; chúng không phải nguồn chuẩn của lộ trình hiện hành.

Đã đọc README, manifest, SRS, OpenAPI, chín ADR, mười một LLD và mục lục, tài liệu riêng tư/đánh giá/chi phí/phát hành, hai kế hoạch Markdown, nội dung hai tệp Word, script smoke và bộ kiểm tra. Repo chưa có mã Java, Maven/Gradle, Flyway migration có thể chạy, Compose hay CI. Mười sáu phép kiểm tra Python ban đầu đạt sau khi bổ sung PyYAML; một số kiểm tra mô phỏng chính sách bằng Python thay vì hành vi ứng dụng. Chúng không chứng minh giao dịch Spring, bảo mật, PostGIS hoặc hiệu năng.

## Điểm mạnh

- Dữ liệu Google và dữ liệu sở hữu đã được tách: giữ thứ tự nhà cung cấp, không tạo điểm Google dẫn xuất, một lần thử tìm kiếm ra ngoài, ghi rõ Text chỉ thiên về vị trí và có cổng billing.
- Hợp đồng giữa module và quyền sở hữu bảng đã cụ thể; xóa tài khoản điều phối các module thay vì truy cập repository của module khác.
- Thiết kế đã ghi cách xoay refresh token, thu hồi family, thứ tự khóa, CSRF và kiểm tra phiên ngay lập tức.
- Tài liệu cũ phân biệt thiết kế được chấp thuận với bằng chứng triển khai thật. Ngày phê duyệt lịch sử cần được giữ nguyên.

## Khoảng trống, mâu thuẫn và ưu tiên

| Phát hiện | Bằng chứng ở baseline | Hệ quả | Ưu tiên / cách xử lý |
|---|---|---|---|
| Sản phẩm chủ yếu là lớp bọc Google | 13 operation; bảng owned tùy chọn; không có ingestion | Thiếu bộ dữ liệu kinh doanh độc lập và gợi ý xuyên suốt | P0: catalog, nhập dữ liệu và luồng PostGIS chạy được |
| Redis bị loại; async để sau | ADR-006/007 và LLD-01/10 | Không đạt phạm vi bắt buộc mới | ADR-012/013 đã được chấp thuận cho bản thiết kế v1 hiện hành; giữ nguyên hồ sơ ban đầu |
| Chưa cá nhân hóa | LLD-04 không đọc preferences | Tùy chọn đã lưu ít giá trị | P1: cá nhân hóa theo yêu cầu tường minh, kèm bằng chứng |
| Nhãn confidence tùy ý | Ngưỡng số review ở ADR-005 | Dễ nhầm mức đầy đủ dữ liệu với xác suất dự đoán | P1: dùng số đặc trưng quan sát/đủ điều kiện trong v1 |
| Chưa xác định ngưỡng ứng viên | Cổng owned trả danh sách không giới hạn | Không rõ recall, bộ nhớ, timeout | P0: quét chính xác có giới hạn; trả lỗi khi truy vấn quá rộng |
| Quyền dữ liệu chưa vận hành hóa | Chỉ có chuỗi nguồn/giấy phép | Khó kiểm toán từng trường, độ mới và rút quyền | P0: sổ nguồn, phiên bản bất biến, cổng công bố |
| Hợp đồng xóa tài khoản mơ hồ | OpenAPI ghi lên lịch/hoàn tất; LLD đòi commit | Client không hiểu 204 | P0: v1 định nghĩa 204 là xóa trong DB chính đã commit |
| Replay refresh có nguy cơ rollback | Mô tả revoke rồi 401, thiếu ngữ nghĩa trả về của service | Exception có thể rollback việc thu hồi | P0: trả kết quả có kiểu, commit, rồi ánh xạ 401 ngoài giao dịch |
| Khóa hàng user tuần tự hóa mọi sửa đổi | LLD-08 | Đúng về tính nhất quán nhưng dễ nghẽn với user nóng | P1: giữ tới khi đo, rồi so với khóa lifecycle chia sẻ |
| Danh sách yêu thích không giới hạn | OpenAPI trả mảng không phân trang | Khuếch đại bộ nhớ/truy vấn | P0: keyset pagination v1; không gọi Details cho từng mục |
| Danh mục tài liệu cũ sai | Manifest thiếu LLD/kế hoạch, hash cũ | Không kiểm tra gói tài liệu tin cậy | P0: manifest tái tạo được và kiểm tra link/schema |
| Lịch trình mâu thuẫn | 220 giờ một người so với kế hoạch Word 240 giờ/hai người | Đánh giá thấp học tập, kiểm thử, vận hành | P0: lộ trình theo công suất, cổng portfolio độc lập |
| Từ điển dữ liệu không khớp | ERD riêng tư dùng JSONB preferences, LLD dùng mảng | Người triển khai thấy hai schema | P0: một SQL thiết kế và từ điển dữ liệu |

## So sánh quyết định

| Quyết định | Trước đây | Thiết kế v1 đã chấp thuận | Lý do / đánh đổi | Rủi ro / cách kiểm chứng |
|---|---|---|---|---|
| Ranh giới | Sáu module, owned adapter trong discovery | Module catalog và ingestion; không chu trình; Modulith + ArchUnit | Quyền sở hữu rõ mà không cần service riêng; thêm hợp đồng | Test ranh giới và cấm SQL truy cập bảng khác |
| Dữ liệu | Bốn bảng user, bảng owned tùy chọn | Dataset theo nguồn, snapshot bất biến, bảng không gian/catalog | Ranking và công bố tái lập được; tốn thêm lưu trữ | Test kích hoạt nguyên tử, rút quyền và khôi phục |
| Tìm kiếm | Google chính, owned tùy chọn | `sourceMode` tường minh; PostGIS và văn bản tiếng Việt chuẩn hóa | Giá trị độc lập; kho dữ liệu còn giới hạn | Oracle bán kính, lỗi truy vấn rộng, đánh giá văn bản |
| Xếp hạng | Giá trị trung tính cố định và nhãn confidence | Relevance có phiên bản, preference/context tường minh | Giải thích được; tín hiệu thiếu vẫn là hạn chế | Ablation, kết quả xác định, đánh giá độc lập |
| Redis | Để sau | Token bucket nguyên tử và cache chi tiết owned bất biến | Bảo vệ nhiều instance; cần chính sách khi Redis lỗi | Hai replica, race cache, reset và giới hạn chi phí |
| Async | Outbox có thể làm sau | Job nhập liệu có lease trong PostgreSQL, lần thử ít nhất một lần | Không cần broker; tăng tải DB | Test crash, checkpoint và fencing |
| Outbox/broker | Phương án tương lai | Hoãn; công bố và hoàn tất job trong cùng giao dịch DB | Chưa có consumer sự kiện bền vững bên ngoài | Xét lại trước khi có tác dụng phụ bên ngoài |
| API | Bản thiết kế v1 ban đầu, 13 operation; chưa triển khai | Bản thiết kế v1 hiện hành được chấp thuận ngày 04-12-2026, 17 operation; schema Google/owned riêng | Ghi rõ khác biệt hợp đồng trước khi viết mã; chưa có client cần di chuyển | OpenAPI và bộ test hợp đồng HTTP |
| Triển khai | Một process | Một artifact, vai trò API/worker tùy chọn | Cô lập worker mà không thành microservices | Kiểm chứng trạng thái chia sẻ với 2 API + 1 worker |
| Kế hoạch | 220 giờ / 31-12 | Kịch bản khả dĩ 840 giờ gồm dự phòng, theo công suất | Nêu rõ học tập và kiểm chứng | Ước tính lại sau các luồng chạy được |

## Kỷ luật phạm vi

Giữ các chiến lược dựa trên quy tắc, Spring MVC, PostgreSQL và ports có chọn lọc. Chỉ thêm collaborative filtering khi có dữ liệu hành vi; Elasticsearch khi đo thấy giới hạn PostgreSQL; broker khi có consumer độc lập; phân mảnh bảng/sharding khi có bằng chứng; hoặc hạ tầng dạng mã khi có nhu cầu vận hành thực. Redis và nhập liệu bền vững là đầu ra bắt buộc, nhưng lợi ích cache và chất lượng gợi ý vẫn là giả thuyết cần đo. Phát hành công khai với địa điểm thật là mục tiêu riêng, không phải điều kiện để có portfolio giả lập hữu ích.

Xem [kiến trúc đích](../architecture/architecture-overview.md), [danh mục ADR](../architecture/adr/README.md), [lộ trình](../planning/implementation-roadmap.md), [thang đánh giá portfolio](../planning/portfolio-readiness.md) và [báo cáo thay đổi](change-report.md).
