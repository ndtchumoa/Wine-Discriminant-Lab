# Notebook phân tích

[01 · Phân tích khám phá dữ liệu rượu vang](01_data_exploration.ipynb) đọc trực tiếp [dữ liệu UCI Wine](../data/README.md). Có thể xem bảng và hình đã lưu trên GitHub hoặc chạy lại từ đầu.

[02 · Phân tích phân biệt và phân loại giống nho](02_discriminant_analysis.ipynb) khảo sát giả định, chọn phương pháp bằng Box's M và ước lượng sai số phân loại.

[03 · So sánh mô hình phân loại](03_model_comparison.ipynb) so sánh LDA, QDA và lớp phổ biến nhất bằng phương pháp Lachenbruch trên cùng 178 quan sát.

[04 · Lựa chọn chỉ tiêu phân loại giống nho](04_feature_selection.ipynb) so sánh các phương án rút gọn với phương án đủ 13 chỉ tiêu bằng phương pháp Lachenbruch.

[05 · Quyết định Bayes](05_bayes_decision.ipynb) khảo sát tác động của chi phí phân loại sai với 13 và 3 chỉ tiêu.

Cả năm notebook chạy độc lập từ dữ liệu gốc.

## Chuẩn bị môi trường

Chạy từ thư mục gốc của repo.

```powershell
uv sync --locked --python 3.12
uv run jupyter nbconvert --execute --ExecutePreprocessor.timeout=300 --to notebook --inplace notebooks/01_data_exploration.ipynb notebooks/02_discriminant_analysis.ipynb notebooks/03_model_comparison.ipynb notebooks/04_feature_selection.ipynb notebooks/05_bayes_decision.ipynb
```

Trong VS Code, chọn kernel Python trong `.venv` rồi chọn **Run All**.

## Notebook 05 · Quyết định Bayes

1. Ước lượng xác suất hậu nghiệm và kiểm tra quy tắc chi phí đồng đều.
2. So sánh hai chiều nhầm lẫn giữa lớp 1 và lớp 2.
3. Đọc ma trận nhầm lẫn, tỷ lệ sai theo lớp và ECM.
4. Thay đổi ma trận chi phí và xem các quyết định mới.

## Notebook 04 · Lựa chọn chỉ tiêu

1. So sánh 2.379 tổ hợp, xác định các trường hợp đồng hạng và phân tích từng lỗi.
2. Chọn biến từng bước theo tiêu chuẩn Fisher trên từng tập huấn luyện.
3. Đánh giá độ ổn định và tỷ lệ sai.
4. Đối chiếu ma trận nhầm lẫn, tỷ lệ sai theo lớp và ECM.
5. Diễn giải kết quả và phạm vi kết luận.

## Notebook 03 · So sánh mô hình

1. Phương pháp đánh giá.
2. Ma trận nhầm lẫn.
3. Tỷ lệ phân loại sai và độ chính xác.
4. Tỷ lệ phân loại sai theo lớp.
5. Chi phí kỳ vọng của việc phân loại sai (ECM).
6. Kết luận.

## Notebook 02 · Phân tích phân biệt

1. Đọc đồ thị Q–Q của khoảng cách Mahalanobis và kiểm tra ma trận hiệp phương sai.
2. Kiểm định Box's M ở mức 5%. Chọn QDA nếu bác bỏ H₀, chọn LDA và minh họa Fisher nếu chưa đủ cơ sở bác bỏ H₀.
3. Tính điểm của mô hình đã chọn cho quan sát thứ 82, đối chiếu với logarit mật độ chuẩn đa biến.
4. So sánh APER với LOOCV, đọc ma trận nhầm lẫn và xác định từng quan sát bị phân loại sai.
5. Diễn giải kết quả và giới hạn của phép so sánh.

## Notebook 01 · Phân tích khám phá

1. Kiểm tra kiểu dữ liệu, giá trị thiếu và dòng trùng.
2. Xem tỷ lệ từng lớp và kiểm tra thứ tự dòng.
3. Khảo sát phân phối của 13 chỉ tiêu bằng biểu đồ tần số và đường mật độ KDE.
4. So sánh ba giống nho bằng biểu đồ hộp kết hợp các điểm quan sát.
5. So sánh cận ngoại lệ trên toàn mẫu và trong từng lớp.
6. Phân tích tương quan Pearson gộp và theo lớp.
7. Xác nhận dữ liệu đầu vào cho phân tích phân biệt.
