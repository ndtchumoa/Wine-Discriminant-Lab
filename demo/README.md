# Wine Discriminant Lab · Demo v1.0.0

Bản trình duyệt dùng dữ liệu Wine và các bảng đã lưu từ M1–M6. Bảy màn hình cho phép xem từng quan sát, lọc dữ liệu, đổi phép chiếu, so sánh mô hình, tìm tổ hợp, dự đoán và mô phỏng chi phí.

## Chạy ngoại tuyến

Giải nén toàn bộ `wine-discriminant-demo-v1.0.0.zip` rồi mở `index.html` bằng Chrome hoặc Edge. Giữ các tệp trong cùng thư mục. Dữ liệu nhập và phép tính được xử lý trong trình duyệt. Tải báo cáo Markdown từ thanh công cụ. Các liên kết đến mã nguồn và giấy phép trực tuyến cần mạng.

## Tạo lại từ mã nguồn

Từ thư mục gốc của repo, dùng Python 3.12, uv và Node.js 24 để chạy kiểm thử đối chiếu JavaScript.

```bash
uv sync --locked --python 3.12
uv run --locked python -m demo.build
uv run --locked python -m pytest -q
```

Mở `dist/pages/index.html` để xem bản vừa tạo. Tệp ZIP và SHA256SUMS.txt nằm ở `dist/`. Lệnh build chỉ đóng gói danh sách tệp cho phép, không đưa mã Python, thư mục môi trường hay cấu hình máy cá nhân vào bản phát hành.

## Phiên bản và phạm vi

- Phiên bản demo độc lập với phiên bản gói Python. Thẻ đầu tiên là `demo-v1.0.0`. Tăng số cuối khi sửa lỗi, số giữa khi thêm chức năng tương thích và số đầu khi thay đổi không tương thích.
- Dùng cùng một bản dựng cho GitHub Pages và ZIP. Workflow Pages triển khai khi đẩy thẻ demo hoặc chạy thủ công. Mỗi lần cập nhật dữ liệu cần tái tạo báo cáo và tham số trước khi đóng gói.
- Dự đoán mới sử dụng tham số toàn mẫu. Kết quả đánh giá và mô phỏng chi phí dùng các xác suất tính khi giữ lại từng quan sát. Bản trình duyệt không huấn luyện lại mô hình.
- [Wine](https://doi.org/10.24432/C5PC7J) của S. Aeberhard và M. Forina được UCI phân phối theo [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Các chỉ tiêu được đặt tên, chuyển sang dữ liệu trình duyệt và sử dụng để tính kết quả. Phông Figtree theo [SIL OFL](OFL.txt).
