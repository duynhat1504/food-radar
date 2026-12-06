# Tích hợp Google Places và cổng kiểm soát chi phí

Trạng thái: **Accepted** cho thiết kế kiểm soát v1 ngày 04-12-2026; đã rà soát tài liệu chính thức ngày 2026-12-01. Chưa bật thanh toán, lấy khóa, tạo dự án hay gọi API thật. Ranh giới nguồn dữ liệu của ADR-004 được giữ nguyên; ADR-012 bổ sung bước xét duyệt yêu cầu bền vững.

## Cấu hình yêu cầu tối thiểu

| Phương thức | FieldMask cố định | Gói cần xác minh trên tài khoản thực tế |
|---|---|---|
| Nearby / Text | places.id,places.displayName,places.googleMapsUri,places.attributions | Search Pro |
| Details | id,displayName,googleMapsUri,attributions | Details Pro |
| Trường đánh giá tùy chọn | thêm rating/userRatingCount với tiền tố places cho Search | Enterprise; **tắt** cho đến khi duyệt ngân sách riêng |

Không dùng ký tự đại diện hay cho client chọn trường. Chi phí phụ thuộc vào gói cao nhất được yêu cầu và quy tắc của tài khoản, không chỉ số lượng trường. Tham khảo [định nghĩa trường](https://developers.google.com/maps/documentation/places/web-service/data-fields) và [bảng giá](https://developers.google.com/maps/billing-and-pricing/pricing); giá công bố toàn cầu không phải ngân sách đã duyệt. Ví dụ số cũ đã bỏ để tránh dùng giá lỗi thời làm hằng số lập kế hoạch. Khi bật dịch vụ thật, người phụ trách ghi lại tiền tệ, thuế/khu vực tài khoản, hạn mức miễn phí, đơn giá SKU, quota và ngày kiểm tra trong bảng chi phí.

Công thức: ước tính tháng = tổng theo SKU của (đơn giá theo gói × số sự kiện tính phí / 1000), xét mức miễn phí/gói trên tài khoản thật, cộng hạ tầng ngoài Places và thuế. Ghi riêng Nearby/Text/Details và cấu hình trường tùy chọn. Giới hạn lượt gọi theo ngày/tháng được suy ra thận trọng từ ngân sách duyệt và đơn giá cao nhất áp dụng; các giới hạn tại ứng dụng không bảo đảm hóa đơn cuối cùng khi còn dự án/khóa khác hoặc giá thay đổi.

## Các lớp kiểm soát và cách xử lý lỗi

Giới hạn client trả `429` khác với giới hạn lưu lượng toàn cục của nhà cung cấp và ngân sách chi phí bền vững trả `503`. Redis Lua kiểm soát các đợt tăng đột biến; `provider_budgets` trong PostgreSQL đặt chỗ ngân sách `DAY` và `MONTH` theo giao dịch nguyên tử trước khi gọi HTTP. Thiếu cấu hình, limiter/cơ sở dữ liệu không sẵn sàng, vượt trần hoặc tắt nhà cung cấp đều từ chối yêu cầu. Không hoàn lại lượt gọi khi timeout/crash không rõ kết quả; không tự động gọi lại Google; tối đa một lần Search hoặc Details cho mỗi hành động người dùng. Giới hạn HTTP pool/bulkhead tại ứng dụng; quota trên console và công tắc ngắt của người phụ trách là lớp bảo vệ thêm. Cảnh báo thanh toán chỉ cảnh báo, không phải điểm dừng chi tiêu cứng. Xem [thiết kế Redis](../architecture/lld/13-redis-design.md).

## Danh sách kiểm tra trước khi bật dịch vụ thật (chưa thực hiện)

Người phụ trách chọn tài khoản/dự án và duyệt thử nghiệm có thể phát sinh phí; kiểm tra điều khoản khu vực thanh toán và trường hợp sử dụng, khóa server bị giới hạn cùng API/egress/ứng dụng được phép, giới hạn backend đã thử nghiệm, quota nhà cung cấp thấp nhất khả thi, bảng SKU và cảnh báo. Rà soát Điều khoản/Quyền riêng tư, yêu cầu ghi nguồn trên danh sách, logo hoặc bản đồ Google, ghi nguồn của bên thứ ba, quyền sử dụng dữ liệu và việc không lưu cache/tạo dữ liệu phái sinh từ nội dung Google. Không giả định hỗ trợ kỹ thuật có thể cấp ngoại lệ pháp lý. Cổng duyệt giao diện bản đồ/danh sách công khai tách biệt với việc backend stub chạy thành công.

Chỉ sau đó mới chạy [script smoke test có giới hạn](../../scripts/google-places-smoke.ps1) với `-IUnderstandMayBeBilled -MaxCalls 3`: tối đa một Nearby, một Text, một Details nếu có ID; không retry hay ghi payload vào log. Không dùng API thật cho load test. Kiểm tra khả năng tương thích script/PowerShell trước khi chạy. Ghi riêng lệnh đã che thông tin nhạy cảm, thời gian, phương thức, trạng thái, thời lượng, số lượt gọi và bằng chứng SKU/thanh toán thực tế; chỉ có HTTP `200` không chứng minh được chi phí hoặc quyền sử dụng. Không đưa khóa hoặc nội dung thô từ nhà cung cấp vào báo cáo/repo.
