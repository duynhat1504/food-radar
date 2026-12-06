# LLD 04 — Gợi ý và cá nhân hóa

Trạng thái: **Accepted v1** ngày 04-12-2026; ADR-011 thay cơ sở chấm điểm của ADR-005 cho v1. Chưa đo chỉ số chất lượng.

## Trách nhiệm, hợp đồng và cấu trúc

`OwnedPlaceRanker.rank(candidates, context, configuration)->RankedPage` là Java thuần, không gọi DB/Redis/HTTP. Candidate có placeId ổn định, phiên bản nguồn/dataset, khoảng cách mét chính xác, tag/rating/giá/trạng thái mở cửa đã xác minh và hạn hiệu lực từng trường. Context có bán kính, ý định chuẩn hóa, điều kiện cứng, PreferenceSnapshot tùy chọn, evaluatedAt và K được yêu cầu. Config có phiên bản thuật toán, trọng số, m/C, chuẩn hóa và taxonomy. Các lớp: FeatureExtractor, DistanceStrategy, AdjustedRatingStrategy, WeightedRelevanceStrategy, ReasonAssembler; chọn qua một bảng mode, không tạo abstraction cho từng phép tính.

```mermaid
classDiagram
    class VerifiedCandidate
    class RankingContext
    class FeatureVector { value; known; eligible }
    class RankingStrategy { <<interface>> rank() }
    class DistanceStrategy
    class AdjustedRatingStrategy
    class WeightedRelevanceStrategy
    RankingStrategy <|.. DistanceStrategy
    RankingStrategy <|.. AdjustedRatingStrategy
    RankingStrategy <|.. WeightedRelevanceStrategy
    VerifiedCandidate --> FeatureVector
    RankingContext --> FeatureVector
    WeightedRelevanceStrategy --> FeatureVector
```

## Điều kiện cứng và ý nghĩa dữ liệu

Quy tắc thời gian hiện hành được làm rõ tại [LLD Discovery](02-discovery-module.md): `evaluatedAt` chỉ là `requestedVisitTime` cho lịch mở cửa, còn quyền nguồn, rating và giá hết hạn được xét tại `requestTime` do server chụp một lần. `atTime` quá khứ không tạo truy vấn lịch sử. Config xếp hạng ghi taxonomy version/hash phù hợp dataset; mismatch làm lỗi có kiểu, không dùng alias hiện hành để giải thích snapshot cũ. Taxonomy v1 bất biến, thay đổi ID/alias/display cần migration và duyệt mới; thử nghiệm determinism phải cố định snapshot, seed taxonomy, config, Clock và phiên bản code.

Catalog lọc bán kính chính xác, danh mục/loại tường minh, minRating/minCount, ngân sách và openNow **trước** ranking/ngưỡng ứng viên. Dữ kiện thiếu hoặc hết hạn không đạt điều kiện cứng đã yêu cầu. Danh mục là phân loại được xác nhận, không chứng minh có món trên thực đơn; khớp tên cũng không chứng minh món ăn. Giá là khoảng ước tính theo người, không bảo đảm hóa đơn. Trạng thái mở cửa được tính tại evaluatedAt từ lịch/ngoại lệ còn hiệu lực có ngưỡng, không cache cờ `open_now` như sự thật. Nhãn ăn kiêng là preference mềm, không bảo đảm an toàn dị ứng.

## Đặc trưng, chuẩn hóa và công thức

| Đặc trưng | Giá trị [0,1] | Điều kiện dùng / khi không biết |
|---|---|---|
| d khoảng cách | max(0,1-metres/radius) | Luôn đủ điều kiện và đã biết sau truy hồi không gian |
| r rating | (v*R + m*C)/(v+m)/5 | Luôn đủ điều kiện; chỉ biết khi R và count hợp pháp, cùng thang, còn hiệu lực, v>0; nếu không dùng 0,5 và báo thiếu |
| q văn bản | 1 khi tên/alias xác minh khớp chính xác sau chuẩn hóa; 0,8 khi chứa chuỗi; còn lại dùng trigram similarity | Chỉ dùng khi query không rỗng; sau truy hồi đã chuẩn hóa thì không có trạng thái chưa biết |
| p preferences | Trung bình mức khớp trên các nhóm ẩm thực/ăn kiêng được cung cấp | Chỉ dùng khi personalize=true và có nhóm hợp lệ; không khớp đã biết=0, khớp=1, thiếu tag địa điểm=0,5 |
| b ngân sách tùy chọn | 1 nếu priceMax xác minh≤ngân sách lưu; 0 nếu priceMin>ngân sách; giao nhau=0,5 | Chỉ dùng khi cá nhân hóa và có ngân sách lưu; thiếu giá=0,5 |
| o ngữ cảnh mở cửa | 1 mở, 0 đóng | Luôn đủ điều kiện; không biết/hết hạn=0,5 |

