# FoodRadar — LLD 02: Discovery và Search Use Case

> **Trạng thái:** Được chủ dự án chấp thuận · Giai đoạn 1C · Theo [OpenAPI](../openapi.yaml), [ADR-004](../adr/0004-google-places-provider.md), [ADR-009](../adr/0009-candidate-retrieval.md), [01-module-design.md](01-module-design.md).

## 1. Trách nhiệm và contract nội bộ

`discovery.api` nhận `POST /api/v1/places/search` và `GET /api/v1/places/{provider}/{placeId}`. `discovery.application.SearchPlacesUseCase` điều phối; `SourcePolicy` kiểm tính tương thích; `GoogleDiscoveryPort` và `OwnedPlaceSearchPort` nằm trong `discovery.application.port`. Adapter Google và owned ở `infrastructure`; chỉ nhánh owned gọi `recommendation.contract.OwnedPlaceRanker`. Không có lời gọi HTTP nội bộ giữa các module. `SearchCommand`/`SearchResult` là kiểu nội bộ, tách DTO OpenAPI và DTO nhà cung cấp.

```java
// Chữ ký thiết kế; mỗi interface nằm trong tệp Java riêng khi triển khai.
interface SearchPlacesUseCase { SearchResult execute(SearchCommand command); }
interface GoogleDiscoveryPort {
    GoogleSearchPage searchNearby(GoogleNearbyCriteria criteria);
    GoogleSearchPage searchText(GoogleTextCriteria criteria);
    GooglePlaceDetails fetchDetails(String providerPlaceId);
}
interface OwnedPlaceSearchPort {
    List<VerifiedOwnedCandidate> findEligible(OwnedSearchCriteria criteria);
}
```

## 2. Ánh xạ và thứ tự xử lý

```text
JSON -> kiểm tra schema/trường/kiểu/giá trị (400)
     -> kiểm độ dài query gốc, rồi trim; xác lập sourceMode mặc định GOOGLE_DISCOVERY
     -> xác lập rankingMode mặc định: Google PROVIDER_ORDER, Owned RELEVANCE
     -> SourcePolicy kiểm tổ hợp (422, không gọi provider)
     -> rate limit/budget/feature gate (429 hoặc 503)
     -> GOOGLE_DISCOVERY: Nearby hoặc Text, tối đa 1 search call
        OWNED_DATA: dữ liệu đã duyệt -> strict radius/hard filters -> ranker
     -> SearchResponse và metadata trung thực
```

Giữ phân biệt giữa *trường không gửi* và *trường gửi có giá trị*. `query` gốc dài quá 120 ký tự → 400 theo OpenAPI; `query` thiếu/null/trống sau trim → Nearby; query không trống → Text. `placeType` gửi tường minh cùng query Google → 422, kể cả giá trị `restaurant`. Google Nearby thiếu type dùng `restaurant`. `openNow=false` không kích hoạt lọc; `openNow=true` Google → 422. `minRating` ngoài [1,5] → 400; ngưỡng hợp lệ được gửi ở Google → 422. `minUserRatingCount=0` hợp lệ về kiểu nhưng Google vẫn trả 422. Không tự làm tròn ngưỡng rating hoặc âm thầm bỏ trường.

## 3. Ma trận chính sách

| Đầu vào | Google Discovery | Owned Data |
|---|---|---|
| Vĩ/kinh độ ngoài [-90,90]/[-180,180], radius ngoài [100,10000], query >120, trường lạ | 400 trước mọi gọi ngoài | 400 |
| Query trống; type thiếu | Nearby, type `restaurant` | Tìm trong dữ liệu sở hữu được lập chỉ mục |
| Query không trống | Text với location bias | Chỉ tìm trường tên/loại/menu có quyền sử dụng và được lập chỉ mục |
| Query + type tường minh | 422 | Chỉ cho phép nếu trường type có nguồn gốc và index hợp lệ; nếu không 422 |
| `minRating`, `minUserRatingCount`, `openNow=true` | 422 | Bộ lọc cứng; trường thiếu/không xác minh → loại |
| `PROVIDER_ORDER` | Hợp lệ và mặc định | 422 |
| `RELEVANCE`, `DISTANCE`, `RATING` | 422 | Hợp lệ khi nguồn đã bật |
| Nguồn chưa bật/thiếu dữ liệu hợp pháp | Google flag tắt → 503 `PROVIDER_DISABLED` | 503 `OWNED_SOURCE_UNAVAILABLE`, không fallback |

