# Phân loại giống nho từ các chỉ tiêu hóa học

**Ba chỉ tiêu là mức ít nhất đạt độ chính xác 95% trong mẫu Wine.** Trong 286 tổ hợp ba biến, có năm tổ hợp đạt ngưỡng này. Hàm lượng cồn, flavonoid và sắc độ cho ít lỗi nhất với 174/178 quan sát đúng. Khi chọn lại ba biến trong mỗi tập huấn luyện theo tiêu chuẩn Fisher, kết quả là 171/178.

## 1. Mẫu nghiên cứu

Dữ liệu [Wine](https://doi.org/10.24432/C5PC7J) của S. Aeberhard và M. Forina do UCI Machine Learning Repository phân phối theo giấy phép [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Mỗi quan sát gồm 13 chỉ tiêu hóa học và một nhãn giống nho. Các lớp 1, 2 và 3 có lần lượt 59, 71 và 48 quan sát. Nhãn không biểu thị thứ hạng chất lượng.

Dự án đặt tên cột, tách nhãn và tính các thống kê từ dữ liệu gốc. Không có giá trị thiếu hay dòng trùng. Có 17 quan sát nằm ngoài hàng rào IQR của ít nhất một chỉ tiêu trên mẫu gộp. Giữ lại toàn bộ vì giá trị hiếm trên mẫu gộp có thể thường gặp trong một lớp.

## 2. Đánh giá quy tắc phân loại

Mỗi lượt giữ lại một quan sát, ước lượng mô hình trên 177 quan sát còn lại rồi dự đoán lớp của quan sát đã giữ lại. Lặp lại cho đủ 178 quan sát. Không dùng mã dòng làm biến dự báo. Ba lớp có xác suất tiên nghiệm bằng nhau.

Kiểm định Box’s M bác bỏ giả thuyết đồng nhất hiệp phương sai ở mức 5% trong cả 178 lượt. Theo quy ước nghiên cứu, mỗi lượt đều chọn QDA. So sánh riêng LDA và QDA trên cùng các lượt cho kết quả sau.

| Phương án | Số lỗi | Tỷ lệ sai | Độ chính xác | ECM |
| --- | ---: | ---: | ---: | ---: |
| Dự đoán lớp phổ biến nhất | 107 | 60,11% | 39,89% | 0,666667 |
| LDA, 13 biến | 2 | 1,12% | 98,88% | 0,009390 |
| QDA, 13 biến | 1 | 0,56% | 99,44% | 0,004695 |
| Chọn ba biến từng bước | 7 | 3,93% | 96,07% | 0,036068 |

Mỗi lỗi trong bảng có chi phí 1. Chi phí kỳ vọng của việc phân loại sai (ECM) được ước lượng bằng trung bình cộng ba tỷ lệ sai theo lớp. Với QDA, quan sát thứ 82 thuộc lớp 2 bị xếp vào lớp 1. LDA nhầm hai quan sát khác cũng thuộc lớp 2, ở dòng 97 và 122.

## 3. Số chỉ tiêu cần đo

Trong 2.379 tổ hợp từ một đến năm biến, không biến đơn hay cặp biến nào đạt 95%. Số tổ hợp đạt ngưỡng khi dùng ba, bốn và năm chỉ tiêu lần lượt là 5, 64 và 288. Ba tổ hợp năm biến chỉ sai một lần, bằng số lỗi của phương án đủ 13 biến.

Việc đối chiếu toàn bộ tổ hợp giúp tìm các ứng viên để kiểm chứng. Do dùng cùng mẫu để xếp hạng, độ chính xác cao nhất có thể lạc quan. Phương án chọn từng bước dùng nhãn của tập huấn luyện để chọn biến ở mỗi lượt. Ba biến đầu là flavonoid, cường độ màu và proline. Ứng dụng dùng bộ ba này cho chức năng dự đoán rút gọn.

## 4. Khi chi phí sai phụ thuộc vào chiều nhầm lẫn

Giả sử nhầm lớp 2 thành lớp 1 có chi phí 5, các lỗi còn lại có chi phí 1, phân loại đúng có chi phí 0. So sánh hai quy tắc trên cùng ma trận chi phí.

| Số biến | Quy tắc | Số lỗi | ECM |
| ---: | --- | ---: | ---: |
| 3 | Hậu nghiệm lớn nhất | 7 | 0,111186 |
| 3 | Chi phí kỳ vọng thấp nhất | 9 | 0,086836 |
| 13 | Hậu nghiệm lớn nhất | 1 | 0,023474 |
| 13 | Chi phí kỳ vọng thấp nhất | 2 | 0,029124 |

Với ba biến, hai lỗi có chi phí cao được sửa và bốn lỗi có chi phí thấp phát sinh. Với 13 biến, quan sát thứ 26 chuyển từ đúng sang sai, còn lỗi ở quan sát 82 vẫn giữ nguyên. Tối thiểu hóa rủi ro theo xác suất ước lượng không bảo đảm ECM quan sát được sẽ giảm.

## 5. Giới hạn khi áp dụng

- Dữ liệu chưa có mẫu kiểm chứng độc lập. Chênh lệch một lỗi giữa LDA và QDA chưa đủ để khẳng định phương pháp nào luôn tốt hơn.
- Đồ thị Q–Q của lớp 2 lệch ở đuôi trên. Giả định chuẩn đa biến ảnh hưởng đến xác suất hậu nghiệm. Hình chiếu PCA và Fisher chỉ dùng để mô tả.
- Các mức chi phí là giả định. Dữ liệu không có giá xét nghiệm để quy đổi việc giảm số chỉ tiêu thành số tiền tiết kiệm.
- Chức năng dự đoán mới sử dụng tham số ước lượng trên toàn mẫu. Khi kiểm tra lại một quan sát có sẵn, dùng phần Tổng quan để xem dự đoán lúc quan sát đó được giữ lại.

## 6. Tái lập từ mã nguồn

Từ thư mục gốc, dùng Python 3.12 và uv. Chạy lần lượt các lệnh sau để tạo lại bảng, biểu đồ, tham số và kiểm thử.

```bash
uv sync --locked --python 3.12
uv run --locked python -m wine_lab.audit
uv run --locked python -m wine_lab.discriminant
uv run --locked python -m wine_lab.comparison
uv run --locked python -m wine_lab.selection
uv run --locked python -m wine_lab.bayes
uv run --locked python -m wine_lab.publication
uv run --locked python -m pytest -q
uv run --locked python -m demo.build
```

Mở `dist/pages/index.html` hoặc giải nén ZIP rồi mở `index.html`. Không cần máy chủ. Cài Node.js 24 nếu muốn chạy kiểm thử đối chiếu JavaScript. Chỉ cần chạy lại các mô-đun phân tích khi muốn tái lập kết quả. Tệp `environment.json` ghi phiên bản Python, thư viện, mã băm dữ liệu và tệp khóa, giá trị khởi tạo 42 khi chia bốn phần mẫu và commit nền tại thời điểm xuất. Tệp `parameters.json` lưu tham số phân loại và tọa độ phép chiếu. Không dùng dữ liệu từ máy chủ bên ngoài lúc dự đoán.