Trọng số ban đầu `d=.30,r=.25,q=.20,p=.15,b=.05,o=.05`. Bỏ đặc trưng **không đủ điều kiện** và chuẩn hóa lại theo tổng trọng số còn lại; **không** bỏ đặc trưng đủ điều kiện nhưng thiếu dữ liệu (nó nhận 0,5 và được công bố). `S=sum(w_i*x_i)/sum(w_eligible)`. `m=20,C=4.0` là prior baseline cho dữ liệu giả lập; nguồn thật cần thang rating so sánh được và prior được review. Không gộp rating của dataset không tương thích. Kiểm tra tham số từ chối NaN, trọng số âm/tất cả bằng 0 và prior sai. So sánh khoảng cách trước khi làm tròn lúc tuần tự hóa.

Thang khoảng cách/rating cố định giữ ổn định giữa các tập ứng viên. Min-max theo tập ứng viên có thể đảo thứ tự khi xuất hiện điểm cực trị không liên quan và chia cho 0 khi mọi giá trị bằng nhau nên không chọn. Z-score không bị chặn và phụ thuộc quần thể; sigmoid/log số review cần hiệu chuẩn/đặt phiên bản. Số review thô không phải xác suất phù hợp. `knownFeatureCount/eligibleFeatureCount` và `missingFeatures` chỉ mô tả bằng chứng; bỏ nhãn confidence LOW/MEDIUM/HIGH cũ. Giá trị trung tính có trọng số vẫn có thể ưu tiên dữ liệu thiếu hơn dữ liệu xấu đã biết; đánh giá theo nhóm thiếu dữ liệu thay vì che giới hạn này.

DISTANCE: mét chính xác tăng dần. RATING: rating Bayesian đã biết giảm dần, không biết xếp cuối. RELEVANCE: S giảm dần. Khi hòa: số review xác minh giảm dần (thiếu=-1), mét tăng dần, placeId ổn định theo thứ tự chữ. Comparator dùng giá trị double/decimal chưa làm tròn nhất quán; chỉ trả điểm làm tròn 6 chữ số và khoảng cách đến mét gần nhất. Chỉ trả score cho RELEVANCE. Lý do là template xác định dựa trên dữ kiện đóng góp đã biết, tối đa 3; không mô tả ẩm thực/ngân sách/giờ thiếu như lợi ích.

Cold start: personalize=false hoặc không có trường lưu áp dụng thì bỏ p/b, giữ query và khoảng cách/rating/giờ. Trả `personalizationApplied=false` và thông báo preferences rỗng. Không bịa lịch sử. Ghép theo nội dung là so tag tường minh này; mô hình cộng tác/học, exploration và diversity reranking tắt/P2 tới khi nhãn chứng minh giá trị tăng thêm. Thử nghiệm diversity MMR tương lai phải giữ điều kiện cứng và báo mất mát NDCG, không tự bật.

## Trình tự, giao dịch và tranh chấp

```mermaid
sequenceDiagram
    participant D as Discovery
    participant F as FeatureExtractor
    participant S as Strategy
    participant E as ReasonAssembler
    D->>F: ứng viên/ngữ cảnh/cấu hình bất biến
    F->>S: vector đặc trưng đủ điều kiện/đã biết
    S->>S: heap top-K + so sánh xác định
    S->>E: top-K và dữ kiện
    E-->>D: bản ghi có điểm, bằng chứng thiếu, phiên bản
```

Không có giao dịch hoặc trạng thái mutable dùng chung. Cấu hình là đối tượng bất biến đã xác minh, chuyển nguyên tử giữa các request; Redis không phải nguồn sự thật của cấu hình. F cố định, M≤5.000: thời gian O(MF+M log K), bộ nhớ O(MF+K) có ngưỡng. Tính điểm bằng SQL nhanh hơn chỉ là phương án benchmark, không phải thuật toán thứ hai thiếu đồng bộ. Top-K chính xác cần toàn bộ ứng viên đủ điều kiện; truy vấn dày trả lỗi tràn thay vì âm thầm mất quán xa nhưng phù hợp.

## Lỗi, cấu hình, test và nghiệm thu

Cấu hình triển khai sai làm readiness thất bại; bất biến candidate sai là lỗi nội bộ và tín hiệu telemetry, không tự đoán dữ liệu. Không có ứng viên trả `[]`. Các phiên bản: `relevance-owned-v1`, `distance-owned-v1`, `adjusted-rating-owned-v1`; cấu hình `rank-config-1`, chuẩn hóa `vi-fold-1`. Mọi đổi trọng số/prior/quy tắc thiếu/hòa/taxonomy phải đổi phiên bản.

T-RANK-01: giới hạn điểm, từ chối bán kính 0, khoảng cách đơn điệu khi dữ kiện khác cố định, Bayesian giảm thiên lệch rating ít review, hòa điểm ổn định, rating/count chưa biết, đặc trưng tắt và từ chối NaN. T-RANK-02: cá nhân hóa/cold start cho khách và lý do đúng 100% dữ kiện. T-RANK-03: cùng phiên bản/thời điểm/đầu vào lặp lại cho kết quả giống nhau. T-EVAL-01 dùng nhãn/ablation độc lập, không lấy đầu ra mong đợi từ cùng hàm tính điểm; xem [kế hoạch đánh giá](../../engineering/recommendation-evaluation.md).
