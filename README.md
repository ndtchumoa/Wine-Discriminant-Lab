# Wine Discriminant Lab

**Phân biệt ba giống nho từ các chỉ tiêu hóa học của rượu vang**

[Mở demo trực tuyến](https://ndtchumoa.github.io/Wine-Discriminant-Lab/) · [Chạy trên máy](#cài-đặt-và-chạy) · [Notebook phân tích](#notebook-phân-tích) · [Kết quả](#kết-quả-phân-tích) · [Đề cương](docs/research-plan.md)

Cần đo ít nhất bao nhiêu chỉ tiêu để phân loại đúng 95% số quan sát trong mẫu Wine? Trong 2.379 tổ hợp từ một đến năm chỉ tiêu, **ba là số chỉ tiêu ít nhất đạt mục tiêu**. Hàm lượng cồn, flavonoid và sắc độ cho kết quả tốt nhất trong nhóm này, với **174/178 quan sát đúng (97,75%)**. Khi dùng đủ 13 chỉ tiêu, QDA phân loại đúng **177/178 quan sát (99,44%)**.

[![Tổng quan Wine với vị trí và xác suất hậu nghiệm của quan sát thứ 82](docs/images/overview.png)](https://ndtchumoa.github.io/Wine-Discriminant-Lab/)

## Chức năng

- **Khám phá dữ liệu** — So sánh phân phối theo giống nho, xem vị trí từng quan sát trên hai trục PCA hoặc Fisher.
- **So sánh LDA và QDA** — Chọn hai chỉ tiêu, xem ranh giới phân loại và đối chiếu dự đoán của hai mô hình tại cùng một điểm.
- **Mô phỏng Lachenbruch** — Theo dõi từng lượt giữ lại một quan sát, ước lượng lại mô hình, dự đoán và cập nhật ma trận nhầm lẫn.
- **Lựa chọn chỉ tiêu và dự đoán** — Lọc tổ hợp theo độ chính xác, nhập các giá trị đo mới và thay đổi chi phí phân loại sai.
- **Phân tích CSV và trình bày kết quả** — Chọn cột lớp và các biến số, trình chiếu, xuất bảng dự đoán hoặc lưu báo cáo PDF.

Ảnh và chức năng trên tương ứng với [bản mã nguồn v1.1.0](demo/README.md). Bản công khai hiện tại là [v1.0.0](https://github.com/ndtchumoa/Wine-Discriminant-Lab/releases/tag/demo-v1.0.0).

## Kết quả phân tích

Mẫu Wine gồm 178 quan sát thuộc ba lớp, lần lượt có 59, 71 và 48 quan sát. Mỗi lượt đánh giá theo phương pháp Lachenbruch giữ lại một quan sát để kiểm tra và dùng 177 quan sát còn lại để ước lượng mô hình. Với 13 chỉ tiêu, [kiểm định Box’s M](reports/02_discriminant_analysis/README.md) bác bỏ giả thuyết đồng nhất các ma trận hiệp phương sai ở mức 5% trong cả 178 lượt. Theo quy ước của nghiên cứu, cả 178 lượt đều chọn QDA.

| Phương án | Tỷ lệ sai | Độ chính xác | Sai lớp 1 | Sai lớp 2 | Sai lớp 3 | ECM ước lượng |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Lớp phổ biến nhất | 60,11% | 39,89% | 100% | 0% | 100% | 0,666667 |
| LDA | 1,12% | 98,88% | 0% | 2,82% | 0% | 0,009390 |
| QDA | 0,56% | 99,44% | 0% | 1,41% | 0% | 0,004695 |

LDA nhầm quan sát thứ 97 và 122. QDA nhầm quan sát thứ 82. Cả ba quan sát đều thuộc lớp 2.

Tỷ lệ sai của mỗi lớp dùng số quan sát thực tế thuộc lớp đó làm mẫu số. ECM giả định ba lớp có xác suất tiên nghiệm bằng nhau, mỗi lỗi tốn 1 đơn vị và dự đoán đúng có chi phí bằng 0. Theo giả định này, ECM bằng trung bình cộng của ba tỷ lệ sai theo lớp viết dưới dạng số thập phân.

[Ma trận nhầm lẫn](reports/03_model_comparison/confusion.png) · [Dự đoán theo quan sát](reports/03_model_comparison/predictions.csv)

### Lựa chọn chỉ tiêu

| Số chỉ tiêu | Số tổ hợp | Đạt ít nhất 95% | Số lỗi ít nhất | Độ chính xác cao nhất |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 13 | 0 | 35 | 80,34% |
| 2 | 78 | 0 | 12 | 93,26% |
| 3 | 286 | 5 | 4 | 97,75% |
| 4 | 715 | 64 | 3 | 98,31% |
| 5 | 1.287 | 288 | 1 | 99,44% |

Bộ ba **hàm lượng cồn, flavonoid và sắc độ** được xác định sau khi so sánh [toàn bộ tổ hợp](reports/04_feature_selection/exhaustive/subsets.csv) trên cùng một mẫu. Cần kiểm chứng kết quả 97,75% trên mẫu độc lập.

Khi [chọn lại ba chỉ tiêu theo tiêu chuẩn Fisher](reports/04_feature_selection/README.md) trong từng tập huấn luyện, cả 178 lượt đều chọn **flavonoid, cường độ màu và proline**. Phương án này đạt 171/178 (96,07%) và được dùng trong chế độ dự đoán với ba chỉ tiêu.

### Chi phí phân loại sai

Giả sử nhầm lớp 2 thành lớp 1 tốn 5 đơn vị, mỗi lỗi khác tốn 1 đơn vị. Với ba chỉ tiêu chọn từng bước, [quy tắc Bayes](reports/05_bayes_decision/README.md) sửa được hai lỗi có chi phí cao và phát sinh bốn lỗi có chi phí thấp. Số lỗi tăng từ 7 lên 9 trong khi chi phí kỳ vọng của việc phân loại sai (ECM) giảm từ 0,111186 xuống 0,086836.

## Cài đặt và chạy

**Dùng ứng dụng.** Mở [demo trực tuyến](https://ndtchumoa.github.io/Wine-Discriminant-Lab/) hoặc [tải ZIP](https://github.com/ndtchumoa/Wine-Discriminant-Lab/releases/latest), giải nén toàn bộ và mở `index.html` bằng Chrome hoặc Edge.

**Chạy từ mã nguồn.** Cài [uv](https://docs.astral.sh/uv/). Để chạy cả kiểm thử JavaScript, cài thêm Node.js 24.

```bash
git clone https://github.com/ndtchumoa/Wine-Discriminant-Lab.git
cd Wine-Discriminant-Lab
uv sync --locked --python 3.12
uv run --locked python -m demo.build
```

Mở `dist/pages/index.html`. Xem [hướng dẫn nhập CSV và đóng gói](demo/README.md).

**Tái lập nghiên cứu.** Chạy lần lượt các lệnh sau từ thư mục gốc để tạo lại kết quả, cập nhật demo và kiểm thử.

```bash
uv run --locked python -m wine_lab.audit
uv run --locked python -m wine_lab.discriminant
uv run --locked python -m wine_lab.comparison
uv run --locked python -m wine_lab.selection
uv run --locked python -m wine_lab.bayes
uv run --locked python -m wine_lab.publication
uv run --locked python -m demo.build
uv run --locked python -m pytest -q
```

Mỗi lệnh phân tích tạo lại bảng và biểu đồ trong [thư mục báo cáo](reports/README.md) tương ứng với notebook. Lệnh `wine_lab.audit` còn ghi dữ liệu và cờ IQR vào `data/processed/`. Thêm `--refresh` để tải lại dữ liệu từ UCI.

## Notebook phân tích

| Notebook | Câu hỏi nghiên cứu | Kết quả |
| --- | --- | --- |
| [01 · Khám phá dữ liệu](notebooks/01_data_exploration.ipynb) | Các chỉ tiêu phân bố thế nào ở từng giống nho? | [Biểu đồ phân phối](reports/01_data_exploration/cultivars.png) |
| [02 · Phân tích phân biệt](notebooks/02_discriminant_analysis.ipynb) | Có thể dùng chung ma trận hiệp phương sai cho ba lớp không? | [Kiểm định Box’s M](reports/02_discriminant_analysis/box_m.csv) |
| [03 · So sánh mô hình](notebooks/03_model_comparison.ipynb) | LDA và QDA phân loại sai ở lớp nào? | [Bảng so sánh](reports/03_model_comparison/summary.csv) |
| [04 · Lựa chọn chỉ tiêu](notebooks/04_feature_selection.ipynb) | Có thể giảm số phép đo đến mức nào? | [Các tổ hợp ít lỗi nhất](reports/04_feature_selection/exhaustive/best.csv) |
| [05 · Quyết định Bayes](notebooks/05_bayes_decision.ipynb) | Chi phí từng loại sai ảnh hưởng thế nào đến quyết định? | [Bảng ECM](reports/05_bayes_decision/summary.csv) |

## Tài liệu và mã nguồn

### Cấu trúc thư mục

```text
Wine-Discriminant-Lab/
├── data/         Dữ liệu Wine và mô tả chỉ tiêu
├── demo/         Ứng dụng trình duyệt và công cụ đóng gói
├── docs/         Đề cương, lộ trình và ảnh giao diện
├── notebooks/    Năm notebook phân tích
├── reports/      Bảng, biểu đồ và báo cáo tổng hợp
├── tests/        Kiểm thử Python và đối chiếu JavaScript
└── wine_lab/     Mã nguồn phân tích thống kê
```

### Tài liệu và dữ liệu

[Đề cương](docs/research-plan.md) · [Lộ trình](docs/roadmap.md) · [Dữ liệu](data/README.md) · [Hướng dẫn notebook](notebooks/README.md) · [Bảng kết quả](reports/README.md) · [Báo cáo tổng hợp](reports/06_publication/README.md)

Giao diện sử dụng [Figtree](https://github.com/erikdkennedy/figtree) theo [SIL Open Font License 1.1](demo/OFL.txt).

S. Aeberhard và M. Forina, [Wine](https://doi.org/10.24432/C5PC7J), UCI Machine Learning Repository. Dữ liệu được phân phối theo [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
