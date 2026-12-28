# Wine Discriminant Lab

**Phân biệt ba giống nho từ các chỉ tiêu hóa học của rượu vang**

[Kết quả](#kết-quả-phân-tích) · [Chạy trên máy](#chạy-trên-máy) · [Notebook phân tích](notebooks/README.md) · [Đề cương](docs/research-plan.md) · [Dữ liệu](data/README.md)

Mẫu nghiên cứu gồm **178 quan sát** với **13 chỉ tiêu**. Dự án sử dụng dữ liệu này để tìm hiểu liệu có thể nhận diện ba giống nho với độ chính xác 95% khi chỉ đo tối đa 5 chỉ tiêu. Với đủ 13 chỉ tiêu, kiểm định Box's M dẫn đến lựa chọn QDA. Mô hình phân loại đúng **177/178 quan sát** khi kiểm định chéo bỏ từng quan sát (LOOCV).

Lớp 1 có trung vị proline cao nhất, đạt **1.095** so với **495** ở lớp 2. Trong khi đó, lớp 3 có cường độ màu cao nhất và hàm lượng flavonoid thấp nhất xét theo trung vị.

*Mỗi điểm là một quan sát. Hộp chứa 50% số liệu ở giữa phân phối. Vạch đen đánh dấu trung vị.*

![Phân phối flavonoid, proline và cường độ màu của ba giống nho](reports/cultivars.png)

## Chức năng

- Kiểm tra nguồn dữ liệu, cấu trúc, nhãn, giá trị thiếu và dòng trùng.
- So sánh phân phối theo lớp, tính tương quan Pearson và đánh dấu giá trị bất thường theo khoảng tứ phân vị (IQR).
- Kiểm định Box's M, ước lượng mô hình được chọn bằng NumPy, kiểm tra kết quả với scikit-learn.
- Xuất bảng thống kê và biểu đồ có thể tạo lại từ dữ liệu gốc.

## Kết quả phân tích

| Giống nho | Số quan sát | Flavonoid | Proline | Cường độ màu |
| --- | ---: | ---: | ---: | ---: |
| Lớp 1 | 59 | 2,98 | 1.095 | 5,40 |
| Lớp 2 | 71 | 2,03 | 495 | 2,90 |
| Lớp 3 | 48 | 0,685 | 627,5 | 7,55 |

Ba cột cuối là [trung vị theo lớp](reports/medians.csv). Các lớp vẫn có những vùng chồng lấn trên từng chỉ tiêu. Hình dưới cho thấy ba nhóm sau khi kết hợp cả 13 chỉ tiêu.

Dữ liệu không có giá trị thiếu hay dòng trùng. Có **17 quan sát** nằm ngoài khoảng [Q1 − 1,5 IQR, Q3 + 1,5 IQR] tính trên toàn bộ dữ liệu ở ít nhất một chỉ tiêu. Phân tích giữ cả 178 quan sát vì một giá trị hiếm trên toàn bộ dữ liệu có thể phổ biến trong một giống nho.

### Phân tích phân biệt

[Kiểm định Box's M](reports/box_m.csv) trên 13 chỉ tiêu cho M = 764,8065 và χ² hiệu chỉnh = 684,2031 với 182 bậc tự do. Vì p ≈ 2,89 × 10⁻⁵⁹ < 0,05, bác bỏ H₀ về sự đồng nhất của ba ma trận hiệp phương sai và chọn **QDA**. Nếu chưa đủ cơ sở bác bỏ H₀, quy trình chọn LDA và minh họa thêm bằng Fisher.

![PCA trên 178 quan sát](reports/projection.png)

Hai trục PCA giải thích 55,41% phương sai và chỉ dùng để minh họa.

| Mô hình | Tỷ lệ sai trên tập huấn luyện (APER) | Số lỗi LOOCV | Độ chính xác LOOCV |
| --- | ---: | ---: | ---: |
| QDA | 0,56% | 1/178 | 99,44% |

Quy trình dùng 13 chỉ tiêu gốc và tiên nghiệm bằng nhau. Cả 178 lượt LOOCV đều chọn QDA sau khi kiểm định lại trên 177 quan sát huấn luyện. Chỉ [dòng 82](reports/discriminant_predictions.csv) bị phân loại sai từ lớp 2 sang lớp 1.

### So sánh kết quả phân loại

Mỗi phương án dự đoán lần lượt từng quan sát dựa trên 177 quan sát còn lại. Mỗi hàng của ma trận nhầm lẫn tương ứng với một lớp thực tế, mỗi cột tương ứng với một lớp dự đoán.

![Ma trận nhầm lẫn của ba phương án](reports/comparison/confusion.png)

| Phương án | Tỷ lệ sai | Độ chính xác | Sai lớp 1 | Sai lớp 2 | Sai lớp 3 | ECM ước lượng |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Lớp phổ biến nhất | 60,11% | 39,89% | 100% | 0% | 100% | 0,666667 |
| Phân biệt (QDA) | 0,56% | 99,44% | 0% | 1,41% | 0% | 0,004695 |
| Logistic đa thức | 1,69% | 98,31% | 0% | 2,82% | 2,08% | 0,016334 |

Tỷ lệ sai của mỗi lớp dùng số quan sát thực tế thuộc lớp đó làm mẫu số. ECM giả định ba lớp có xác suất tiên nghiệm bằng nhau, mỗi lỗi tốn 1 đơn vị và dự đoán đúng có chi phí bằng 0. Theo giả định này, ECM bằng trung bình cộng của ba tỷ lệ sai theo lớp viết dưới dạng số thập phân.

## Chạy trên máy

Cài [uv](https://docs.astral.sh/uv/) và chạy các lệnh sau tại thư mục gốc của repo.

```bash
uv sync --locked --python 3.12
uv run python -m wine_lab.audit
uv run python -m wine_lab.discriminant
uv run python -m wine_lab.comparison
uv run python -m pytest -q
```

Lệnh `wine_lab.audit` đọc bản dữ liệu có sẵn trong repo, ghi dữ liệu và cờ IQR vào `data/processed/`, sau đó tạo các bảng và biểu đồ trong `reports/`. Thêm `--refresh` vào lệnh này để tải lại dữ liệu từ UCI. Lệnh `wine_lab.discriminant` tạo các hình và bảng phân tích phân biệt trong `reports/`.

Lệnh `uv run python -m wine_lab.comparison` tạo lại các bảng và hình trong [reports/comparison](reports/comparison/README.md).

## Tài liệu và mã nguồn

| Nội dung | Tệp |
| --- | --- |
| Thiết kế nghiên cứu | [Đề cương](docs/research-plan.md) · [Lộ trình](docs/roadmap.md) |
| Khám phá dữ liệu | [Notebook](notebooks/01_data_exploration.ipynb) · [Thống kê](reports/summary.csv) · [Tương quan](reports/correlation.csv) |
| Phân tích phân biệt | [Notebook 02](notebooks/02_discriminant_analysis.ipynb) · [Mã nguồn](wine_lab/discriminant.py) · [Kiểm thử](tests/test_discriminant.py) · [Đồ thị Q–Q](reports/mahalanobis.png) |
| So sánh mô hình | [Notebook 03](notebooks/03_model_comparison.ipynb) · [Mã nguồn](wine_lab/comparison.py) · [Kiểm thử](tests/test_comparison.py) · [Kết quả](reports/comparison/summary.csv) |
| Kiểm tra dữ liệu | [Mã nguồn](wine_lab/audit.py) · [Kiểm thử](tests/test_audit.py) · [Kết quả](reports/audit.json) |

## Nguồn dữ liệu và giấy phép

S. Aeberhard và M. Forina, [Wine](https://doi.org/10.24432/C5PC7J), UCI Machine Learning Repository. Dữ liệu được phân phối theo [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
