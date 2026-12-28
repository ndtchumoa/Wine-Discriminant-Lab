# Đánh giá kết quả phân loại

Chạy `uv run --locked python -m wine_lab.comparison` từ thư mục gốc. [Notebook 03](../../notebooks/03_model_comparison.ipynb) trình bày cách tính theo mục 11.4 và 11.5 của Johnson và Wichern.

- [Dự đoán ngoài mẫu](predictions.csv) gồm 178 dòng. Ở lượt `row`, giữ lại quan sát cùng số thứ tự trong tệp gốc và huấn luyện trên 177 quan sát còn lại. Cột `actual` là lớp thực tế, `method` là phương pháp được chọn theo Box’s M. Ba cột `box`, `majority` và `logistic` ghi nhãn dự đoán của từng phương án.
- [Ma trận nhầm lẫn](confusion.csv) ghi số quan sát theo lớp thực tế và lớp dự đoán. [Hình minh họa](confusion.png) dùng màu theo tỷ lệ trong từng hàng.
- [Bảng kết quả](summary.csv) ghi số lỗi, tỷ lệ sai, độ chính xác, tỷ lệ sai theo lớp và ECM. Các tỷ lệ được lưu ở dạng thập phân.

Với ba xác suất tiên nghiệm bằng 1/3, chi phí phân loại đúng bằng 0 và chi phí sai bằng 1, ECM ước lượng bằng trung bình cộng của ba tỷ lệ sai theo lớp. Chi phí này dùng đơn vị quy ước.
