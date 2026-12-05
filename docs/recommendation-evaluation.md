# Quy trình đánh giá gợi ý

Fixture tái lập phải ghi seed taxonomy/hash, dataset version còn giữ, ranking config, code revision và injected Clock; sau cleanup snapshot không hứa tái lập lịch sử. Benchmark bulk seeder chỉ đo nạp fixture/SQL/search riêng; không gọi đó là thông lượng import worker. `atTime` quá khứ chỉ đánh giá lịch trên snapshot hiện hành, không được dùng để đánh giá quyền nguồn hoặc độ mới rating/giá.

Trạng thái: **Accepted v1** cho phương pháp đánh giá ngày 04-12-2026, ADR-011. Chưa có kết quả relevance/chất lượng người dùng quan sát được. Chỉ dùng dữ liệu owned/được cấp quyền hoặc giả lập độc lập; không dùng nội dung Google làm đầu vào ranker, nhãn, dữ liệu huấn luyện hay seed giả lập.

## Tách tính đúng, truy hồi và mức phù hợp với người dùng

Tính đúng synthetic: bất biến bán kính/bộ lọc cứng, trường thiếu, tính xác định, giới hạn điểm, Bayes giảm thiên lệch, cold start và lý do đúng dữ kiện. Fixture có thể ghi điều kiện mong đợi nhưng không được tạo “sở thích chuẩn” bằng chính hàm tính điểm đang kiểm tra. Báo đây là tính đúng, không gọi là độ chính xác gợi ý.

Truy hồi: so tập ứng viên và top-K cuối với toàn bộ dataset đủ điều kiện dưới nguồn/phiên bản/query/thời điểm cố định. CandidateRecall@M = số mục đủ điều kiện có nhãn phù hợp được lấy / toàn bộ mục đủ điều kiện có nhãn phù hợp trong corpus tham chiếu. Mức trùng top-K với oracle xếp hạng chính xác đo mất mát do cắt ứng viên, không phải relevance. Ngưỡng mặc định chính xác trả 422 ở 5001; nearest100/500/1000/5000 chỉ là thí nghiệm offline, không giấu mục bị loại.

Pilot relevance thực (chỉ khi có dataset được phép): đăng ký trước ít nhất 30 nhiệm vụ query/ngữ cảnh, mỗi nhiệm vụ tối đa 200 địa điểm đủ điều kiện để chấm toàn bộ corpus nhỏ. Bao gồm nhiều bán kính, ý định ẩm thực, ngân sách, cold start và nhóm thiếu dữ liệu. Hai người chấm độc lập hiểu nhiệm vụ, xem dữ kiện hợp pháp và ý định user đã khai, không thấy điểm hay thứ tự strategy. Mức 0 không phù hợp, 1 yếu, 2 tốt, 3 rất tốt; mức≥2 là relevant nhị phân. Xáo thứ tự ứng viên, phân xử bất đồng riêng, ghi mức thống nhất và hướng dẫn người chấm. Chỉ chủ dự án chấm thì phải ghi pilot một người, không gọi là đánh giá độc lập thuật toán mình viết.

Với corpus lớn, gộp đầu ra của mọi baseline + mẫu ngẫu nhiên + ứng viên đối kháng, ghi tỷ lệ đã chấm. Recall trên tập chấm thiếu không phải Recall toàn corpus; báo recall trên judged pool kèm giới hạn hoặc để Recall không có. Cố định nhãn trước tuning; chia theo query/ngữ cảnh user và nhóm địa điểm gần trùng, ví dụ 60% development/20% validation/20% held-out. Mẫu nhỏ chỉ cho bằng chứng thăm dò, không suy ra toàn dân số. ID người chấm giả danh, quyền/thời hạn lưu có ghi; công việc này không tự nhắn tin mời người chấm.

## Chỉ số và định nghĩa

