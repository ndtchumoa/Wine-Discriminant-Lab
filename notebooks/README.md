# Notebook phân tích

[01 · Phân tích khám phá dữ liệu rượu vang](01_data_exploration.ipynb) đọc trực tiếp [dữ liệu UCI Wine](../data/README.md). Có thể xem bảng và hình đã lưu trên GitHub hoặc chạy lại từ đầu.

## Chuẩn bị môi trường

Chạy từ thư mục gốc của repo.

```powershell
uv sync --locked --python 3.12
uv run jupyter nbconvert --execute --to notebook --inplace notebooks/01_data_exploration.ipynb
```

Trong VS Code, chọn kernel Python trong `.venv` rồi chọn **Run All**.

## Nội dung

1. Kiểm tra kiểu dữ liệu, giá trị thiếu và dòng trùng.
2. Xem tỷ lệ từng lớp và kiểm tra thứ tự dòng.
3. Khảo sát phân phối của 13 chỉ tiêu bằng biểu đồ tần số và đường mật độ KDE.
4. So sánh ba giống nho bằng biểu đồ hộp kết hợp các điểm quan sát.
5. So sánh cận ngoại lệ trên toàn mẫu và trong từng lớp.
6. Phân tích tương quan Pearson gộp và theo lớp.
7. Xác nhận dữ liệu đầu vào cho phân tích phân biệt.
