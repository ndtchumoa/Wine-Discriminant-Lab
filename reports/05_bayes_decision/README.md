# 05 · Quyết định Bayes và chi phí phân loại sai

[Mục lục](../README.md) · [Báo cáo tổng hợp](../06_publication/README.md) · [Notebook 05](../../notebooks/05_bayes_decision.ipynb) · [Mã nguồn](../../wine_lab/bayes.py)

Với 178 quan sát, mỗi lượt ước lượng xác suất hậu nghiệm trên cơ sở 177 quan sát huấn luyện. Hai phương án dùng đủ 13 chỉ tiêu hoặc chọn lại ba chỉ tiêu từng bước theo Fisher. Ba lớp có xác suất tiên nghiệm bằng nhau.

## Chi phí giả định

Dự đoán đúng có chi phí 0. Kịch bản cơ sở gán chi phí 1 cho mọi lỗi. Hai kịch bản còn lại lần lượt tăng chi phí nhầm lớp 2 sang lớp 1 hoặc lớp 1 sang lớp 2 lên 5. Các lỗi khác vẫn có chi phí 1. Đây là đơn vị giả định, không phải giá xét nghiệm.

Trong mỗi kịch bản, cùng một ma trận chi phí được dùng để đánh giá cả quy tắc chọn lớp có xác suất hậu nghiệm lớn nhất (`map`) và quy tắc tối thiểu hóa chi phí kỳ vọng có điều kiện (`bayes`).

![So sánh ECM theo từng ma trận chi phí](ecm.png)

Hai hình có thang đo khác nhau. Khi tăng chi phí nhầm lớp 2 thành lớp 1 lên 5, với ba chỉ tiêu, số lỗi tăng từ 7 lên 9 nhưng ECM giảm từ 0,111186 xuống 0,086836. Với 13 chỉ tiêu, quan sát 26 chuyển từ đúng sang sai, quan sát 82 vẫn sai. ECM tăng từ 0,023474 lên 0,029124.

## Bảng kết quả

| Tệp | Nội dung |
| --- | --- |
| [costs.csv](costs.csv) | Hàng là lớp thực tế, cột là lớp dự đoán trong từng kịch bản |
| [decisions.csv](decisions.csv) | Xác suất hậu nghiệm, chi phí kỳ vọng của ba quyết định và hai nhãn dự đoán cho từng quan sát |
| [confusion.csv](confusion.csv) | Ma trận nhầm lẫn theo kịch bản, số chỉ tiêu và quy tắc |
| [summary.csv](summary.csv) | Số lỗi, tỷ lệ sai, độ chính xác, tỷ lệ sai theo lớp và ECM |

Chạy `uv run --locked python -m wine_lab.bayes` để tạo lại báo cáo. Phần 4 của notebook cho phép thử ma trận chi phí khác mà không ghi đè các bảng trên.
