# Dữ liệu UCI Wine

Bộ [Wine](https://archive.ics.uci.edu/dataset/109/wine) của S. Aeberhard và M. Forina được lưu tại UCI Machine Learning Repository và phân phối theo giấy phép [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [DOI của bộ dữ liệu](https://doi.org/10.24432/C5PC7J).

## Cấu trúc dữ liệu

Mẫu nghiên cứu gồm 178 quan sát. Mỗi quan sát tương ứng với một dòng trong tệp [wine.data](source/wine.data). Tệp không có hàng tiêu đề. Cột đầu tiên là mã giống nho. Ba lớp 1, 2 và 3 lần lượt có 59, 71 và 48 quan sát. Các mã này không biểu thị thứ hạng chất lượng.

| Thứ tự sau cột nhãn | Tên biến | Chỉ tiêu |
| ---: | --- | --- |
| 1 | `alcohol` | Hàm lượng cồn |
| 2 | `malic_acid` | Axit malic |
| 3 | `ash` | Tro |
| 4 | `alcalinity_of_ash` | Độ kiềm của tro |
| 5 | `magnesium` | Magie |
| 6 | `total_phenols` | Tổng phenol |
| 7 | `flavanoids` | Flavonoid |
| 8 | `nonflavanoid_phenols` | Phenol không thuộc nhóm flavonoid |
| 9 | `proanthocyanins` | Proanthocyanin |
| 10 | `color_intensity` | Cường độ màu |
| 11 | `hue` | Sắc độ |
| 12 | `od280_od315` | Tỷ số hấp thụ quang học OD280/OD315 |
| 13 | `proline` | Proline |

## Kiểm tra và xử lý

Bản gốc được tải ngày 25/12/2026 và giữ nguyên nội dung. Lệnh `uv run python -m wine_lab.audit --refresh` chỉ thay bản cục bộ khi mã SHA-256 của tệp tải về khớp với giá trị đã lưu. Xem [kết quả kiểm tra](../reports/01_data_exploration/audit.json) để tra cứu mã băm và địa chỉ tải.

Chương trình dừng nếu cấu trúc, số quan sát theo lớp hoặc dữ liệu đầu vào không hợp lệ, bao gồm giá trị thiếu, giá trị vô hạn và dòng trùng. Tệp `processed/wine.csv` có thêm tên cột và giữ nguyên thứ tự dòng. Vì dữ liệu gốc xếp theo lớp, chỉ 13 biến trong bảng được dùng để dự báo. Số dòng, nhãn, cờ ngoại lệ và mã lượt chia dữ liệu đều bị loại khỏi ma trận đầu vào.

Tệp `processed/flags.csv` đánh dấu ngoại lệ theo từng chỉ tiêu trên toàn mẫu. Các tứ phân vị được tính bằng nội suy tuyến tính. Cờ chỉ phục vụ mô tả. Phân tích chính giữ đủ 178 quan sát, kể cả khi một quan sát vượt ngưỡng IQR. Không lọc tập kiểm tra theo nhãn hoặc cờ ngoại lệ.

Dữ liệu không cung cấp chi phí xét nghiệm hoặc tập kiểm chứng độc lập.
