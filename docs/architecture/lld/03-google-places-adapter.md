# LLD 03 — Adapter Google Places

Trạng thái: **Accepted v1** ngày 04-12-2026; giữ ranh giới nhà cung cấp trong ADR-004/009. Rà soát nguồn/trường chính thức trong [đánh giá công nghệ](../../engineering/technology-and-source-review.md). GoogleDiscoveryPort nhận NearbyCriteria/TextCriteria/ID chi tiết mờ và trả record hiển thị chỉ dùng trong request. GooglePlacesAdapter sở hữu HTTP client, key/trường cố định, giải mã phản hồi và ánh xạ lỗi. Không có kiểu Google đi vào catalog/ranker, log, DB hoặc Redis.

## Ánh xạ, I/O và model

| Thao tác | Request nhà cung cấp | Trường |
|---|---|---|
| Query rỗng | POST `/v1/places:searchNearby`; includedTypes=[loại chỉ rõ hoặc restaurant], locationRestriction.circle, rankPreference=DISTANCE, maxResultCount≤20 | places.id,places.displayName,places.googleMapsUri,places.attributions |
| Query có nội dung | POST `/v1/places:searchText`; textQuery, locationBias.circle, pageSize≤20 | Cùng các trường search |
| Mở chi tiết tường minh | GET `/v1/places/{encodedId}` | id,displayName,googleMapsUri,attributions |

Trường rating cần SKU profile được duyệt riêng; chỉ hiển thị. Không wildcard, phân trang, fan-out, suy ra thuộc tính hay lọc sau. Thiếu trường hiển thị tùy chọn thì bỏ trường; thiếu ID/tên bắt buộc hoặc JSON lỗi trả 502 cho toàn phản hồi, không xóa/chuyển thứ tự từng phần. Giữ thứ tự mảng provider. Union kết quả Google không có score/distance/reasons/completeness. Text có radiusPolicy=PROVIDER_BIAS_ONLY và strict=false; Nearby strict=true nghĩa là giới hạn vòng tròn theo ngữ nghĩa provider, không phải FoodRadar tự kiểm tra. Cả hai isExhaustive=false. Danh sách và Details đều có ghi công và quy tắc hiển thị Google.

## Trình tự, giao dịch và tranh chấp

```mermaid
sequenceDiagram
    participant D as Discovery
    participant B as Admission chi phí
    participant G as Google adapter
    participant P as Google Places
    D->>B: giới hạn client/toàn cục và reserve ngân sách bền vững
    B-->>D: commit reservation hoặc từ chối
    D->>G: tiêu chí có kiểu, ngoài giao dịch
    G->>P: một lần thử HTTP với FieldMask cố định
    P-->>G: dữ liệu / lỗi / timeout
    G-->>D: bản ghi hiển thị trong request hoặc lỗi có kiểu
```

Kết nối 500 ms, phản hồi 2 giây, adapter tối đa 3 giây, request 4 giây; HTTP pool 20 và tối đa 20 lượt outbound, ban đầu không xếp hàng chờ. Tắt retry HTTP/proxy với mọi cuộc gọi tính phí. Bulkhead đầy/circuit mở trả 503 PROVIDER_BUSY; timeout 504; quota/429 trả 503 PROVIDER_QUOTA_EXHAUSTED; lỗi config/auth trả 503; provider 5xx hoặc phản hồi lỗi trả 502; Details không có trả 404; search hợp lệ nhưng rỗng trả 200 `[]`. Circuit breaker chỉ đếm lỗi provider, không đếm lỗi validation client; cấu hình ban đầu: cửa sổ 20, tối thiểu 10, lỗi >50% mở 30 giây, half-open 2 lượt thăm dò. Mỗi lượt thăm dò là request người dùng đã được admission và tiêu tốn reservation. Khả năng tương thích Resilience4j là cổng bootstrap; không tạo health probe trả phí theo lịch.

Không giữ khóa/giao dịch DB trong HTTP. Mỗi request được chấp thuận có một lần thử search; người dùng retry là hành động mới có thể tính phí. Details có nhóm ngân sách riêng nhưng cũng một lần thử. Deadline gồm chờ semaphore/giải mã; body phản hồi tối đa 1 MiB, tắt redirect và cố định host `places.googleapis.com`. Mã hóa ID thành một segment, không chấp nhận URL tùy ý. Key provider là bí mật server, hạn chế theo API/ứng dụng/egress nếu hỗ trợ.

## Lỗi và nghiệm thu test

T-GOOGLE-01 dùng WireMock kiểm tra path/body/header/FieldMask, thứ tự, trường thiếu, kết quả rỗng, JSON sai, quota/5xx/timeout; 0 cuộc gọi khi validation/feature gate/ngân sách từ chối và tối đa 1 lần thử mỗi cuộc gọi được phép. T-RELIABLE-01 kiểm tra cô lập khi provider bão lỗi và hủy/callback; T-SEC-01 chụp log lỗi/debug để chứng minh không lộ key/GPS/query/phản hồi thô. Không sao chép payload Google vào fixture ranking. Runtime/live/chi phí vẫn chưa kiểm chứng; [hướng dẫn chi phí](../../operations/google-places-setup-and-cost.md) là cổng live riêng.
