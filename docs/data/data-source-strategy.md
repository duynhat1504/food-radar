# Chiến lược bộ dữ liệu và cổng kiểm tra nguồn gốc

Trạng thái: **Accepted** cho chiến lược ngày 04-12-2026, ADR-010. Đã rà soát chính sách chính thức ngày 01-12-2026; xem [bằng chứng nguồn](../engineering/technology-and-source-review.md). Chưa mua, nhận hoặc phê duyệt giấy phép/bộ dữ liệu nhà hàng thật.

## Ba chế độ hoạt động

1. Demo portfolio: bản ghi giả lập được tạo độc lập, nguồn/provider SYNTHETIC tường minh và thông báo hiển thị, namespace DB/Redis cô lập, seed và đồng hồ cố định. Demo chạy toàn luồng nhập/tìm/xếp hạng, không khẳng định đây là quán thật, độ bao phủ hay mức phù hợp cho người dùng thật.
2. Kiểm thử riêng tư: văn bản cấp quyền từ đối tác/chủ sở hữu nêu cách xử lý, đánh giá, thời hạn lưu và người được truy cập. Môi trường PRIVATE, xác thực ở ranh giới triển khai, không xuất công khai.
3. Phát hành công khai: dữ liệu thật hợp pháp, review quyền/ghi công/riêng tư, bằng chứng độ mới/bao phủ và quy trình rút quyền. OWNED_DATA không thể chọn dataset giả lập; backend kiểm tra cả loại nguồn và môi trường, không chỉ banner UI.

## So sánh nguồn và vòng đời

| Nguồn | Giấy phép / xuất xứ | Quyền sử dụng, sửa đổi, phân phối | Chất lượng/độ mới | Nhập/cập nhật/lưu giữ và rủi ro |
|---|---|---|---|---|
| FoodRadar tự thu thập | Người thu thập/ngày/bằng chứng từng trường; chủ dự án xác nhận quyền thu thập | Chỉ lọc/xếp hạng/cache riêng khi thỏa thuận cho phép; không mặc định được phân phối lại | Độ bao phủ nhỏ; ghi rõ chu kỳ kiểm tra và trường hết hạn | Operator nhập snapshot toàn phần; ban đầu review dữ kiện tùy chọn mỗi 30 ngày, cho hết hạn theo `valid_until`; rút quyền sẽ tắt nguồn |
| Nhà hàng/đối tác cung cấp | Văn bản cấp quyền, danh tính/thẩm quyền bên cung cấp, checksum file gốc, xuất xứ từng trường | Cấp quyền riêng cho lưu tọa độ, xếp hạng, cache, hiển thị demo/công khai, đánh giá, sửa và phân phối tiếp | Giá/giờ có thể lạc hậu hoặc bị tô hồng; kiểm tra tọa độ/khoảng và lấy mẫu kiểm toán | Export có phiên bản, quy trình thay đổi, đầu mối và SLA rút quyền; chỉ lưu tới hết thời hạn cấp quyền |
| OpenStreetMap | ODbL, ghi công người đóng góp, ngày/bbox/URL/hash bản trích, ID+version của node/way/relation | Có thể sao chép/chỉnh sửa với nghĩa vụ; DB dẫn xuất/sử dụng công khai cần review; không tự gộp với dữ liệu đối tác không tương thích | Tọa độ/tag thường hữu ích; rating/giá chưa rõ, giờ/ẩm thực thiếu; không tự tạo trường | Chỉ dùng bản trích xuất vùng được phép và snapshot/diff sau khi có kế hoạch parser; dataset/ghi công riêng; Nominatim công khai không dùng thu thập POI |
| Dataset mở/công khai có tên | Phải xác định dataset/version/license cụ thể và quyền từ nguồn gốc; chữ “công khai” chưa đủ | CC0/CC-BY/ODbL khác nhau; đánh giá ghi công, phân phối lại, quyền DB, thông tin cá nhân và tương thích | Chưa rõ tới khi kiểm toán trường; loại nguồn mơ hồ hoặc bản dump dẫn xuất Google | Chưa chọn dataset; tắt nguồn tới khi đăng ký bằng chứng; không phê duyệt dữ liệu mở chung chung |
| Dữ liệu giả lập độc lập | Dự án sở hữu generator, hash seed/code/config; không dùng tên/tọa độ/review Google làm seed | Test/demo/benchmark nội bộ; phân phối theo giấy phép dự án; nêu rõ là hư cấu | Điều khiển phân phối/tỷ lệ thiếu; không suy ra relevance/bao phủ/độ mới thật | Tạo lại bằng seed cố định; giữ fixture có phiên bản và công thức sinh; không nhập vào PUBLIC |
| Google Places | ID/hiển thị theo điều khoản từng tài khoản | Theo chính sách dự án chỉ discovery trong vòng đời request; không nhập catalog, ranking, seed giả lập, ML hay cache nội dung | Kết quả thật của provider nhưng có giới hạn; không phải catalog độc lập | Một lần thử, không lưu payload; yêu thích chỉ lưu ID mờ; cổng live/tài khoản/ghi công riêng |