Khi nguồn owned đã bật nhưng không có ứng viên phù hợp, trả 200 với `results: []`. Không hiển thị fixture synthetic như quán thật. Bất kỳ tổ hợp không hỗ trợ nào phải được từ chối trước khi tính phí Google.

## 4. Nhánh Google

Query trống gọi Nearby `locationRestriction.circle`, `includedTypes`, `rankPreference=DISTANCE`, `maxResultCount<=20`. Query có giá trị gọi Text `textQuery`, `locationBias.circle`, `pageSize<=20`. Chỉ một trong hai; không phân trang, fan-out hay tự retry. Bảo toàn thứ tự Google, chỉ ánh xạ dữ liệu hiển thị và ghi nguồn; không tính `distanceMeters`, `foodRadarScore`, `reasons`, không hậu lọc tọa độ. Text có thể trả ngoài vòng tròn và có thể bỏ qua bias nếu query chứa địa danh. Chi tiết adapter ở [03-google-places-adapter.md](03-google-places-adapter.md).

Metadata: `GOOGLE_NEARBY` + `PROVIDER_CIRCLE_RESTRICTION` + `isRadiusStrict=true` chỉ nói về ràng buộc của nhà cung cấp; `GOOGLE_TEXT` + `PROVIDER_BIAS_ONLY` + `isRadiusStrict=false`; cả hai `isExhaustive=false`, `rankingMode=PROVIDER_ORDER`, `scoreVersion=null`. `candidateCount` là số ứng viên nhận được, không phải mọi quán trong vùng. `coverageNotice` và `providerAttribution` phải rõ trong response/UI.

## 5. Nhánh Owned

Trước truy xuất, xác minh feature gate, provenance và bộ dữ liệu được cấp phép; nếu thiếu → 503. `OwnedPlaceSearchPort` chỉ trả `VerifiedOwnedCandidate`, trong bán kính nghiêm ngặt của tập đã index; dữ liệu thiếu ở bộ lọc cứng bị loại. Chỉ sau đó gọi `OwnedPlaceRanker` với mode hợp lệ. `retrievalMode=OWNED_POSTGIS`, `radiusPolicy=FOODRADAR_ENFORCED`, `isRadiusStrict=true`, `isExhaustive=false` trong MVP để không ngụ ý bao phủ cả thành phố. `candidateCount` là số ứng viên sở hữu qua retrieval/hard filters trước sắp xếp; `coverageNotice` nêu phạm vi dataset. Chiến lược chi tiết ở [04-recommendation-module.md](04-recommendation-module.md).

## 6. Chi tiết địa điểm

`GET /places/{provider}/{placeId}` kiểm provider enum và ID opaque 1–255; không diễn giải Google ID. Với Google, chỉ gọi Details trên thao tác người dùng; 404 nếu ID không giải được, lỗi upstream theo [09-api-error-contracts.md](09-api-error-contracts.md). Với `FOODRADAR_OWNED`, chỉ đọc dataset đã bật và được phép; nguồn tắt → 503, ID không có trong tập → 404. Favorites chỉ chứa tham chiếu; không lấy hàng loạt Details khi liệt kê.

## 7. Nghiệm thu

Test 400/422/429/503 trước outbound; blank/trim query; mặc định theo source; Google một lời gọi kể cả 5xx; order/metadata/attribution; Owned không nhận Google DTO; không có ứng viên trả mảng rỗng; guest Search/Details không gọi identity. Dùng stub cho adapter và Testcontainers cho owned sau khi nguồn hợp pháp được bật; chưa khẳng định có implementation.