| Chỉ số | Định nghĩa và trường hợp rỗng/thiếu |
|---|---|
| Precision@K | Số relevant trong K vị trí đầu / K, K=5/10/20; ít kết quả thì đệm như không relevant, đồng thời báo phân phối số kết quả |
| Recall@K | Relevant trong K đầu / tất cả relevant đủ điều kiện trong tham chiếu chấm đủ; mẫu số 0 thì loại và báo số trường hợp |
| NDCG@K | DCG=sum((2^grade-1)/log2(rank+1)); chia DCG lý tưởng cùng nhiệm vụ; lý tưởng 0 thì loại/báo số lượng |
| MRR | Nghịch đảo vị trí đầu tiên có grade≥2; 0 nếu không có; dùng cho ý định tìm một nơi, không dùng mọi nhiệm vụ gợi ý |
| Độ bao phủ ứng viên | Số ứng viên đủ điều kiện được lấy / số đủ điều kiện tham chiếu; item coverage = số nơi duy nhất được gợi ý / corpus đủ điều kiện; ghi rõ phạm vi |
| Tính đúng bộ lọc cứng | Số vi phạm / số mục trả, yêu cầu 0; kiểm tra cả mục bị loại sai theo oracle |
| Đa dạng | Số danh mục và mức khác nhau từng cặp tập category tại K; báo category chưa biết riêng |
| Cold start | Cùng chỉ số khi không preferences/không rating/địa điểm mới; không rò dữ liệu warm start giả |
| Tính xác định | Cùng phiên bản/ngữ cảnh/thời điểm cho thứ tự/điểm giống nhau, yêu cầu 100% trên fixture lặp |
| Độ trễ | p50/p95/p99 và RAM của truy hồi/tính đặc trưng/ranking/toàn luồng; ghi ngưỡng dataset/ứng viên |
| Chịu thiếu dữ liệu | Kiểm soát thiếu 0/10/40% trường, mục sai vượt điều kiện cứng phải 0; phân nhóm relevance/completeness |

Không âm thầm gán grade 0 cho mục chưa chấm. Báo độ bao phủ nhãn và loại query chưa chấm đủ hoặc đưa khoảng nhạy cảm. Completeness số đặc trưng biết/đủ điều kiện không phải confidence hay P(user thích nơi đó).

## Baseline, ablation và độ nhạy

So DISTANCE, Bayesian RATING, RELEVANCE chỉ theo request, RELEVANCE cá nhân hóa, text-only tùy chọn và diversity thử nghiệm. Cố định tập ứng viên trước để cô lập tác động tính điểm; thay đổi truy hồi trong thí nghiệm riêng. Bỏ từng họ đặc trưng (rating,text,preferences,budget,opening) và chuẩn hóa lại trọng số đủ điều kiện theo LLD-04. Nhiễu từng trọng số baseline ±10/25% và chuẩn hóa lại, m=5/20/50, prior rating lấy từ phần train hợp pháp; so giá trị thiếu 0,5 với phương án thận trọng đã mô tả. Không tune trên nhãn held-out. Ghi vị trí đổi, Kendall correlation/top-K overlap và NDCG đổi theo ngữ cảnh.

Đánh giá ứng viên tốt nhất trên held-out một lần sau khi khóa quy trình; bootstrap theo query có cặp 1000 lần lấy mẫu với seed cố định cho khoảng ước lượng nếu mẫu đủ, báo kết quả thô từng query. Tiêu chí tạm: cá nhân hóa không làm giảm đáng kể NDCG trung bình held-out (biên 0,02 cần chủ dự án review) và cải thiện nhóm có preferences, vẫn 0 vi phạm điều kiện cứng và trong ngân sách độ trễ. Nếu độ bất định bao gồm cả lợi/hại, giữ baseline đơn giản và thu thêm nhãn. Không tuyên bố ý nghĩa thống kê từ mẫu quá nhỏ.

## Bằng chứng và phát hành

Báo dataset/quyền/hash/phiên bản, mẫu/hướng dẫn gán nhãn, mức độc lập/thống nhất người chấm, phép chia/seed, độ bao phủ ứng viên, điểm mọi baseline kèm độ bất định, lỗi và giới hạn. Gợi ý công khai cần review độ mới từng nguồn/trường và nhãn độc lập; Cấp 2 chỉ synthetic có thể trình bày cơ chế thuật toán/công cụ đánh giá với cổng chất lượng ngoài đời còn **OPEN**. A/B/save/click online là việc tương lai cần đồng thuận, kế hoạch mẫu/power, cô lập thí nghiệm và xóa dữ liệu; không mặc định tạo bảng `user_interactions`.
