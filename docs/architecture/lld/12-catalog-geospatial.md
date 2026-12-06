# LLD 12 — Catalog, không gian địa lý và tìm kiếm tiếng Việt

`CatalogCriteria` tách `requestTime` (quyền nguồn, active version, hạn rating/giá) khỏi `requestedVisitTime` (giờ mở cửa); trường `evaluatedAt` cũ chỉ biểu thị visit time. Trong một REPEATABLE READ ngắn phải chọn source/version/projection cùng nhau; cleanup không được xóa ACTIVE, cache loader kiểm tra quyền/version sau load. Category ID và taxonomyVersion của version phải khớp seed; mismatch từ chối công bố/truy hồi. Xem [LLD database](08-database-design.md) và [retention](../../data/data-and-privacy.md). Các quy tắc này đã được chủ dự án phê duyệt ngày 06-12-2026.

Trạng thái: **Accepted v1** ngày 04-12-2026, ADR-010. Module chịu trách nhiệm truy hồi snapshot hợp pháp và ghi catalog, không xử lý Google adapter. Đầu vào CatalogCriteria(dataset/source, point, radius, normalized query, hard filters, evaluatedAt); đầu ra CatalogSnapshot(version, projection đủ điều kiện hoặc báo tràn). CatalogReader/Writer/SourcePolicyReader công khai che SQL trực tiếp. Thành phần: SourceGrantPolicy, SnapshotSelector, TextNormalizer, SpatialQuery, OpeningEvaluator, BatchWriter.

## Dữ liệu và ngữ nghĩa không gian

[Schema](../design/schema.sql) lưu `geography(Point,4326)`. Với WGS84, kinh độ đứng trước vĩ độ trong ST_MakePoint; khoảng cách geography tính bằng mét. Tọa độ geometry 4326 là độ góc, không truyền mét vào geometry ST_DWithin. Geometry theo hệ chiếu địa phương có thể nhanh hơn trong một vùng hẹp nhưng tăng độ méo và độ phức tạp bao phủ. Geography/spheroid là chuẩn đối chiếu; Haversine là xấp xỉ cầu, không phải oracle test chính xác.

Dùng `ST_DWithin(location, ST_SetSRID(ST_MakePoint(:lng,:lat),4326)::geography,:radius)` để xác định đủ điều kiện chính xác. ST_Distance với cùng geography/spheroid tính khoảng cách xếp hạng cho các hàng còn lại. GiST giúp loại bằng bounding box, predicate chính xác kiểm tra lại. KNN `<->` trên geography sắp theo khoảng cách cầu nên không chứng minh thứ tự spheroid hay top-K relevance riêng. Đây chỉ là thử nghiệm truy hồi có đối chiếu recall/thứ tự, không phải ngưỡng mặc định.

```sql
-- Tham số được bind, không nối chuỗi. Ví dụ lõi, chưa gồm mọi predicate tùy chọn.
WITH origin AS (
 SELECT ST_SetSRID(ST_MakePoint(:lng,:lat),4326)::geography AS point
)
SELECT p.place_id,p.display_name,p.rating,p.rating_count,
       ST_Distance(p.location,o.point) AS distance_meters
FROM owned_places p CROSS JOIN origin o
WHERE p.dataset_version_id=:version
  AND ST_DWithin(p.location,o.point,:radius)
  AND (:place_type IS NULL OR p.place_type=:place_type)
  AND (:min_rating IS NULL OR
       (p.rating_valid_until>=:evaluated_at AND p.rating>=:min_rating))
  AND (:budget IS NULL OR
       (p.price_valid_until>=:evaluated_at AND p.price_max_vnd<=:budget))
ORDER BY p.place_id
LIMIT 5001;
```

Query builder production chỉ phát predicate được yêu cầu thay vì OR nullable phổ quát nếu EXPLAIN cho kế hoạch kém. Bộ lọc cứng count/open/category/text áp dụng **trước** LIMIT. Predicate mở cửa dùng lịch/ngoại lệ còn hiệu lực theo giờ địa phương; phải biểu đạt bằng SQL (khoảng hợp lệ được tính cho ngày đó hoặc EXISTS tương đương) trước ngưỡng. Không lấy 5001 địa điểm gần nhất rồi lọc open/text trong Java vì mất ứng viên đủ điều kiện. Kết quả ở đúng r được nhận, r+epsilon bị loại trước khi làm tròn mét.

## Ý định tiếng Việt và phương án thay thế

Chuẩn hóa NFC → Locale.ROOT lower → bỏ dấu kể cả đ→d → trim/gộp khoảng trắng, escape ký tự LIKE. Giữ văn bản hiển thị gốc và `normalized_name` riêng. Nhập liệu/truy vấn dùng cùng phiên bản chuẩn hóa; test unaccent đối chiếu ký tự dấu kết hợp/đ, không tạo wrapper `IMMUTABLE` sai. Tìm query: alias ẩm thực/danh mục được xác minh chính xác mở rộng thành ID taxonomy; tên khớp chính xác/chuỗi con cũng được nhận. `categoryId` tường minh là predicate EXISTS cứng; tên khớp không chứng minh có món ăn. Query tối đa 120 ký tự Unicode, tối thiểu 2 khi không rỗng trên owned. Token ngắn hơn 3 dùng khớp chính xác/prefix, không quét trigram đắt. Bind tham số LIKE và escape `%`, `_`, dấu gạch chéo ngược.

