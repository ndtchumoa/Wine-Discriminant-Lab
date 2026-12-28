# Lộ trình nghiên cứu và phát triển

Dự án gồm sáu giai đoạn. M1–M5 đã có kết quả thực nghiệm. M6 gồm [demo trực tuyến](https://ndtchumoa.github.io/Wine-Discriminant-Lab/), [bản ngoại tuyến](https://github.com/ndtchumoa/Wine-Discriminant-Lab/releases/latest) và [báo cáo tổng hợp](../reports/06_publication/README.md). [Báo cáo M5](../reports/05_bayes_decision/README.md) so sánh quyết định phân loại khi thay đổi chi phí từng loại sai.

## Các giai đoạn và tiêu chí nghiệm thu

| Giai đoạn | Kết quả cần có | Tiêu chí nghiệm thu |
| --- | --- | --- |
| M1 · Chuẩn bị và kiểm tra dữ liệu | Môi trường Python cố định phiên bản thư viện, chương trình nhập dữ liệu UCI, báo cáo kiểm tra dữ liệu và bộ kiểm thử tự động bằng pytest. | Từ một bản sao mới của kho mã, tái tạo được ma trận gồm 178 quan sát và 13 chỉ tiêu. Kiểm thử xác nhận mã định danh không lọt vào tập biến dự báo. |
| M2 · Phân tích phân biệt | Kiểm định Box's M, PCA, Fisher khi chọn LDA, mã tính mô hình được chọn bằng NumPy, notebook đánh giá tỷ lệ sai trên tập huấn luyện (APER) và kiểm định chéo bỏ từng quan sát (LOOCV). | Đối chiếu điểm phân biệt và nhãn dự đoán với mật độ chuẩn đa biến tính bằng SciPy khi dùng cùng cách ước lượng hiệp phương sai và cùng xác suất tiên nghiệm. |
| M3 · So sánh mô hình | Đối chiếu LDA, QDA và lớp phổ biến nhất. Ma trận nhầm lẫn, tỷ lệ phân loại sai, độ chính xác, tỷ lệ sai từng lớp và ECM. | Mỗi phương án có 178 dự đoán ngoài mẫu. Mỗi lượt giữ lại một quan sát và huấn luyện trên 177 quan sát còn lại. |
| M4 · Lựa chọn số chỉ tiêu | Đánh giá 2.379 tổ hợp bằng phương pháp Lachenbruch. Khảo sát thêm cách chọn biến từng bước và tần suất lựa chọn trên bốn phần mẫu. | Giữ mọi tổ hợp có cùng số lỗi thấp nhất theo từng số biến. Báo cáo số tổ hợp đạt 95%, so sánh với 13 chỉ tiêu và tách riêng kết quả chọn biến theo tập huấn luyện. |
| M5 · Ra quyết định theo chi phí phân loại sai | Công cụ mô phỏng quyết định Bayes và các phép kiểm tra xác suất dự báo. | Khi mọi lỗi có cùng chi phí và dự đoán đúng có chi phí bằng 0, quy tắc tối thiểu hóa tổn thất kỳ vọng phải chọn lớp có xác suất hậu nghiệm lớn nhất. |
| M6 · Công bố kết quả | Ứng dụng web chạy trực tuyến và ngoại tuyến, báo cáo kèm hướng dẫn tái lập kết quả và phần trình bày giới hạn nghiên cứu. | Số liệu trên ứng dụng khớp với các bảng đánh giá đã lưu. Tài liệu ghi rõ nguồn dữ liệu và giấy phép sử dụng trước khi công bố. |

## Cấu trúc thư mục

| Thư mục | Nội dung |
| --- | --- |
| `wine_lab/` | Mã dùng chung để đọc dữ liệu, chiếu dữ liệu lên các trục, ước lượng mô hình, chọn biến, đánh giá và tính chi phí phân loại sai. |
| `notebooks/` | Các notebook đánh số theo trình tự phân tích, sử dụng các hàm trong `wine_lab/`. |
| `tests/` | Kiểm thử cấu trúc dữ liệu, độ khớp của kết quả tính toán, nguy cơ rò rỉ dữ liệu và quy tắc ra quyết định. |
| [`reports/`](../reports/README.md) | Bảng và biểu đồ theo thứ tự năm notebook. Phần 04 tách khảo sát tổ hợp và lựa chọn từng bước. |
| `demo/` | Các màn hình tổng quan, khám phá dữ liệu, trực quan hóa không gian phân biệt, so sánh mô hình, lựa chọn số chỉ tiêu, dự đoán và mô phỏng chi phí. |

## Công cụ và cách tái lập kết quả

Dự án dùng Python, NumPy, SciPy, pandas và scikit-learn để xử lý dữ liệu và xây dựng mô hình. Matplotlib tạo hình trong báo cáo. Bản web dùng HTML, CSS và JavaScript. Pytest và Node.js kiểm tra kết quả giữa Python và trình duyệt.

Tách bước huấn luyện mô hình khỏi ứng dụng. Với mỗi thí nghiệm, lưu mã băm của dữ liệu, phiên bản các thư viện, giá trị khởi tạo bộ sinh số ngẫu nhiên và mã commit Git để có thể chạy lại trong cùng điều kiện.
