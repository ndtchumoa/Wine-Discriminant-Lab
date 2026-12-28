# Wine Discriminant Lab · Demo v1.1.0

[Trang chính](../README.md) · [Báo cáo tổng hợp](../reports/06_publication/README.md) · [Bản đã phát hành](https://github.com/ndtchumoa/Wine-Discriminant-Lab/releases/latest)

Giải nén toàn bộ ZIP và mở `index.html` bằng Chrome hoặc Edge. Các phép tính chạy trong trình duyệt. Chỉ các liên kết ngoài đến mã nguồn, nguồn dữ liệu và giấy phép cần kết nối mạng.

## Theo dõi một quyết định phân loại

1. Trong **Tổng quan**, chọn quan sát 82. Quan sát này thuộc lớp 2 nhưng QDA dự đoán lớp 1 khi giữ lại để kiểm tra.
2. Trong **Ranh giới LDA/QDA**, chọn hai chỉ tiêu. Nhấp vào đồ thị hoặc dùng các phím mũi tên khi đồ thị có tiêu điểm. Hai mô hình được ước lượng trên toàn mẫu chỉ với hai biến đã chọn. APER là tỷ lệ sai trên chính mẫu dùng để ước lượng.
3. Trong **Lachenbruch**, chọn QDA và **Đến lỗi tiếp theo**. Xem lần lượt bốn bước rồi chuyển sang LDA để đối chiếu các quan sát 97 và 122. Mỗi lượt dùng toàn bộ chỉ tiêu và loại quan sát cần dự đoán khỏi tập huấn luyện.
4. Trong **Báo cáo**, xem ma trận nhầm lẫn, tải CSV hoặc chọn **In / Lưu PDF**. Trong **Trình chiếu**, dùng ← và → để đổi trang, Esc để thoát.

![Ranh giới LDA và QDA theo flavonoid và cường độ màu](../docs/images/boundaries.png)

## Nhập dữ liệu khác

Chọn **Nhập dữ liệu** để tải CSV mẫu hoặc mở tệp riêng. Chọn cột nhãn lớp, bỏ các cột định danh, kiểm tra các biến đã chọn và bấm **Phân tích dữ liệu**.

- CSV mã hóa UTF-8, hàng đầu là tên cột duy nhất, tối đa 2 MB, 100 cột và 2.000 quan sát. Dùng dấu phẩy, chấm phẩy hoặc tab để phân cột. Nếu dùng dấu phẩy thập phân, chọn chấm phẩy hoặc tab.
- Chọn 2–20 chỉ tiêu số và một cột có 2–8 lớp. Các cột này phải có đủ giá trị. Với p chỉ tiêu, mỗi lớp cần ít nhất p + 2 quan sát để ước lượng QDA sau khi giữ lại một quan sát. Nếu ma trận hiệp phương sai suy biến, kiểm tra biến hằng và các biến phụ thuộc tuyến tính.
- Phiên CSV có tổng quan, dự đoán, ranh giới, Lachenbruch, báo cáo và trình chiếu. Các bảng chọn biến và kịch bản chi phí trong nghiên cứu Wine chỉ dùng cho Wine. Chọn **Trở về Wine** hoặc tải lại trang để kết thúc phiên.

## Cách tính

LDA dùng ma trận hiệp phương sai gộp, QDA dùng ma trận riêng từng lớp. Với tiên nghiệm bằng nhau và chi phí mỗi lỗi bằng 1, ECM ước lượng là trung bình các tỷ lệ sai theo lớp. Mô hình dự đoán quan sát mới dùng toàn mẫu. Mô phỏng Lachenbruch tính lại trung bình và hiệp phương sai sau khi loại từng quan sát. Các bảng so sánh, chọn biến và chi phí của Wine lấy từ [kết quả Python](../reports/README.md).

## Tạo lại từ mã nguồn

Từ thư mục gốc của repo, dùng Python 3.12, uv và Node.js 24 để chạy kiểm thử đối chiếu JavaScript.

```bash
uv sync --locked --python 3.12
uv run --locked python -m demo.build
uv run --locked python -m pytest -q
```

Mở `dist/pages/index.html` để xem bản vừa tạo. Tệp ZIP và SHA256SUMS.txt nằm ở `dist/`. Lệnh build chỉ đóng gói danh sách tệp cho phép, không đưa mã Python, thư mục môi trường hay cấu hình máy cá nhân vào bản phát hành.

## Phát hành và giấy phép

Phiên bản demo độc lập với gói Python. Khi phát hành, tạo thẻ dạng `demo-vX.Y.Z`, đính kèm ZIP và `SHA256SUMS.txt`. Chạy workflow **Publish Wine demo** thủ công từ nhánh `main` tại cùng commit để cập nhật GitHub Pages.

[Wine](https://doi.org/10.24432/C5PC7J) của S. Aeberhard và M. Forina được UCI phân phối theo [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Các chỉ tiêu được đặt tên, chuyển sang dữ liệu trình duyệt và sử dụng để tính kết quả. Phông Figtree theo [SIL OFL](OFL.txt).
