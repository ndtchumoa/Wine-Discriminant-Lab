# Kết quả phân tích Wine

[Trang chính](../README.md) · [Notebook](../notebooks/README.md) · [Dữ liệu](../data/README.md)

| Báo cáo | Câu hỏi | Kết quả chính |
| --- | --- | --- |
| [01 · Khám phá dữ liệu](01_data_exploration/README.md) | Ba giống nho khác nhau ở những chỉ tiêu nào? | [Trung vị theo lớp](01_data_exploration/medians.csv) · [Phân phối](01_data_exploration/cultivars.png) |
| [02 · Phân tích phân biệt](02_discriminant_analysis/README.md) | Có thể dùng chung ma trận hiệp phương sai cho ba lớp không? | [Kiểm định Box’s M](02_discriminant_analysis/box_m.csv) · [Dự đoán](02_discriminant_analysis/predictions.csv) |
| [03 · So sánh mô hình](03_model_comparison/README.md) | LDA và QDA phân loại sai ở những lớp nào? | [Bảng tổng hợp](03_model_comparison/summary.csv) · [Ma trận nhầm lẫn](03_model_comparison/confusion.png) |
| [04 · Lựa chọn chỉ tiêu](04_feature_selection/README.md) | Cần ít nhất bao nhiêu chỉ tiêu để đạt 95% trên mẫu này? | [Các tổ hợp ít lỗi nhất](04_feature_selection/exhaustive/best.csv) · [Kết quả chọn từng bước](04_feature_selection/stepwise/summary.csv) |
| [05 · Quyết định Bayes](05_bayes_decision/README.md) | Chi phí từng loại sai ảnh hưởng thế nào đến quyết định phân loại? | [Bảng tổng hợp](05_bayes_decision/summary.csv) · [Biểu đồ ECM](05_bayes_decision/ecm.png) |

## Tổng kết

[06 · Báo cáo tổng hợp](06_publication/README.md) trình bày kết quả, giới hạn nghiên cứu và cách tái lập. Xem [tham số ứng dụng](06_publication/parameters.json) và [môi trường tính toán](06_publication/environment.json).

## Cách đọc kết quả

Trong các bảng dự đoán, `row` là số thứ tự của quan sát trong dữ liệu gốc, bắt đầu từ 1. Các ma trận nhầm lẫn có hàng là lớp thực tế và cột là lớp dự đoán. Các tỷ lệ trong CSV được ghi dưới dạng số thập phân.

Báo cáo 04 tách hai cách đánh giá. Phần [khảo sát tổ hợp](04_feature_selection/exhaustive/subsets.csv) so sánh 2.379 tập biến cố định. Phần [lựa chọn từng bước](04_feature_selection/stepwise/frequency.csv) cho biết các biến được chọn thường xuyên đến đâu khi thay đổi tập huấn luyện.