| Phương án | Quyết định / giới hạn |
|---|---|
| LIKE/ILIKE | Baseline chuỗi con đơn giản; ILIKE không tự bỏ dấu tiếng Việt; wildcard đầu có thể quét rộng |
| Bỏ dấu lưu sẵn + pg_trgm GIN | Chọn cho ≥3 ký tự; thử ngưỡng 0,3 nhưng để OFF tới khi corpus lỗi gõ có nhãn đạt |
| FTS cấu hình simple | Benchmark chỉ mục token tùy chọn; không khẳng định stemming/tách từ ghép tiếng Việt; âm tiết cách nhau không phải mọi từ ngôn ngữ |
| unaccent | Hỗ trợ chuẩn hóa, không hiểu ý định; mapping có phiên bản và nguy cơ trùng từ khi bỏ dấu |
| Elasticsearch/OpenSearch | Hoãn tới khi đo thấy recall/độ trễ không đạt; tăng việc khôi phục hai chỉ mục và đánh giá analyzer |
| LLM parser | Hoãn; form tường minh hiện tại xác định, không gửi credential/PII/nội dung provider trong prompt |

Ban đầu `trigram.enabled=false`. Khi bật, predicate ứng viên gộp exact/substring OR ngưỡng similarity cùng điều kiện geo cứng, trả loại/điểm khớp. Không chạy query thứ hai để fallback và âm thầm đổi ý định. Test phở/pho, bún bò/bun bo, Đà/da, NFC/dấu tách, chuỗi ngắn, dấu câu, mẫu SQL, lỗi gõ, tên nhiều từ bằng kỳ vọng relevance độc lập.

## Giờ mở cửa, nguồn và công bố

Khoảng giờ tuần chuẩn hóa theo ISO ngày 1..7 và phút [0,1440), tách khoảng qua đêm; ngoại lệ ghi đè một ngày, `[]` nghĩa là đóng. Khoảng hiệu lực là cam kết nguồn xác nhận lịch đầy đủ, gồm ngoại lệ đã biết trong thời kỳ đó; thiếu bảo đảm thì trạng thái mở chưa biết. Chuyển evaluatedAt sang múi giờ IANA; test nửa đêm, qua đêm, chuyển Chủ nhật và DST bằng fixture múi giờ khác dù pilot dùng Asia/Ho_Chi_Minh. Lưu chính xác theo phút, không khẳng định tình trạng thực thời gian trong tương lai. Nguồn thiếu giờ vẫn có thể tìm khi không lọc mở cửa.

Mỗi dataset chỉ có một nguồn; trường snapshot thừa hưởng quyền nguồn và bằng chứng từng trường. Dataset synthetic phải ở DEMO. Hết hạn/rút quyền chặn lượt đọc mới và công bố. Đọc trạng thái nguồn/phiên bản hoạt động từ DB; cache không lách chính sách. Đổi quyền cập nhật nguồn dưới khóa. Lượt đọc đã được admission có thể hoàn thành trong deadline request; không nhận độ bao phủ toàn thành phố.

```mermaid
sequenceDiagram
    participant D as Discovery
    participant C as Catalog
    participant DB as PostgreSQL
    D->>C: tiêu chí
    C->>DB: mở snapshot repeatable chỉ đọc
    C->>DB: kiểm tra quyền/môi trường nguồn và chọn phiên bản active
    C->>DB: geo/văn bản/mọi điều kiện cứng, LIMIT 5001
    DB-->>C: projection đủ điều kiện
    C->>DB: commit
    C-->>D: ≤5000 ứng viên hoặc SEARCH_TOO_BROAD
```

## Hiệu năng, lỗi, test và nghiệm thu

Haversine Java trên toàn N chuyển O(N) bản ghi và dùng CPU/heap ứng dụng. Haversine scalar SQL tránh chuyển dữ liệu nhưng thường quét; PostGIS không chỉ mục vẫn đúng predicate nhưng quét; GiST giảm việc khi bán kính chọn lọc nhưng vùng dày/ít chọn lọc vẫn có thể seq-scan. Ranking ở ứng dụng chuyển M ứng viên dạng projection, trong khi tính điểm bằng SQL giảm chuyển nhưng buộc công thức/phiên bản vào SQL. Benchmark cả sáu phương án trên cùng mô hình khoảng cách khi so tính đúng; không gọi khác biệt Haversine/spheroid là lợi ích tốc độ thuần.

Timeout query DB 750 ms, ngưỡng catalog 5000, body 16 KiB, xác thực ranh giới tọa độ trước SQL. Dataset không sẵn sàng trả 503, không khớp trả 200 `[]`, quá rộng 422, timeout trả 503 SEARCH_CAPACITY_EXCEEDED. T-GEO-01: r±epsilon, đảo lon/lat, cực/kinh tuyến ngày; T-GEO-02: dấu/alias/lỗi gõ/dữ kiện chưa biết; T-GEO-03: so xếp hạng toàn bộ ứng viên với oracle, tràn ở 5001, quán xa nhưng rất phù hợp. T-DATA-01/02: quyền, công bố, rút quyền. Kế hoạch query/quét/RAM/mạng được ghi ở [benchmark](../../engineering/performance-benchmark-plan.md).
