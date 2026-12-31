## 1. Phản biện kết quả

**Tôi chấm Claude 5/8 chuỗi đủ theo nghĩa thực dụng, Gemma 1/8.** Mức 7/8 quá rộng nếu yêu cầu bằng chứng cho từng quan hệ. Các file khớp `lock.txt`, nhưng hash không chứng minh thứ tự thực hiện.

| Câu | Đối chiếu đoạn gốc |
|---|---|
| 1 | Đạt. 1952 là năm người cuối cùng qua đời, không có người kế nhiệm. Chưa chứng minh ngày chính thức bãi bỏ chức vụ. |
| 2 | **Thiếu mắt xích.** [5] nói đài WWNQ ở Forest Acres phục vụ Columbia. Claude bỏ mất thông tin này. Cùng vùng đô thị không chứng minh giáp ranh hay phát sóng. |
| 3 | Đạt theo nhãn. [12] đếm số kỳ World Series, không phải số trận. M3 tự thêm Cobb là người thứ hai vượt 4.000, điều [11] không nói. Đáng chú ý, Yankees → MLB ở [3] biến mất trong M1–M2 rồi xuất hiện lại ở M3. |
| 4 | Đạt có điều kiện. [6] xác nhận chiến thắng năm 1993, không xác định người thắng kỳ tái tổ chức. Claude giữ đúng giới hạn này. |
| 5 | Đạt, cả hai model. M3 suy ra cách giải nghĩa SEAL từ môi trường hoạt động trước khi [17] xác nhận trực tiếp. |
| 6 | **Không đạt.** [19] chỉ gọi Carmen là ca nhạc sĩ Cleveland, Ohio, không nói nơi sinh. [3] đặt **Gold Hill**, không phải Cleveland, gần Cabarrus. Canada có căn cứ nhưng không phải quận. Nhãn vàng cũng lỗi. |
| 7 | **Không đạt.** Bản thân bằng chứng vàng cũng yếu, xem dưới. |
| 8 | Đạt. Ghép [1], [11], [5], [7] hợp lý. `16` và `sixteen` tương đương. |

**So sánh chưa công bằng.** Cùng ngân sách nhưng Claude còn thấy lịch sử, có dấu hiệu phục hồi fact đã bỏ ở câu 3. Gemma dùng đủ 400 ký tự cả tám câu, nhiều dòng bị cắt. `score.py` kiểm tra sự hiện diện đáp án, không kiểm tra quan hệ, và biến `G` không được dùng. Chưa có kết quả riêng chứng minh Gemma đọc memory Claude tốt đến đâu. Không thể xác định chắc kiến thức ngoài hay lịch sử đã giúp bao nhiêu.

## 2. Câu 7

Lỗi chọn lọc là chính. M1–M4 dùng 221, 289, 322, 236 ký tự. Có thể giữ `Appleton~Outagamie; Green Bay~Brown; Brown~Outagamie` dưới dạng đồng xuất hiện. Nhưng [1] nói đại diện chính trị, [7] nói chức vụ, [14] nói địa bàn trường học. Không đoạn nào xác nhận trực tiếp quan hệ thủ phủ hay giáp ranh. Giữ đủ dấu vết vẫn chưa đủ chứng minh đáp án.

## 3. Kết luận

Tám câu cho tín hiệu Claude chọn lọc tốt hơn. Chưa đạt ngưỡng ghi trước theo cách chấm trên, chưa thể kết luận nút thắt nén biến mất. Ghép fact vẫn đáng thử. Ghi trích dẫn và gán chủ thể muộn đặc biệt hữu ích để tránh nối nhầm như câu 6.

## 4. Một cơ chế nên thử

**Dành 100/400 ký tự cho quan hệ chưa gắn chủ thể**, ưu tiên cặp thực thể đúng kiểu câu hỏi, ghi kèm số đoạn, chỉ nâng thành fact khi có chứng cứ.

Bài gần nhất tôi nhớ là *HippoRAG* (2024), chưa xác minh.

Thử A/B tám câu, mỗi lượt mở ngữ cảnh mới, cùng model đọc cuối. Chấm riêng tỷ lệ giữ dấu vết, quan hệ được chứng minh và đáp án đúng.