# LLD 02 — Điều phối tìm kiếm

Trạng thái: **Accepted v1** ngày 04-12-2026, ADR-010/011/015. [OpenAPI](../../openapi.yaml) là hợp đồng truyền tải; [HLD](../architecture-overview.md) có sơ đồ trình tự và hoạt động.

## Trách nhiệm và đầu vào/đầu ra

`SearchUseCase.execute(SearchCommand, OptionalPrincipal)->SearchPage` chịu trách nhiệm chọn luồng nguồn, kiểm tra điều kiện và dựng phản hồi. Thành phần nội bộ gồm SourcePolicy, IntentNormalizer, AdmissionService, GoogleDiscoveryPort, catalog.contract.CatalogReader và recommendation.contract.OwnedPlaceRanker. Model là record bất biến, không phải entity của nhà cung cấp/JPA. Search đồng bộ; ingestion có API riêng.

1. Giới hạn body≤16 KiB; kiểm tra schema/kiểu/trường không biết, tọa độ hữu hạn, bán kính 100..10000 và query≤120 ký tự Unicode trước khi trim. Null tường minh là sai; chuỗi rỗng coi như không có query.
2. Nếu có Authorization thì kiểm tra; bearer sai trả 401 ngay cả ở route cho khách. Khách nghĩa là không gửi credential, không phải fallback khi credential sai. `personalize=true` cần phiên hợp lệ và RELEVANCE trên owned/synthetic.
3. Kiểm tra khả năng của nguồn trước admission trả phí. Google từ chối dataset/category/budget/atTime/personalize, rating/count/openNow=true và kết hợp query với placeType tường minh. Google chấp nhận openNow=false như không lọc. Schema từ chối trường lạ bằng 400; kết hợp các trường đã biết nhưng không tương thích trả 422.
4. Kiểm tra feature gate của mode/dataset, giới hạn caller; chỉ kiểm tra ngân sách Google trong nhánh Google.
5. Query rỗng trên Google gọi Nearby, mặc định restaurant, xếp theo DISTANCE phía provider, tối đa 20 kết quả. Query có nội dung dùng Text với location bias. Một lần thử search, không fan-out/retry/phân trang; giữ thứ tự và ghi công. Không lọc vị trí, tính đặc trưng/điểm/lý do ở cục bộ.
6. Owned/synthetic đọc snapshot dataset đang hoạt động và được cấp quyền; chuẩn hóa văn bản; truy hồi projection đủ điều kiện chính xác (cap+1). Mọi điều kiện cứng áp dụng trước ngưỡng. Quá 5.000 trả 422 SEARCH_TOO_BROAD, không có kết quả một phần. Preferences tùy chọn đọc qua contract profile, không lấy từ Google.
7. Xếp hạng mọi ứng viên đủ điều kiện và lấy `limit`≤50. Dựng metadata, giải thích, phiên bản và metric thời gian với nhãn hữu hạn.

## Dữ liệu, thuật toán và độ phức tạp

Discovery không lưu kết quả tìm kiếm. Union schema theo nguồn ngăn trộn trường Google và owned. Phản hồi owned thành công có datasetVersion, evaluatedAt, scoreVersion, configurationVersion, preferenceVersion nếu dùng, candidatePoolComplete=true, isExhaustive=false và cờ synthetic. `candidateCount` của Google là số ứng viên provider trả, không phải độ bao phủ.

Đầu vào O(độ dài query); xử lý owned trong ứng dụng O(M×F+M log K), bộ nhớ O(M×F+K), với M≤5.000 và số đặc trưng F cố định. Truy vấn DB vẫn có thể quét quá M nên cần timeout/backpressure. Không tự nhận truy vấn không gian/văn bản SQL có độ phức tạp O(log N). Ánh xạ tối đa 20 đối tượng Google O(20), thời gian chủ yếu do I/O mạng có deadline.

## Trình tự, giao dịch và tranh chấp

```mermaid
sequenceDiagram
    participant API as API
    participant S as SearchUseCase
    participant C as CatalogReader
    participant R as Ranker
    API->>S: command đã xác thực và principal tùy chọn
    S->>S: kiểm tra khả năng / giới hạn / cờ
    S->>C: truy vấn snapshot có ngưỡng
    C-->>S: ứng viên bất biến + phiên bản hoạt động
    S->>R: xếp hạng sau khi giao dịch DB kết thúc
    R-->>S: top-K ổn định và lý do đã biết
    S-->>API: phản hồi hoặc lỗi có kiểu
```

Giao dịch đọc catalog là REPEATABLE READ có deadline để chọn nguồn/phiên bản/hàng nhất quán; xếp hạng trong ứng dụng và HTTP Google nằm ngoài giao dịch. Preferences/config là các snapshot độc lập được ghi phiên bản trong phản hồi, không hứa snapshot phân tán. Chụp `requestTime` một lần từ Clock tiêm vào. `atTime` hiện hành vẫn cho khoảng requestTime±7 ngày và chỉ là `requestedVisitTime` để đánh giá lịch mở cửa từ snapshot hiện hành; thời điểm quá khứ **không** khôi phục dữ liệu lịch sử. Quyền nguồn, active version, rating/price freshness luôn xét tại requestTime. Ngoài miền lịch có bằng chứng thì open status unknown; không suy ra rating/giá tương lai. Thay đổi miền ±7 ngày cần duyệt hợp đồng riêng.

Từ điển thời gian: `requestTime` là lúc server nhận/đánh giá; `requestedVisitTime` là lúc dự định đến (mặc định requestTime); `evaluatedAt` trong response ghi requestedVisitTime **chỉ cho đánh giá lịch/ngữ cảnh**, không phải mốc kiểm tra quyền/độ mới; `observedAt` là lúc nguồn ghi nhận; `validFrom`/`validUntil` là hiệu lực dữ kiện tại requestTime; `publishedAt` là thời điểm commit phiên bản dataset. Test T-API-02/T-GEO-03 dùng cùng Clock/snapshot cho quyền vừa hết hạn, rating/giá hết hạn, visit trước/sau, lịch qua nửa đêm, ngoại lệ ngày lễ và DST fixture phù hợp.

## Chi tiết và lỗi

Google Details là một lần thử do người dùng chủ động mở, thuộc nhóm chi phí riêng; danh sách yêu thích không tự lấy Details hàng loạt. ID owned ánh xạ tới dataset nguồn và phiên bản hoạt động; địa điểm vắng/không còn hoạt động trả 404, nguồn bị rút/không sẵn sàng trả 503. Cache theo [LLD Redis](13-redis-design.md). Chi tiết synthetic không có ở môi trường PUBLIC. Search thành công nhưng rỗng trả 200 `[]`; nguồn không sẵn sàng không được giả thành rỗng. Lỗi gồm 400/401/422/429/502/503/504; 500 chung chỉ cho lỗi bất ngờ.

## Cấu hình, test và nghiệm thu

Giới hạn mặc định 20, owned tối đa 50, Google tối đa 20, ngưỡng ứng viên 5.000, timeout search DB 750 ms, deadline toàn request 4 giây. Đây là cấu hình ban đầu có ngưỡng, phiên bản và test. T-API-01/02, T-GEO-01..03, T-GOOGLE-01, T-RANK-01 phải kiểm tra số lần gọi adapter thật, bán kính/điều kiện cứng chính xác, tập ứng viên đầy đủ, union theo nguồn, hành vi 401 khi auth tùy chọn, rỗng so với bị tắt, che dữ liệu và thứ tự xác định. Chưa tuyên bố có runtime tới khi test Java HTTP/PostGIS được chạy.
