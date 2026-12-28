# 03 · So sánh LDA và QDA

[Mục lục](../README.md) · [Tiếp theo · Lựa chọn chỉ tiêu](../04_feature_selection/README.md)

Chạy `uv run --locked python -m wine_lab.comparison` để tái tạo kết quả của [Notebook 03](../../notebooks/03_model_comparison.ipynb).

- [Dự đoán](predictions.csv) gồm 178 dòng. Cột `row` xác định quan sát giữ lại, `actual` ghi lớp thực tế. Các cột `majority`, `lda`, `qda` ghi ba dự đoán. Hai cột `method` và `box` ghi phương pháp và dự đoán của M2 để đối chiếu.
- [Ma trận nhầm lẫn](confusion.csv) ghi lớp thực tế theo hàng và lớp dự đoán theo cột. Màu trong [biểu đồ](confusion.png) thể hiện tỷ lệ theo hàng.
- [Bảng tổng hợp](summary.csv) ghi số lỗi, tỷ lệ sai, độ chính xác, tỷ lệ sai từng lớp và ECM. Với tiên nghiệm đều, chi phí sai bằng 1 và chi phí đúng bằng 0, ECM bằng trung bình cộng ba tỷ lệ sai theo lớp.

LDA sai hai quan sát thứ 97 và 122. QDA sai quan sát thứ 82. Cả ba đều thuộc lớp 2.
