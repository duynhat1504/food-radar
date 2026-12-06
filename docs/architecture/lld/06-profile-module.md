# LLD 06 — Hồ sơ, tùy chọn và xóa tài khoản

Taxonomy v1 là seed bất biến trong suốt v1 (đã được chủ dự án phê duyệt ngày 06-12-2026); ID đã dùng không hard-delete/tái dùng. GET giữ ID cũ đã deprecate để người dùng có thể sửa; PUT chỉ nhận ID hiện hành và không tự đổi nghĩa. Profile không tự remap preference qua taxonomy version. Test dự kiến xác minh ID không hợp lệ/deprecate, danh sách cũ và race cập nhật.

Trạng thái: **Accepted v1** ngày 04-12-2026, ADR-015. Giữ các bất biến bảo mật của identity; path HTTP và cơ chế tránh ghi đè preferences thay đổi.

## Trách nhiệm, đầu vào/đầu ra và interface

`profile.api` sở hữu getMe/deleteMe/getPreferences/putPreferences. `PreferenceReader.read(currentUserId)->PreferenceSnapshot` là contract duy nhất discovery được gọi. Identity trả AccountSummary, không trả entity. Preferences lưu mảng tối đa 20 ID taxonomy ẩm thực/ăn kiêng khác nhau (mỗi ID tối đa 40 ký tự), maxBudgetVnd tùy chọn 0..10000000 và version phía server. ID taxonomy lạ trả 400; trường thiếu trong PUT được đặt lại thành mảng rỗng/null. Không lưu GPS hoặc trường Google.

## Dữ liệu, thuật toán và trình tự

GET khi chưa có hàng trả đối tượng rỗng phiên bản 0 và ETag `"0"`. PUT cần `If-Match` chứa đúng một số nguyên trong dấu nháy kép; thiếu trả 428, sai định dạng 400, khác phiên bản 412. Trong khóa vòng đời user, so DB version, upsert version+1 và trả ETag mới. Không cache preferences: request cá nhân hóa tiếp theo đọc giá trị đã commit. Phản hồi riêng tư dùng `Cache-Control: no-store`.

```mermaid
sequenceDiagram
    actor U as Người dùng
    participant P as Profile
    participant I as Identity
    participant DB as PostgreSQL
    U->>P: PUT preferences + If-Match
    P->>I: khóa user đang hoạt động
    P->>DB: so phiên bản, thay trường, tăng version
    DB-->>P: snapshot đã commit
    P-->>U: 200 và ETag mới, hoặc 412
```

## Giao dịch, tranh chấp và xóa

Điều phối xóa mở giao dịch REQUIRED qua proxy: khóa user đang hoạt động qua identity; favorites xóa các tham chiếu; ingestion tách ID operator/quyền sở hữu khỏi job/artifact còn lưu; xóa preferences; identity thêm hàng `deletion_receipts` tối thiểu rồi xóa refresh token, family và user. FK RESTRICT phát hiện khi bỏ sót bước dọn. Không dùng REQUIRES_NEW hoặc phụ thuộc HTTP/Redis. Mọi lỗi rollback. Trả 204 sau khi DB chính commit; JWT cũ bị từ chối ở request kế tiếp khi kiểm tra DB. Request đã xác thực trước đó có thể hoàn thành; không hứa hủy hồi tố.

Sau khi job được cho phép lúc tạo, worker không phụ thuộc phiên của operator đã xóa; quyền nguồn được kiểm tra lại lúc công bố. Identity đã xóa không thể poll/retry. Chủ dự án có quyền cao xử lý công việc lỗi còn lưu qua quy trình offline có kiểm toán, không tạo đường vòng admin công khai. Xóa khỏi backup theo [chính sách riêng tư](../../data/data-and-privacy.md).

## Lỗi, cấu hình và test

401 phiên sai, 400 xác nhận/trường sai, 412 phiên bản cũ, 428 thiếu điều kiện, 503 DB không sẵn sàng, 500 rollback bất ngờ. Khóa user chung cố ý tuần tự hóa ghi; benchmark user nóng trước khi nới lỏng. T-PREF-01 kiểm tra hai PUT cùng ETag cho một 200/một 412; T-DELETE-01 tiêm lỗi từng bước dọn, xác nhận không xóa một phần và tranh chấp với favorite/refresh/tạo import; T-SEC-01 kiểm tra cô lập hai người dùng và không rò cache riêng tư. Nghiệm thu dựa trên trạng thái DB sau commit, không chỉ số lần gọi Mockito.
