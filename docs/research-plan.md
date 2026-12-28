# Đề cương nghiên cứu Wine Discriminant Lab

## 1. Câu hỏi và phạm vi

Với 178 quan sát trong bộ dữ liệu UCI Wine, mô hình dùng tối đa 5 trong 13 chỉ tiêu có đạt độ chính xác 95% khi nhận diện ba giống nho không? Khi giảm số phép đo, nhóm nào phát sinh thêm lỗi và những biến nào được chọn ổn định?

Mẫu nghiên cứu gồm 178 quan sát. Mỗi quan sát tương ứng với một dòng dữ liệu, gồm 13 giá trị đo và một nhãn giống nho (1, 2 hoặc 3). Phạm vi kết luận giới hạn ở dữ liệu này. Số biến chỉ phản ánh số chỉ tiêu đầu vào. Muốn tính mức tiết kiệm tiền cần có bảng giá và quy trình xét nghiệm.

## 2. Dữ liệu và phương án đối chứng

Sử dụng [UCI Wine](https://doi.org/10.24432/C5PC7J) với 178 quan sát và 13 chỉ tiêu. Giữ toàn bộ quan sát, kể cả các quan sát có giá trị nằm ngoài hàng rào IQR. So sánh hai phương án phân loại trên cùng lượt chia dữ liệu để đo tác động của giới hạn năm chỉ tiêu. Mức 95% là mục tiêu cần kiểm chứng.

## 3. Thiết kế thực nghiệm

1. **Kiểm tra dữ liệu.** Theo [đặc tả](../data/README.md), kiểm tra thứ tự biến, nhãn, trùng lặp và cột ID. Vẽ phân phối, tương quan và ngoại lệ theo lớp. Đánh giá mức độ phù hợp với phân phối chuẩn đa biến bằng đồ thị Q–Q của khoảng cách Mahalanobis bình phương, kiểm tra độ ổn định của hiệp phương sai.
2. **Phân biệt.** Kiểm định Box's M trên tập huấn luyện ở mức 5%. Nếu p ≤ 0,05, bác bỏ giả thuyết đồng nhất hiệp phương sai và chọn QDA. Nếu p > 0,05, chưa đủ cơ sở bác bỏ giả thuyết này, chọn LDA và minh họa bằng Fisher. PCA chỉ dùng để mô tả.
3. **Đối chứng.** Ước lượng riêng LDA và QDA trên cùng 177 quan sát của mỗi lượt, dùng lớp phổ biến nhất làm mốc. QDA dùng hiệp phương sai mẫu của từng lớp, LDA dùng hiệp phương sai gộp. Đối chiếu điểm phân biệt với logarit mật độ chuẩn đa biến khi dùng cùng hiệp phương sai và tiên nghiệm.
4. **Khảo sát tổ hợp.** Xét 2.379 tổ hợp từ một đến năm biến. Dùng phương pháp Lachenbruch cho từng tổ hợp cố định. Tính lại Box’s M trên từng tập huấn luyện. Đếm số tổ hợp đạt 95% và giữ mọi tổ hợp đồng hạng theo số lỗi thấp nhất ở từng mức. So sánh với đủ 13 biến. Sai số nhỏ nhất sau khi khảo sát có thể thấp hơn sai số khi áp dụng trên mẫu mới.
5. **Phân tích bổ sung.** Trên từng tập huấn luyện, thêm biến cho tỷ số Fisher cực đại lớn nhất theo hướng phân biệt thứ nhất. Mỗi trung bình lớp có trọng số bằng nhau khi lập ma trận giữa các lớp. Chia mẫu thành bốn phần không giao nhau để mô tả tần suất chọn biến. So sánh tỷ lệ sai của từng phương án rút gọn trên cùng các quan sát. Kiểm tra mục tiêu đạt độ chính xác 95% với tối đa 5 chỉ tiêu. Báo cáo riêng kết quả khi cố định số biến từ 1 đến 5 và khi chọn số biến trên tập huấn luyện. Trong phương án sau, áp dụng lại phương pháp Lachenbruch trên 177 quan sát huấn luyện. Chọn số biến nhỏ nhất đạt 95% trên tập này. Nếu không có, chọn phương án ít lỗi nhất, ưu tiên ít biến hơn khi hòa. Chọn biến từng bước và kiểm định Box’s M lại khi bỏ từng quan sát.
6. **Quyết định Bayes.** Đặt C[i,j] là chi phí khi nhãn thật i bị dự đoán thành j. Chọn j tối thiểu hóa tổng P(i|x) × C[i,j] theo i. Kiểm tra chi phí đồng đều cho cùng quyết định với xác suất lớn nhất. Dùng đủ 13 chỉ tiêu và chọn lại ba chỉ tiêu từng bước trên từng tập huấn luyện. So sánh hai quy tắc dưới cùng ma trận chi phí. Mọi lỗi có chi phí 1 ở mức cơ sở. Hai kịch bản giả định lần lượt tăng chi phí nhầm 2 → 1 hoặc 1 → 2 lên 5. Dự đoán đúng luôn có chi phí 0.

## 4. Đánh giá và diễn giải

- Theo phương pháp Lachenbruch, mỗi quan sát được dự đoán một lần khi không thuộc tập huấn luyện. Mỗi hàng của ma trận nhầm lẫn là một lớp thực tế, mỗi cột là một lớp dự đoán.
- Tỷ lệ phân loại sai là tổng số lỗi chia cho cỡ mẫu. Độ chính xác bằng một trừ tỷ lệ sai. Tỷ lệ sai theo lớp được tính trên số quan sát thực tế của lớp tương ứng.
- Chi phí kỳ vọng của việc phân loại sai (ECM) được ước lượng từ xác suất tiên nghiệm, chi phí từng loại sai và các tỷ lệ theo hàng. M3 giả định ba lớp có xác suất tiên nghiệm bằng nhau, chi phí đúng bằng 0 và chi phí sai bằng 1. Đây là đơn vị quy ước.
- Báo cáo riêng APER và sai số theo phương pháp Lachenbruch. Không dùng APER chọn mô hình. Vì giả thuyết 5 biến đã hình thành sau khi xem dữ liệu, mọi kết luận vẫn là kiểm chứng nội bộ. Cần một mẫu độc lập để kiểm chứng kết quả.

## 5. Bố cục báo cáo cuối

1. Bài toán, nguồn dữ liệu và giới hạn suy luận.
2. Fisher, quy tắc Bayes và giả định của LDA/QDA.
3. Kiểm tra dữ liệu và thiết kế đánh giá.
4. So sánh mô hình và phân tích những quan sát dễ phân loại sai.
5. Đường cong số biến, độ ổn định và tác động của chi phí sai.
6. Kết luận về ngưỡng 95%, hạn chế và nhu cầu kiểm chứng ngoài mẫu.
