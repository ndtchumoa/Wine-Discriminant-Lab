# Wine Discriminant Lab

**Phân biệt ba giống nho từ các chỉ tiêu hóa học của rượu vang**

[Kết quả](#kết-quả-phân-tích) · [Chạy trên máy](#chạy-trên-máy) · [Notebook phân tích](notebooks/README.md) · [Đề cương](docs/research-plan.md) · [Dữ liệu](data/README.md)

Dự án sử dụng **178 mẫu rượu vang** với **13 chỉ tiêu** để tìm hiểu liệu có thể nhận diện ba giống nho với độ chính xác 95% khi chỉ đo tối đa 5 chỉ tiêu. Giai đoạn đầu tập trung vào kiểm tra dữ liệu và so sánh phân phối giữa các lớp.

Lớp 1 có trung vị proline cao nhất, đạt **1.095** so với **495** ở lớp 2. Trong khi đó, lớp 3 có cường độ màu cao nhất và hàm lượng flavonoid thấp nhất xét theo trung vị.

*Mỗi điểm là một mẫu rượu. Hộp chứa 50% số liệu ở giữa phân phối. Vạch đen đánh dấu trung vị.*

![Phân phối flavonoid, proline và cường độ màu của ba giống nho](reports/cultivars.png)

## Chức năng

- Kiểm tra nguồn dữ liệu, cấu trúc, nhãn, giá trị thiếu và dòng trùng.
- So sánh phân phối theo lớp, tính tương quan Pearson và đánh dấu giá trị bất thường theo khoảng tứ phân vị (IQR).
- Xuất bảng thống kê và biểu đồ có thể tạo lại từ dữ liệu gốc.

## Kết quả phân tích

| Giống nho | Số mẫu | Flavonoid | Proline | Cường độ màu |
| --- | ---: | ---: | ---: | ---: |
| Lớp 1 | 59 | 2,98 | 1.095 | 5,40 |
| Lớp 2 | 71 | 2,03 | 495 | 2,90 |
| Lớp 3 | 48 | 0,685 | 627,5 | 7,55 |

Ba cột cuối là [trung vị theo lớp](reports/medians.csv). Các lớp vẫn có những vùng chồng lấn trên từng chỉ tiêu. Bước tiếp theo sẽ đánh giá khả năng phân biệt khi kết hợp nhiều chỉ tiêu.

Dữ liệu không có giá trị thiếu hay dòng trùng. Có **17 mẫu** nằm ngoài khoảng [Q1 − 1,5 IQR, Q3 + 1,5 IQR] tính trên toàn bộ dữ liệu ở ít nhất một chỉ tiêu. Phân tích giữ cả 178 mẫu vì một giá trị hiếm trên toàn bộ dữ liệu có thể phổ biến trong một giống nho.

## Chạy trên máy

Cài [uv](https://docs.astral.sh/uv/) và chạy các lệnh sau tại thư mục gốc của repo.

```bash
uv sync --locked --python 3.12
uv run python -m wine_lab.audit
uv run python -m pytest -q
```

Lệnh phân tích đọc bản dữ liệu có sẵn trong repo, ghi dữ liệu và cờ IQR vào `data/processed/`, sau đó tạo các bảng và biểu đồ trong `reports/`. Thêm `--refresh` vào lệnh phân tích để tải lại dữ liệu từ UCI.

## Tài liệu và mã nguồn

| Nội dung | Tệp |
| --- | --- |
| Thiết kế nghiên cứu | [Đề cương](docs/research-plan.md) · [Lộ trình](docs/roadmap.md) |
| Khám phá dữ liệu | [Notebook](notebooks/01_data_exploration.ipynb) · [Thống kê](reports/summary.csv) · [Tương quan](reports/correlation.csv) |
| Kiểm tra dữ liệu | [Mã nguồn](wine_lab/audit.py) · [Kiểm thử](tests/test_audit.py) · [Kết quả](reports/audit.json) |

## Nguồn dữ liệu và giấy phép

S. Aeberhard và M. Forina, [Wine](https://doi.org/10.24432/C5PC7J), UCI Machine Learning Repository. Dữ liệu được phân phối theo [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
