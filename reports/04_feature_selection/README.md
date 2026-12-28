# 04 · Lựa chọn chỉ tiêu phân loại giống nho

[Mục lục](../README.md) · [Tiếp theo · Quyết định Bayes](../05_bayes_decision/README.md)

[Notebook 04](../../notebooks/04_feature_selection.ipynb) và lệnh `uv run --locked python -m wine_lab.selection` dùng [dữ liệu UCI Wine](../../data/README.md) và cùng quy tắc đánh giá với [M3](../03_model_comparison/README.md).

## Khảo sát tổ hợp

[Bảng đầy đủ](exhaustive/subsets.csv) có 2.379 dòng. Mỗi dòng ghi số biến, tên biến, số lượt dùng QDA, số lỗi, tỷ lệ sai chung, độ chính xác, tỷ lệ sai theo lớp và ECM. Các cột `n11` đến `n33` ghi ma trận nhầm lẫn với chỉ số hàng là lớp thực tế và chỉ số cột là lớp dự đoán.

[Bảng đồng hạng](exhaustive/best.csv) giữ tất cả tổ hợp ít lỗi nhất theo từng số biến. [Dự đoán từng quan sát](exhaustive/best_predictions.csv) cho biết những lỗi nào khác nhau giữa các tổ hợp này. [Biểu đồ](exhaustive/subsets.png) hiển thị độ chính xác cao nhất ở từng mức. Năm tổ hợp ba biến đạt ít nhất 95%. Bộ ba hàm lượng cồn, flavonoid và sắc độ sai bốn quan sát. Kết quả sau lựa chọn cần được kiểm chứng trên mẫu độc lập.

## Phân tích bổ sung theo tiêu chuẩn Fisher

Mỗi phương án có 178 dự đoán ngoài mẫu. Cột `row` là số thứ tự của quan sát được giữ lại, tính từ 1. Cột `option` ghi số biến cố định hoặc `auto` nếu số biến được chọn từ tập huấn luyện. Cột `k` ghi số biến thực tế. Các tỷ lệ trong CSV ở dạng thập phân.

| Tệp | Cách đọc |
| --- | --- |
| [ranking.csv](stepwise/ranking.csv) | Biến được thêm ở từng bước và trị riêng lớn nhất của tập biến sau bước đó. |
| [frequency.csv](stepwise/frequency.csv) | Số lượt chọn trong 178 lượt Lachenbruch và số phần mẫu có chọn biến đó trong 4 phần. |
| [batches.csv](stepwise/batches.csv) | Thứ tự thêm biến trong bốn phần mẫu không giao nhau, chia ngẫu nhiên theo lớp với giá trị khởi tạo 42. |
| [choices.csv](stepwise/choices.csv) | Số lỗi trên 177 quan sát huấn luyện khi xét từng số biến và số biến được chọn. |
| [predictions.csv](stepwise/predictions.csv) | Nhãn thực tế, phương pháp, giá trị p của Box’s M và nhãn dự đoán cho mỗi phương án. |
| [summary.csv](stepwise/summary.csv) | Số lỗi, tỷ lệ sai, độ chính xác, tỷ lệ sai theo lớp và ECM. |
| [confusion.csv](stepwise/confusion.csv) | Mỗi hàng ứng với một lớp thực tế của một phương án. Ba cột cuối là số quan sát được xếp vào mỗi lớp. |
| [changes.csv](stepwise/changes.csv) | Dự đoán với 13 và 5 chỉ tiêu cùng hai cột đánh dấu chuyển từ đúng sang sai và ngược lại. |

[Độ chính xác theo số chỉ tiêu](stepwise/accuracy.png) · [Ma trận nhầm lẫn](stepwise/confusion.png)

Ở phương án tự chọn, 177 lượt dùng ba chỉ tiêu và một lượt dùng bốn chỉ tiêu. Cả 178 lượt kiểm tra đều tách biệt với bước lựa chọn. Mốc 95% tương ứng với ít nhất 170 dự đoán đúng. ECM dùng xác suất tiên nghiệm bằng nhau, chi phí phân loại đúng bằng 0 và chi phí sai bằng 1.

Trong các phương án cố định từ một đến năm chỉ tiêu, chỉ ba chỉ tiêu đạt mục tiêu (171/178). Năm chỉ tiêu cho 169/178 dự đoán đúng. Việc chia bốn phần chỉ phục vụ mô tả độ ổn định. Chưa có mẫu độc lập để kiểm chứng.
