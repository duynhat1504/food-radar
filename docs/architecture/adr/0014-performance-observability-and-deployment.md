# ADR-014: Thiết kế hiệu năng và vận hành dựa trên bằng chứng

- Trạng thái: **Accepted** — chủ dự án chấp thuận ngày 04-12-2026; đề xuất lập ngày 01-12-2026.
- Liên hệ: bổ sung ADR-001/003/006; cho phép vai trò worker riêng, không chuyển sang microservices.

## 1. Bối cảnh
Repo chưa có bằng chứng chạy thật. Portfolio có giá trị cần phép đo lỗi, hiệu năng và khôi phục tái lập được.
## 2. Vấn đề
Một giá trị độ trễ trung bình hoặc thông lượng không ghi môi trường không chứng minh năng lực tải hay độ bền.
## 3. Yếu tố quyết định
Tái lập được, chi phí thấp, lỗi có ranh giới, vận hành dễ hiểu và tuyên bố trung thực.
## 4. Phương án đã xét
Một VM/Compose; DB/cloud managed; Kubernetes/microservices; trace mọi thứ hay metric trước; Terraform ngay hay sau.
## 5. So sánh
Compose đủ cho kiểm thử portfolio có kiểm soát nhưng không tạo HA. Managed DB giảm công bảo trì với chi phí cần báo giá. Kubernetes thêm orchestration khi chưa có workload tương ứng. Metric/log cho thấy phần lớn nút thắt đầu tiên; trace lấy mẫu giúp nối luồng async về sau. Terraform hữu ích khi đã chọn nhà cung cấp và topology.
## 6. Quyết định
Bắt đầu với Compose cục bộ và một artifact. Thêm metric, che dữ liệu và deadline ngay ở luồng đầu tiên. Kiểm thử hai API replica cộng một worker trên PostgreSQL/Redis dùng chung trước Cấp 2. Dùng Actuator/Micrometer/Prometheus/Grafana; xuất OpenTelemetry ở P9. Chỉ triển khai demo cloud trong giai đoạn thực thi với tài nguyên/chi phí được chủ dự án chấp thuận.
## 7. Lý do
Bằng chứng được tạo từ luồng chạy được và ranh giới lỗi thực tế. Một người vận hành nên chọn topology nhỏ cùng bài diễn tập restore, thay vì tuyên bố scale chưa được chứng minh.
## 8. Hệ quả
Ghi phần cứng/container/JVM/pool/cấu hình/hash dataset, mức dùng tài nguyên của bộ tạo tải, phân vị và lỗi theo loại. Mọi tối ưu giữ số liệu trước/sau; lưu cả thí nghiệm không đạt.
## 9. Đánh đổi
Một DB/host vẫn là điểm lỗi duy nhất. Test nhiều replica trên cùng host chỉ chứng minh phối hợp, không chứng minh sẵn sàng cao. Quan sát hệ thống tốn lưu trữ/CPU và tăng cardinality; hạn chế nhãn và lấy mẫu.
## 10. Lưu ý triển khai
Xem [benchmark](../../engineering/performance-benchmark-plan.md), [quan sát](../../operations/observability-plan.md), [runbook](../../operations/deployment-runbook.md). API/worker có pool và mức song song riêng. Sức khỏe nhà cung cấp bên ngoài không quyết định readiness toàn hệ thống. Migration theo expand/contract với một runner. Restore backup phải đối chiếu các lần xóa dữ liệu.
## 11. Tiêu chí kiểm chứng
T-PERF-01..04, T-OBS-01 và T-OPS-01: mục tiêu trong môi trường kiểm soát, không bỏ lượt tại tải đạt chuẩn, cô lập lỗi, che dữ liệu đầy đủ, restore và đo RPO/RTO. Không load test Google thật.
## 12. Điều kiện xét lại
Nút thắt đo được vượt máy đã chọn, mục tiêu khôi phục buộc dùng managed recovery/HA, hoặc drift triển khai làm IaC hữu ích. Ghi chi phí và bằng chứng trước khi tăng topology.