Nghĩa vụ OSM dựa trên [bản quyền OSM](https://www.openstreetmap.org/copyright). [Chính sách Nominatim công khai](https://operations.osmfoundation.org/policies/nominatim/) giới hạn sử dụng và cấm thu thập POI có hệ thống; FoodRadar không dùng dịch vụ đó để nhập liệu hay autocomplete. Nghĩa vụ với DB dẫn xuất/kết hợp phải được xác định theo cách ghép và sử dụng thực tế trước khi công bố. Tách dataset giúp review nhưng không tự tạo ngoại lệ pháp lý.

## Bản ghi nguồn bắt buộc và kiểm tra trước công bố

Chủ dự án đăng ký loại nguồn, URL cấp quyền/hash SHA256 bằng chứng, quyền lưu/hiển thị/dẫn xuất/cache/đánh giá/phân phối, trường được cấp, môi trường/khu vực cho phép, ngày hết hạn, ghi công và thời hạn lưu. Không tin trường `approved` do người gọi nhập liệu gửi lên. Catalog so mỗi phiên bản dataset với sổ này lúc tạo/công bố và kiểm tra trạng thái/hạn quyền trước khi phục vụ.

Xuất xứ từng trường gồm ID bản ghi ngoài, thời điểm quan sát, trường nguồn, phiên bản biến đổi/chuẩn hóa, tham chiếu bằng chứng và `valid_until` khi thích hợp. Không giữ payload thô vô thời hạn; file bằng chứng hạn chế để ngoài repo công khai. Tọa độ/giấy phép/tên là bắt buộc. Rating tùy chọn cần thang 0..5 được công bố và số lượng >0; thiếu/không hỗ trợ thì null. Giá phải là khoảng ước tính VND theo người và có hạn; giờ mở cửa cần múi giờ và lịch/ngoại lệ được xác nhận. Khoảng sai, taxonomy không rõ hoặc bản trùng mâu thuẫn làm snapshot bị từ chối; không đoán.

Tạm hoãn khử trùng giữa nhiều nguồn. Trong một dataset, `externalId` ánh xạ UUID ổn định; bản giống hệt lặp trong cùng snapshot được đếm, bản mâu thuẫn làm thất bại. Một quán xuất hiện ở dataset đối tác và OSM vẫn là hai bản cho tới khi có chính sách quyền và gộp. Nhờ vậy không gán sai giấy phép của một nguồn cho mọi trường sau khi gộp.

Báo cáo chất lượng trước công bố gồm số hợp lệ/sai/trùng, phân phối tọa độ, mức đầy đủ trường bắt buộc, tỷ lệ thiếu và độ mới trường tùy chọn, độ bao phủ taxonomy, phân phối rating thưa và mẫu bằng chứng nguồn. Gợi ý công khai cần đánh giá độc lập và công bố độ bao phủ thấp; được phép dùng dữ liệu chưa chứng minh sản phẩm hữu ích.

## Rút quyền và lưu giữ

### Ba cỡ dữ liệu khác nhau

Development: khoảng 1.000 địa điểm synthetic từ seed cố định cho smoke/demo. Functional import: tối đa 50.000 dòng/artifact, 100 MiB và 16 KiB/dòng theo API; đo lease, checkpoint, retry, validation và công bố nguyên tử. Performance benchmark: 1.000/10.000/100.000 địa điểm, 1.000.000 tùy chọn, nạp bằng **bulk seeder riêng chỉ trong môi trường test/benchmark cô lập** với seed xác định, constraints/provenance và dataset version hợp lệ; không nối đường seeder vào production hoặc dùng nội dung Google. Bulk load throughput không chứng minh import API/worker throughput; đo riêng import API, worker, seeder, SQL và search HTTP. Kết quả benchmark chưa chạy.

Rút quyền nguồn chặn lượt đọc mới và công bố nhập liệu từ DB chính; lượt đọc đang chạy có thể hoàn thành trong deadline 4 giây. Xóa phiên bản cache và bản ghi liên quan theo hạn xóa trong giấy phép; TTL≤330 giây không thay thế chính sách rút quyền vì kiểm tra có thẩm quyền chặn phục vụ mới ngay. Mặc định giữ snapshot đã nghỉ 7 ngày ở private/demo; điều khoản nguồn có thể rút ngắn tới 0. Chỉ giữ hash kiểm toán/bằng chứng quyết định không chứa nội dung khi hợp pháp. Chủ dự án ký quyết định phát hành công khai; công việc giả lập tiếp tục độc lập.
