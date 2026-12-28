# 01 · Khám phá dữ liệu

[Mục lục](../README.md) · [Notebook 01](../../notebooks/01_data_exploration.ipynb) · [Tiếp theo · Phân tích phân biệt](../02_discriminant_analysis/README.md)

Mẫu gồm 178 quan sát và 13 chỉ tiêu. Dữ liệu không có giá trị thiếu hay dòng trùng. Có 17 quan sát vượt hàng rào IQR ở ít nhất một chỉ tiêu. Phân tích giữ lại cả 178 quan sát.

![Phân phối flavonoid, proline và cường độ màu theo giống nho](cultivars.png)

| Tệp | Nội dung |
| --- | --- |
| [audit.json](audit.json) | Nguồn dữ liệu, mã băm, số quan sát theo lớp và kết quả kiểm tra dữ liệu |
| [summary.csv](summary.csv) | Thống kê mô tả, độ lệch và số quan sát vượt hàng rào IQR theo chỉ tiêu |
| [medians.csv](medians.csv) | Trung vị của 13 chỉ tiêu trong từng lớp |
| [correlation.csv](correlation.csv) | Ma trận tương quan Pearson trên toàn mẫu |

Chạy `uv run --locked python -m wine_lab.audit` từ thư mục gốc để tạo lại kết quả.
