# Tình huống kỹ thuật — kế hoạch thu thập bằng chứng

Trạng thái: **Đã lên kế hoạch, chưa thực hiện**. Đây là các câu chuyện phỏng vấn cần đạt qua triển khai. Không bịa sự cố, nút thắt hoặc cải thiện. Mỗi câu chuyện hoàn tất phải ghi bối cảnh/vấn đề, giả thuyết, phương án, quyết định, commit triển khai, lệnh tái lập, bằng chứng trước/sau, đánh đổi, giới hạn và kết luận. Ghi cả kết quả không đạt.

| Tình huống | Vấn đề/giả thuyết và phương án | Triển khai / bằng chứng cần thu | Đánh đổi và giới hạn tuyên bố |
|---|---|---|---|
| 1. Ranh giới module | Import/SQL xuyên module có thể làm modular monolith xấu đi; service dùng chung truyền thống so với contract/service tách riêng | Fixture phụ thuộc sai cố ý làm Modulith/ArchUnit thất bại, đồ thị đúng đạt, review chủ bảng; P1 | Test package không phát hiện mọi SQL xuyên module; chưa chứng minh scale |
| 2. Race refresh | Refresh/replay đồng thời có thể cấp trạng thái trùng hoặc rollback thu hồi; CAS so với khóa/grace | Session PostgreSQL độc lập/barrier, replay 401 nhưng family đã thu hồi, race logout/delete; P2 | Replay chặt có thể buộc đăng nhập lại khi mất phản hồi; đo chi phí khóa user nóng |
| 3. Tối ưu không gian | Quét rộng có thể chi phối truy vấn bán kính; Haversine/SQL/PostGIS/GiST/xếp hạng ứng dụng so với SQL | Cùng dataset/query trước và sau GiST, EXPLAIN ANALYZE BUFFERS, phân vị/CPU/mạng/kích thước chỉ mục/tính đúng; P4/P10 | Khi độ chọn lọc thấp có thể nên seqscan; chưa đo thì không tuyên bố; nêu rõ mất recall nếu dùng KNN |
| 4. Kỹ thuật Redis | Dựng chi tiết địa điểm phổ biến lặp việc DB; cache-aside theo phiên bản so với tắt cache; limiter cục bộ so với chung | Cache OFF/ON với cùng hỗn hợp nóng/lạnh, số lần dựng/CPU DB/p50/p95/p99/thông lượng/RAM/độ cũ; test bucket/reset trên hai instance; P6/P10 | Thêm truy vấn metadata và chi phí Redis; tắt cache nếu không có lợi ích đáng kể |
| 5. Nhập liệu bền vững | Nhập đồng bộ dài giữ request/tài nguyên và mất tiến độ khi crash | Benchmark prototype đồng bộ có kiểm soát so với job 202 + thông lượng chunk, hai worker/lease/checkpoint/kill recovery; P3/P8/P10 | Độ trễ 202 không phải thời gian hoàn tất; snapshot tốn đĩa, DB vẫn là điểm lỗi chung |
| 6. Cô lập provider và nút thắt | Provider chậm có thể chiếm permit/pool; gọi ngây thơ so với ngưỡng/deadline/circuit | WireMock tạo bão trễ/quota/5xx trước/sau bảo vệ với owned/auth đồng thời, inflight/thread/p95/lỗi/khôi phục/số cuộc gọi; P7/P10 | Từ chối có chủ ý là cơ chế bảo vệ, không phải mọi request đều thành công; không load test Google thật |

Tình huống 3–6 là bốn nghiên cứu tối ưu bắt buộc. Trước thử nghiệm, cố định giả thuyết/baseline; đổi một yếu tố, lặp 3 lần độc lập và giữ đầu ra thô/hash môi trường. Baseline prototype cố ý không an toàn phải ghi là thử nghiệm, cô lập khỏi mã phát hành và không nhận là sự cố production đã xảy ra. Chỉ điền “kết quả đo” khi có số liệu và độ bất định; hiện cả sáu đều **NOT_RUN**.

Tình huống tùy chọn: dữ liệu thiếu/ablation trong ranking, tuning pool connection, batch so với COPY, rút quyền nguồn, restore/đối chiếu xóa, triển khai worker riêng. Mỗi tình huống cần bằng chứng và ước tính riêng; không thêm broker chỉ để có câu chuyện.
