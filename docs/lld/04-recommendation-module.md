# FoodRadar — LLD 04: Recommendation trên dữ liệu sở hữu

> **Trạng thái:** Được chủ dự án chấp thuận · Giai đoạn 1D · Theo [ADR-005](../adr/0005-recommendation-strategy.md), [ADR-008](../adr/0008-rule-based-before-ai.md), [OpenAPI](../openapi.yaml). Chỉ chạy trên owned/licensed data có provenance; synthetic chỉ dùng test/demo tách biệt.

## 1. Đầu vào, cổng dữ liệu và thứ tự

`recommendation.contract.OwnedPlaceRanker.rank(List<VerifiedOwnedCandidate>, OwnedRankingContext, OwnedRankingMode)` chỉ nhận ứng viên được `discovery` xác minh nguồn/quyền sử dụng. Chữ ký không nhận Google DTO; adapter Google không import recommendation. Discovery kiểm feature gate, bán kính nghiêm ngặt và hard filters trước khi rank. Không có ứng viên → mảng rỗng, không thêm Google/synthetic. Kết quả chỉ chứa ID ứng viên đầu vào và giá trị tính từ dữ liệu sở hữu.

## 2. Hard filters và missing data

`ST_DWithin` trên `geography` xác nhận bán kính; `distanceMeters` là đường chim bay trong tập sở hữu. `minRating` cần rating xác minh, `minUserRatingCount` cần số lượt xác minh, `openNow=true` cần trạng thái mở hiện hành đáng tin; null/không xác minh → loại. Query chỉ khớp tên/loại/menu có quyền lưu; không tuyên bố chắc chắn có món vì một từ khóa. `query+placeType` chỉ bật khi cả type/menu đã có nguồn gốc và chỉ mục hợp lệ, nếu không 422. Giá/budget không tham gia xếp hạng MVP.

Soft signal thiếu không làm mất ứng viên nếu không có hard filter tương ứng: rating thiếu → `RatingScore=0.5`, category/context thiếu → 0.5; ghi tên trường vào `unknownFields` và giảm `confidence`. `openNow` chỉ được coi là đã xác minh nếu có nguồn hợp pháp và `open_status_checked_at` còn trong cửa sổ tươi mới được cấu hình (đề xuất tối đa 15 phút); dữ liệu cũ trở thành unknown. Tọa độ đã xác minh là bắt buộc cho tất cả chiến lược; thiếu tọa độ không phải ứng viên đủ điều kiện. Không xem null như điểm 0 hay dữ liệu Google thay thế.

## 3. Ba chiến lược

| Mode | Công thức/thứ tự | Trường phản hồi |
|---|---|---|
| `DISTANCE` | `ST_Distance` mét tăng dần, chỉ trên ứng viên trong bán kính | `distanceMeters`; `foodRadarScore=null`, `scoreVersion=distance-owned-v1` |
| `RATING` | Bayes `R_adj = v/(v+20)*R + 20/(v+20)*4.0` giảm dần; rating thiếu xếp cuối | `ownedRating` là rating gốc nếu có; `foodRadarScore=null`, `scoreVersion=adjusted-rating-owned-v1`; UI ghi rõ thứ tự dựa trên điểm điều chỉnh, không trình bày `ownedRating` như giá trị đã điều chỉnh |
| `RELEVANCE` | `S=.40*RatingScore+.30*DistanceScore+.20*CategoryScore+.10*ContextScore`, giảm dần | `foodRadarScore` trong [0,1], `scoreVersion=relevance-owned-v1` |

`RatingScore=R_adj/5` khi có rating hợp lệ và `v>0`; thiếu rating/count hoặc `v=0` → 0.5 và xếp cuối trong mode `RATING`. `DistanceScore=max(0,1-distance/radius)` với radius >0. `CategoryScore=1` khi `placeType` người dùng chọn khớp category đã xác minh; `0` khi biết rõ không khớp; `0.5` khi không chọn type hoặc category chưa biết. Nếu `placeType` là hard filter, các mismatch đã bị loại trước ranking. `ContextScore=1` khi trạng thái mở cửa được xác minh là đang mở tại thời điểm tìm; `0` khi biết đang đóng; `0.5` khi không có trạng thái đáng tin/còn hạn. `openNow=true` là hard filter nên chỉ ứng viên đã xác minh mở mới qua. V1 không tự đọc preferences đã lưu; context không suy ra từ hành vi người dùng. Dữ liệu rating đầu vào 0–5, count >=0; m=20, C=4.0 là baseline synthetic, không phải trung bình Google. Kết quả làm tròn score chỉ khi serialize, comparator dùng giá trị không làm tròn để tránh tie giả.

