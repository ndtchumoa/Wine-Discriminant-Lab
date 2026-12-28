# 02 · Phân tích phân biệt

[Mục lục](../README.md) · [Notebook 02](../../notebooks/02_discriminant_analysis.ipynb) · [Tiếp theo · So sánh mô hình](../03_model_comparison/README.md)

Kiểm định Box’s M bác bỏ giả thuyết ba lớp có cùng ma trận hiệp phương sai ở mức 5%. Quy trình chọn QDA trong cả 178 lượt đánh giá. Quan sát thứ 82 thuộc lớp 2 được xếp vào lớp 1.

| Tệp | Nội dung |
| --- | --- |
| [covariance.csv](covariance.csv) | Hạng, số điều kiện của ma trận tương quan và khoảng cách Mahalanobis bình phương lớn nhất theo lớp |
| [mahalanobis.png](mahalanobis.png) | Đồ thị Q–Q theo từng giống nho |
| [box_m.csv](box_m.csv) | Thống kê kiểm định, bậc tự do, giá trị p và phương pháp được chọn trên toàn mẫu |
| [projection.png](projection.png) | Phân bố các quan sát trên hai thành phần chính đầu tiên |
| [predictions.csv](predictions.csv) | Nhãn thực tế, dự đoán trên tập huấn luyện và dự đoán khi giữ lại từng quan sát |

Chạy `uv run --locked python -m wine_lab.discriminant` từ thư mục gốc để tạo lại kết quả.
