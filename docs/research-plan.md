# Đề cương nghiên cứu Wine Discriminant Lab

## 1. Câu hỏi và phạm vi

Với 178 mẫu UCI Wine, mô hình dùng tối đa 5 trong 13 chỉ tiêu có đạt độ chính xác 95% khi nhận diện ba giống nho không? Khi giảm số phép đo, nhóm nào phát sinh thêm lỗi và những biến nào được chọn ổn định?

Đơn vị phân tích là một mẫu rượu. Mỗi mẫu có nhãn danh nghĩa 1, 2 hoặc 3. Phạm vi kết luận giới hạn ở dữ liệu này. Số biến chỉ phản ánh số chỉ tiêu đầu vào. Muốn tính mức tiết kiệm tiền cần có bảng giá và quy trình xét nghiệm.

## 2. Dữ liệu và phương án đối chứng

Sử dụng [UCI Wine](https://doi.org/10.24432/C5PC7J) với 178 mẫu và 13 chỉ tiêu. Giữ toàn bộ quan sát, kể cả các mẫu có giá trị nằm ngoài hàng rào IQR. So sánh hai phương án LDA trên cùng lượt chia dữ liệu để đo tác động của giới hạn năm chỉ tiêu. Mức 95% là mục tiêu cần kiểm chứng.

## 3. Thiết kế thực nghiệm

1. **Kiểm tra dữ liệu.** Theo [đặc tả](../data/README.md), kiểm tra thứ tự biến, nhãn, trùng lặp và cột ID. Vẽ phân phối, tương quan và ngoại lệ theo lớp. Đánh giá độ lệch chuẩn đa biến bằng đồ thị Q–Q của khoảng cách Mahalanobis bình phương, kiểm tra độ ổn định của hiệp phương sai.
2. **Phân biệt.** So sánh PCA với hai trục Fisher. Tách rõ hình mô tả toàn mẫu và phép chiếu dùng cho dự báo. Kiểm tra nghiệm Fisher qua không gian chiếu vì dấu của vector riêng có thể đảo.
3. **Đối chứng.** So sánh dự đoán lớp phổ biến nhất, LDA, QDA, LDA co rút và logistic đa thức trên cùng lượt chia. Triển khai LDA/QDA bằng NumPy và đối chiếu với scikit-learn khi dùng cùng quy ước hiệp phương sai và tiên nghiệm.
4. **Thí nghiệm chính.** So sánh LDA đủ 13 biến với LDA chọn 5 biến bằng tỷ số biến động giữa nhóm trên biến động nội nhóm. Cả hai dùng tiên nghiệm đều. Xếp hạng lại trên từng tập huấn luyện. Báo cáo thêm tần suất chọn và số mẫu đổi từ đúng sang sai theo lớp.
5. **Tối ưu số biến.** Trong vòng trong, thử k từ 1 đến 13. Chọn k nhỏ nhất có accuracy trung bình đạt 95%. Nếu không có, chọn accuracy cao nhất, ưu tiên ít biến khi hòa và ghi nhận không đạt. Báo cáo riêng phương án giới hạn k ≤ 5. Chỉ chạy tìm kiếm toàn bộ 8.191 tập con như nghiên cứu mở rộng trong vòng trong.
6. **Quyết định Bayes.** Đặt C[i,j] là chi phí khi nhãn thật i bị dự đoán thành j. Chọn j tối thiểu hóa tổng P(i|x) × C[i,j] theo i. Kiểm tra chi phí đồng đều cho cùng quyết định với xác suất lớn nhất. Ghi rõ mọi ma trận giả lập.

## 4. Đánh giá và diễn giải

- Dùng 5 phần phân tầng vòng ngoài, lặp 10 lần với seed 42–51. Vòng trong dùng 4 phần phân tầng cho chọn biến và siêu tham số. Lưu chỉ số chia để các mô hình dùng cùng mẫu kiểm tra.
- Chỉ học chuẩn hóa, xử lý ngoại lệ, phép chiếu và thứ hạng biến từ phần huấn luyện tương ứng. Giữ toàn bộ mẫu kiểm tra. Mỗi lần lặp phải có đúng 178 dự đoán ngoài mẫu cho mỗi phương án.
- Chỉ tiêu chính là accuracy trung bình qua 10 lần lặp. Kèm macro F1, recall từng lớp, log loss, ma trận nhầm lẫn, số biến và chênh lệch accuracy theo cặp. Báo cáo khoảng biến thiên giữa các lần lặp. Các dự đoán lặp lại trên cùng mẫu có tương quan.
- Tách APER và LOOCV để đối chiếu chương 11. Không dùng APER chọn mô hình. Vì giả thuyết 5 biến đã hình thành sau khi xem dữ liệu, mọi kết luận vẫn là kiểm chứng nội bộ. Cần mẫu mới để xác nhận độc lập.

## 5. Bố cục báo cáo cuối

1. Bài toán, nguồn dữ liệu và giới hạn suy luận.
2. Fisher, quy tắc Bayes và giả định của LDA/QDA.
3. Kiểm tra dữ liệu và thiết kế đánh giá.
4. So sánh mô hình và phân tích những mẫu dễ nhầm.
5. Đường cong số biến, độ ổn định và tác động của chi phí sai.
6. Kết luận về ngưỡng 95%, hạn chế và nhu cầu kiểm chứng ngoài mẫu.
