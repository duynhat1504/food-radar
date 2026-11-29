# FoodRadar — LLD 03: Adapter Google Places (New)

> **Trạng thái:** Được chủ dự án chấp thuận · Giai đoạn 1C · Theo [ADR-004](../adr/0004-google-places-provider.md), [ADR-009](../adr/0009-candidate-retrieval.md) và [OpenAPI](../openapi.yaml). FieldMask/SKU phải xác nhận lại với tài khoản thực trước live PoC.

## 1. Ranh giới

`discovery.infrastructure.google` triển khai `GoogleDiscoveryPort`, nhận criteria nội bộ và trả model hiển thị nội bộ. Nó là nơi duy nhất giữ HTTP client/key/DTO Google. Không đưa DTO Google vào `recommendation`, không lưu/cache payload, không ghi raw body hay GPS chính xác. Bắt buộc feature flag, quota và FieldMask cố định; không cho caller tùy ý yêu cầu field tốn phí.

## 2. Mapping yêu cầu

| FoodRadar | Google Places (New) | Quy tắc |
|---|---|---|
| Query trống | `POST /v1/places:searchNearby` | `includedTypes=[placeType hoặc restaurant]`, `locationRestriction.circle.center={latitude,longitude}`, `radius=radiusMeters`, `maxResultCount=20`, `rankPreference=DISTANCE` |
| Query không trống | `POST /v1/places:searchText` | `textQuery=trim(query)`, `locationBias.circle`, `pageSize=20`; không gửi `includedType` trong MVP |
| Chi tiết theo click | `GET /v1/places/{placeId}` | URL encode opaque ID đúng một path segment; không tự gọi từ search/favorites list |

`latitude`/`longitude` do client chọn, radius 100–10000 đã kiểm ở application. Không thêm `locationRestriction` vào Text: API Text dùng bias, có thể ngoài vòng tròn. Không gửi `openNow`, rating/review filter Google trong MVP. Không truyền tham số không được allowlist.

FieldMask đề xuất từ ADR-004: Search `places.id,places.displayName,places.googleMapsUri,places.attributions`; Details `id,displayName,googleMapsUri,attributions`. Search rating fields (`places.rating,places.userRatingCount`) tắt mặc định cho đến khi duyệt chi phí/attribution; dữ liệu rating khi bật chỉ để hiển thị. Các field thiếu map thành null hoặc bỏ qua theo OpenAPI; ID thiếu/response sai schema → 502, không tạo địa điểm giả. Google có thể thay đổi field/SKU, nên adapter config phải qua review chi phí trước khi bật. Tham khảo tài liệu chính thức [Nearby](https://developers.google.com/maps/documentation/places/web-service/nearby-search), [Text](https://developers.google.com/maps/documentation/places/web-service/text-search), [FieldMask](https://developers.google.com/maps/documentation/places/web-service/choose-fields).

## 3. Mapping phản hồi và quyền dữ liệu

Giữ nguyên thứ tự `places[]`. Ánh xạ `id` thành `(provider=GOOGLE_PLACES, providerPlaceId)`; `displayName.text`, `googleMapsUri`, `attributions` thành các trường hiển thị. Không tính distance từ tọa độ Google, không biến `rating` thành owned rating, không suy ra lời giải thích. `providerAttribution` và `coverageNotice` luôn hiện diện theo contract; UI phải xử lý logo/ghi nguồn và bản đồ theo chính sách trước phát hành. Chỉ Place ID opaque được lưu trong favorite; payload response sống trong vòng đời request. Không dùng Google Content cho fixture/benchmark/training.

## 4. Lỗi, hạn mức và timeout

| Sự kiện | FoodRadar | Lời gọi/nhánh xử lý |
|---|---|---|
| Feature flag tắt hoặc key/config sai | 503 `PROVIDER_DISABLED` / `PROVIDER_CONFIGURATION_ERROR` | 0 lời gọi nếu phát hiện trước; không retry |
| Quota/Google 429 | 503 `PROVIDER_QUOTA_EXHAUSTED` | Tối đa 1; không chuyển 429 Google thành 429 client |
| Google 5xx, JSON không parse, trường bắt buộc thiếu | 502 `PROVIDER_BAD_GATEWAY` | Tối đa 1; không trả danh sách giả |
| Hết thời gian kết nối/đọc/overall | 504 `PROVIDER_TIMEOUT` | Tối đa 1; hủy cuộc gọi nếu có thể |
| Search trả danh sách rỗng | 200 `results: []` | Không retry/phân trang |
| Details ID không tồn tại | 404 | Không biến thành kết quả tìm kiếm rỗng |

Đề xuất giới hạn ban đầu để kiểm thử: connect 500 ms, response 2 s, deadline Search 3 s; phải hiệu chỉnh từ đo thực tế và phù hợp tổng deadline ở [10-reliability-observability.md](10-reliability-observability.md). Không giữ transaction DB trong khi chờ Google. HTTP client tắt retry tự động cho search, kể cả retry từ proxy/load balancer; một search người dùng phát sinh tối đa một outbound search attempt. Details là thao tác khác, có ngân sách riêng và chỉ chạy khi mở chi tiết.

## 5. Bảo mật, chi phí và kiểm thử

Key ở secret store phía server, giới hạn API/application/quota; không log header key, query text nhạy cảm, GPS chính xác hay raw response. Metric chỉ gồm method, SKU profile, trạng thái, latency, số lần gọi; không dùng Place ID hoặc tọa độ làm label. Dashboard/budget alert và quyền hiển thị Google là cổng release riêng.

WireMock kiểm chính xác path/body/FieldMask, một call với Nearby/Text/5xx/timeout, 0 call cho 400/422/flag off; kiểm thứ tự, null fields, attribution và không có persistence. Live PoC chỉ chạy sau khi key/billing/quota được duyệt; stub thành công không chứng minh latency, chi phí hay quyền sử dụng thực tế.
