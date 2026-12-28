# Wine Discriminant Lab

**Phân biệt ba giống nho từ các chỉ tiêu hóa học của rượu vang**

[Demo trực tuyến](https://ndtchumoa.github.io/Wine-Discriminant-Lab/) · [Tải bản ngoại tuyến](https://github.com/ndtchumoa/Wine-Discriminant-Lab/releases/latest) · [Kết quả](#kết-quả-phân-tích) · [Báo cáo tổng hợp](reports/06_publication/README.md) · [Bảng kết quả](reports/README.md) · [Chạy trên máy](#chạy-trên-máy) · [Notebook phân tích](notebooks/README.md) · [Đề cương](docs/research-plan.md) · [Dữ liệu](data/README.md)

Mẫu nghiên cứu gồm **178 quan sát** với **13 chỉ tiêu**. Dự án sử dụng dữ liệu này để tìm hiểu liệu có thể nhận diện ba giống nho với độ chính xác 95% khi chỉ đo tối đa 5 chỉ tiêu. Với đủ 13 chỉ tiêu, kiểm định Box's M dẫn đến lựa chọn QDA. Mô hình phân loại đúng **177/178 quan sát** khi kiểm định chéo bỏ từng quan sát (LOOCV). Trong 2.379 tổ hợp được khảo sát, **hàm lượng cồn, flavonoid và sắc độ** là bộ ba có ít lỗi nhất, phân loại đúng **174/178 quan sát (97,75%)**.

Lớp 1 có trung vị proline cao nhất, đạt **1.095** so với **495** ở lớp 2. Trong khi đó, lớp 3 có cường độ màu cao nhất và hàm lượng flavonoid thấp nhất xét theo trung vị.

*Mỗi điểm là một quan sát. Hộp chứa 50% số liệu ở giữa phân phối. Vạch đen đánh dấu trung vị.*

![Phân phối flavonoid, proline và cường độ màu của ba giống nho](reports/01_data_exploration/cultivars.png)

## Chức năng

- Kiểm tra nguồn dữ liệu, cấu trúc, nhãn, giá trị thiếu và dòng trùng.
- So sánh phân phối theo lớp, tính tương quan Pearson và đánh dấu giá trị bất thường theo khoảng tứ phân vị (IQR).
- Kiểm định Box's M, ước lượng mô hình được chọn bằng NumPy, đối chiếu điểm phân biệt với logarit mật độ chuẩn đa biến.
- So sánh LDA và QDA, khảo sát tất cả tổ hợp từ một đến năm chỉ tiêu.
- Xuất bảng thống kê và biểu đồ có thể tạo lại từ dữ liệu gốc.

## Kết quả phân tích

| Giống nho | Số quan sát | Flavonoid | Proline | Cường độ màu |
| --- | ---: | ---: | ---: | ---: |
| Lớp 1 | 59 | 2,98 | 1.095 | 5,40 |
| Lớp 2 | 71 | 2,03 | 495 | 2,90 |
| Lớp 3 | 48 | 0,685 | 627,5 | 7,55 |

Ba cột cuối là [trung vị theo lớp](reports/01_data_exploration/medians.csv). Các lớp vẫn có những vùng chồng lấn trên từng chỉ tiêu.

Dữ liệu không có giá trị thiếu hay dòng trùng. Có **17 quan sát** nằm ngoài khoảng [Q1 − 1,5 IQR, Q3 + 1,5 IQR] tính trên toàn bộ dữ liệu ở ít nhất một chỉ tiêu. Phân tích giữ cả 178 quan sát vì một giá trị hiếm trên toàn bộ dữ liệu có thể phổ biến trong một giống nho.

### Phân tích phân biệt

[Kiểm định Box's M](reports/02_discriminant_analysis/box_m.csv) trên 13 chỉ tiêu cho M = 764,8065 và χ² hiệu chỉnh = 684,2031 với 182 bậc tự do. Vì p ≈ 2,89 × 10⁻⁵⁹ < 0,05, bác bỏ H₀ về sự đồng nhất của ba ma trận hiệp phương sai và chọn **QDA**. Đây là quy ước lựa chọn mô hình của dự án. QDA dùng hiệp phương sai mẫu riêng của mỗi lớp với mẫu số nᵢ − 1. LDA dùng hiệp phương sai gộp với mẫu số n − 3.

![PCA trên 178 quan sát](reports/02_discriminant_analysis/projection.png)

Hai trục PCA giải thích 55,41% phương sai và chỉ dùng để minh họa.

| Mô hình | Tỷ lệ sai trên tập huấn luyện (APER) | Số lỗi LOOCV | Độ chính xác LOOCV |
| --- | ---: | ---: | ---: |
| QDA | 0,56% | 1/178 | 99,44% |

Quy trình dùng 13 chỉ tiêu gốc và tiên nghiệm bằng nhau. Cả 178 lượt LOOCV đều chọn QDA sau khi kiểm định lại trên 177 quan sát huấn luyện. Chỉ [dòng 82](reports/02_discriminant_analysis/predictions.csv) bị phân loại sai từ lớp 2 sang lớp 1.

### So sánh kết quả phân loại

Mỗi phương án dự đoán lần lượt từng quan sát dựa trên 177 quan sát còn lại. Mỗi hàng của ma trận nhầm lẫn tương ứng với một lớp thực tế, mỗi cột tương ứng với một lớp dự đoán.

![Ma trận nhầm lẫn của ba phương án](reports/03_model_comparison/confusion.png)

| Phương án | Tỷ lệ sai | Độ chính xác | Sai lớp 1 | Sai lớp 2 | Sai lớp 3 | ECM ước lượng |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Lớp phổ biến nhất | 60,11% | 39,89% | 100% | 0% | 100% | 0,666667 |
| LDA | 1,12% | 98,88% | 0% | 2,82% | 0% | 0,009390 |
| QDA | 0,56% | 99,44% | 0% | 1,41% | 0% | 0,004695 |

LDA nhầm quan sát thứ 97 và 122. QDA nhầm quan sát thứ 82. Cả ba quan sát đều thuộc lớp 2.

Tỷ lệ sai của mỗi lớp dùng số quan sát thực tế thuộc lớp đó làm mẫu số. ECM giả định ba lớp có xác suất tiên nghiệm bằng nhau, mỗi lỗi tốn 1 đơn vị và dự đoán đúng có chi phí bằng 0. Theo giả định này, ECM bằng trung bình cộng của ba tỷ lệ sai theo lớp viết dưới dạng số thập phân.

### Lựa chọn chỉ tiêu

Mỗi tổ hợp được đánh giá bằng phương pháp Lachenbruch. Trong từng lượt, kiểm định lại Box’s M và ước lượng quy tắc phân loại trên 177 quan sát. Bảng dưới cho biết số tổ hợp đạt mục tiêu và kết quả cao nhất với từng số chỉ tiêu.

| Số chỉ tiêu | Số tổ hợp | Đạt ít nhất 95% | Số lỗi ít nhất | Độ chính xác cao nhất |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 13 | 0 | 35 | 80,34% |
| 2 | 78 | 0 | 12 | 93,26% |
| 3 | 286 | 5 | 4 | 97,75% |
| 4 | 715 | 64 | 3 | 98,31% |
| 5 | 1.287 | 288 | 1 | 99,44% |

![Độ chính xác cao nhất theo số chỉ tiêu](reports/04_feature_selection/exhaustive/subsets.png)

Ba là số chỉ tiêu ít nhất đạt mục tiêu trên mẫu này. [Ba tổ hợp năm chỉ tiêu](reports/04_feature_selection/exhaustive/best.csv) cùng đạt 177/178, nhưng nhầm quan sát thứ 72 hoặc 74 thay vì quan sát thứ 82. Các tổ hợp được chọn sau khi xem kết quả trên cùng một mẫu nên cần kiểm chứng trên dữ liệu độc lập.

Trong [phân tích bổ sung](reports/04_feature_selection/README.md), mỗi lượt chọn lại biến trên tập huấn luyện theo tiêu chuẩn Fisher. Ba biến đầu luôn là flavonoid, cường độ màu và proline. Phương án này đạt 171/178 (96,07%). Khi chọn thêm hai biến, kết quả giảm còn 169/178 (94,94%).

### Quyết định theo chi phí phân loại sai

Khi các lỗi có cùng chi phí, quy tắc Bayes và quy tắc chọn lớp có xác suất hậu nghiệm lớn nhất cho cùng nhãn ở cả 178 quan sát của mỗi phương án.

Giả sử nhầm lớp 2 thành lớp 1 tốn 5 đơn vị, các lỗi khác tốn 1 đơn vị và dự đoán đúng có chi phí 0. Với ba chỉ tiêu chọn từng bước, quy tắc Bayes sửa được hai lỗi có chi phí cao và phát sinh bốn lỗi có chi phí thấp. Số lỗi tăng từ 7 lên 9, còn ECM giảm từ 0,111186 xuống 0,086836. Với 13 chỉ tiêu, ECM tăng từ 0,023474 lên 0,029124. [Báo cáo chi phí](reports/05_bayes_decision/README.md) trình bày cả trường hợp đảo chiều nhầm lẫn.

## Bản trình duyệt

Mở demo trực tuyến hoặc tải ZIP có tên ứng dụng trong mục Releases. Giải nén toàn bộ rồi mở `index.html` bằng Chrome hoặc Edge. Bản này dùng các tham số và kết quả đã tính trước. Xem [hướng dẫn đóng gói](demo/README.md).

Trong **Tổng quan**, chọn số thứ tự để xem dự đoán khi quan sát được giữ lại. Các màn hình khám phá dữ liệu, phép chiếu, so sánh mô hình và lựa chọn chỉ tiêu cho phép tra cứu kết quả từ 178 quan sát. Trong **Dự đoán**, nhập ba hoặc 13 chỉ tiêu cho một quan sát mới. Trong **Chi phí phân loại**, chọn kịch bản hoặc điều chỉnh sáu mức chi phí để xem những quyết định thay đổi.

Bộ ba dùng khi dự đoán mới gồm flavonoid, cường độ màu và proline, được chọn từng bước. Bộ ba ít lỗi nhất khi khảo sát toàn bộ tổ hợp gồm hàm lượng cồn, flavonoid và sắc độ.

## Chạy trên máy

Nếu chỉ dùng ứng dụng, hãy mở bản web hoặc ZIP. Các lệnh sau dành cho việc tái lập nghiên cứu. Cài Node.js 24 để chạy cả kiểm thử đối chiếu JavaScript.

Cài [uv](https://docs.astral.sh/uv/) và chạy các lệnh sau tại thư mục gốc của repo.

```bash
uv sync --locked --python 3.12
uv run python -m wine_lab.audit
uv run python -m wine_lab.discriminant
uv run python -m wine_lab.comparison
uv run python -m wine_lab.selection
uv run python -m wine_lab.bayes
uv run python -m wine_lab.publication
uv run python -m demo.build
uv run python -m pytest -q
```

Mỗi lệnh phân tích tạo lại bảng và biểu đồ trong [thư mục báo cáo](reports/README.md) tương ứng với notebook. Lệnh `wine_lab.audit` còn ghi dữ liệu và cờ IQR vào `data/processed/`. Thêm `--refresh` để tải lại dữ liệu từ UCI.

## Tài liệu và mã nguồn

| Nội dung | Tệp |
| --- | --- |
| Thiết kế nghiên cứu | [Đề cương](docs/research-plan.md) · [Lộ trình](docs/roadmap.md) |
| Khám phá dữ liệu | [Notebook](notebooks/01_data_exploration.ipynb) · [Thống kê](reports/01_data_exploration/summary.csv) · [Tương quan](reports/01_data_exploration/correlation.csv) |
| Phân tích phân biệt | [Notebook 02](notebooks/02_discriminant_analysis.ipynb) · [Mã nguồn](wine_lab/discriminant.py) · [Kiểm thử](tests/test_discriminant.py) · [Đồ thị Q–Q](reports/02_discriminant_analysis/mahalanobis.png) |
| So sánh mô hình | [Notebook 03](notebooks/03_model_comparison.ipynb) · [Mã nguồn](wine_lab/comparison.py) · [Kiểm thử](tests/test_comparison.py) · [Kết quả](reports/03_model_comparison/summary.csv) |
| Lựa chọn chỉ tiêu | [Notebook 04](notebooks/04_feature_selection.ipynb) · [Mã nguồn](wine_lab/selection.py) · [Kiểm thử](tests/test_selection.py) · [Kết quả](reports/04_feature_selection/exhaustive/subsets.csv) |
| Quyết định Bayes | [Notebook 05](notebooks/05_bayes_decision.ipynb) · [Mã nguồn](wine_lab/bayes.py) · [Kiểm thử](tests/test_bayes.py) · [Kết quả](reports/05_bayes_decision/summary.csv) |
| Ứng dụng và tổng kết | [Demo](demo/README.md) · [Kiểm thử web](tests/test_demo.py) · [Tham số](wine_lab/publication.py) · [Kiểm thử](tests/test_publication.py) · [Báo cáo](reports/06_publication/README.md) |
| Kiểm tra dữ liệu | [Mã nguồn](wine_lab/audit.py) · [Kiểm thử](tests/test_audit.py) · [Kết quả](reports/01_data_exploration/audit.json) |

## Nguồn dữ liệu và giấy phép

Giao diện sử dụng [Figtree](https://github.com/erikdkennedy/figtree) theo [SIL Open Font License 1.1](demo/OFL.txt).

S. Aeberhard và M. Forina, [Wine](https://doi.org/10.24432/C5PC7J), UCI Machine Learning Repository. Dữ liệu được phân phối theo [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