Tie-breaker xác định: khóa chính theo mode; sau đó số review có dữ liệu giảm, khoảng cách tăng, `(provider, providerPlaceId)` theo thứ tự từ điển tăng. Với `RATING` missing luôn sau known kể cả tie; với `DISTANCE`, review count chỉ phụ. Cùng dữ liệu, mode và version phải cho cùng thứ tự. `reasons` chỉ nêu dữ kiện đã xác minh (ví dụ "cách điểm đã chọn 420 m"); không viết lý do cho field missing. `confidence` là độ đầy đủ bằng chứng, không phải xác suất quán ngon: thử nghiệm HIGH khi >=100 reviews và không thiếu tín hiệu, MEDIUM khi >=20 và thiếu tối đa một tín hiệu, còn lại LOW. Không tuyên bố chất lượng thực tế từ mức này.

## 4. Bộ dữ liệu synthetic chuẩn cho kiểm thử

Tạo fixture bằng ID `synthetic-*`, `origin=SYNTHETIC`, `licenseScope=TEST_ONLY`; tâm `(10.7769,106.7009)`, bán kính kiểm thử 3000 m. Dùng PostGIS tính khoảng cách thực trong test, không hard-code mét từ độ kinh/vĩ tuyến. Các bản ghi sau đủ để thử từng nhánh (`openNow` là dữ liệu giả lập có dấu thời gian kiểm tra cố định):

| ID | Vĩ độ, kinh độ | Rating/reviews | Type, openNow | Mục đích |
|---|---|---|---|---|
| `synthetic-near` | 10.7770, 106.7010 | 4.5 / 120 | restaurant, true | baseline đầy đủ |
| `synthetic-far` | 10.8000, 106.7009 | 4.5 / 120 | restaurant, true | distance monotonic |
| `synthetic-sparse` | 10.7780, 106.7010 | 5.0 / 2 | restaurant, true | Bayesian giảm thiên lệch ít reviews |
| `synthetic-steady` | 10.7780, 106.7020 | 4.7 / 1200 | restaurant, true | so với sparse |
| `synthetic-no-rating` | 10.7790, 106.7020 | null / null | cafe, false | soft neutral, hard rating filter loại |
| `synthetic-unknown-open` | 10.7800, 106.7020 | 4.2 / 50 | bakery, null | hard open filter loại |
| `synthetic-outside` | 10.9000, 106.7009 | 4.9 / 500 | restaurant, true | strict radius loại |
| `synthetic-tie-a` | 10.7775, 106.7015 | 4.0 / 40 | cafe, true | lexical tie-breaker |
| `synthetic-tie-b` | 10.7775, 106.7015 | 4.0 / 40 | cafe, true | lexical tie-breaker |

Fixture chỉ có trong test resources hoặc demo cô lập có banner "Dữ liệu giả lập"; production profile phải từ chối `origin=SYNTHETIC` cả ở import và query. Không lấy kết quả Google làm fixture hoặc tập đánh giá.

## 5. Kiểm thử và tiêu chí nghiệm thu

Property tests cho score [0,1], khoảng cách tăng khiến relevance không tăng khi tín hiệu khác cố định, Bayes làm `5.0/2` thấp hơn `4.7/1200`, stable tie, missing field, hard filter, empty set và no Google DTO. Golden output phải gắn `scoreVersion`; thay trọng số hoặc luật tie cần version mới. Precision@K/NDCG@K chỉ báo khi có nhãn độc lập và dữ liệu hợp pháp theo [kế hoạch đánh giá](../recommendation-evaluation.md). Nguồn public vẫn bị chặn đến khi provenance và release gate đạt.
