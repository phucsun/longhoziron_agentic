# 04 · Phân tích khoảng trống nghiên cứu

## Kết luận ngắn
| Giả thuyết | Hiện tượng có thật? | Còn mới? | Kết luận |
|---|---|---|---|
| RQ1: đánh giá trên lượt agent tự mở skill gây bias | Có, về nguyên lý | Không | REJECT |
| RQ2: chọn theo trung bình xung đột với Pass^5 | Có, về toán; độ lớn chưa thấy | Không đủ | REJECT |
| Gap khác: skill làm hỏng bao nhiêu task thật (D1) | Có câu hỏi thật | Đã bị làm phần chính | REJECT |
| Gap khác: δ tại task nguồn có dự báo transfer không (D2) | Chưa biết | Còn một khe hẹp | REVISE |

## RQ1 · Self-initiated activation và selection bias
SkillForge tính lợi ích của skill s chỉ trên task mà agent tự mở s. "Bias" ở đây gộp ba hiện tượng khác nhau:
1. **Chọn theo lượt chạy.** Agent mở skill trong những lượt vốn đang đi đúng (hoặc đang đi sai). Baseline là một lượt độc lập, nên không phải phản thực tế của chính lượt đó.
2. **Thiếu coverage.** Skill hiếm được mở bị loại vì u_s < 5, bất kể tốt hay không.
3. **Nhiễu mẫu nhỏ.** Năm lượt là quá ít, ngay cả khi không có bias nào.

**1. Hiện tượng có tồn tại không?** Có. Phản ví dụ: mỗi lượt có trạng thái ẩn H ~ Bernoulli(0,668), agent chỉ mở skill khi H=1, skill hoàn toàn vô dụng. Khi đó δ̄ kỳ vọng là +0,332 và skill được giữ với xác suất 1−0,668⁵ = 86,7%. Mô phỏng riêng với tương quan nhẹ hơn (r=0,3) cho δ̄ trung bình +0,082 và tỷ lệ giữ 51–91%.

**2. Bằng chứng trực tiếp?** Công thức Eq. 3–5 cho phép hiện tượng xảy ra. Độ lớn trong SkillForge thật **chưa đo được** vì không có log.

**3. Counterexample?** Nếu lượt mở là ngẫu nhiên trong mỗi task, bias loại 1 biến mất. Nếu skill không tác động khi chưa mở và baseline là phản thực tế của cùng lượt, dấu của lợi ích được giữ nguyên.

**4. Đã có bài giải quyết?** Có. 2609.33153 §3.5 (Eq. 2) đưa ra phản ví dụ gần như cùng dạng. Skill Following đo ghép cặp trên task được retrieve và tự nêu giới hạn này. PAWL dùng audit ngẫu nhiên và shadow probation cho phần exposure. COBRA-Skills phân ngân sách cho ứng viên ít được đánh giá.

**5. Fundamental hay artifact?** Loại 1 và 2 là vấn đề căn bản của dữ liệu tự chọn. Loại 3 chỉ là thiếu mẫu.

**6. Significance?** Có ích cho người dùng SkillForge, chưa đủ cho một đóng góp độc lập.

**7. Tổng quát?** Có, cho mọi hệ thống agent tự chọn công cụ. Chính vì tổng quát nên đã được viết ra.

**8. Thí nghiệm nhỏ nhất?** Thêm một skill rỗng (chỉ có tên và mô tả), chạy cổng Stage 3, đo tỷ lệ nó được giữ. Đây là một kiểm tra vệ sinh tốt, không phải paper.

**Bất đồng đã giải quyết.** Codex A và C cho rằng conditioning không đổi dấu nếu skill không tác động khi chưa mở. Codex B đưa phản ví dụ ở trên. Mô phỏng và 2609.33153 xác nhận B: lập luận của A và C cần baseline là phản thực tế cùng lượt, trong khi SkillForge dùng lượt độc lập.

## RQ2 · Average utility và Pass^5
**1. Hiện tượng có tồn tại không?** Về toán thì có. Cần có task được lợi và task bị hại cùng lúc. Pass^5 là p⁵, hàm lồi, nên thưởng cho phân cực: đẩy một task từ 0,8 lên 1 đáng giá hơn nhiều so với đẩy từ 0,1 lên 0,3.

**2. Bằng chứng trực tiếp?** Yếu. Table 3 của SkillForge: Full Prompt làm reward giảm nhưng Pass^5 tăng nhẹ 0,343→0,350. Ngược lại, Table 1 cho Pass@1 và RC cùng tăng 9/9, và Fig. 4 cho thấy cổng hiện tại đã giúp consistency.

**3. Counterexample?** Nếu skill tác động cùng chiều trên mọi task thì hai mục tiêu cho cùng dấu.

**4. Đã có bài giải quyết?** Phần toán gần như có sẵn: Pass^k = E[min của k lượt], đúng dạng Worst-of-N của InfAlign. 2609.25299 đã đưa consistency vào cổng duyệt.

**5. Fundamental hay artifact?** Khác biệt mục tiêu là căn bản. Nhưng ở ngân sách nhỏ, nhiễu của ước lượng Pass^5 lấn át lợi ích của việc nhắm đúng mục tiêu.

**6. Significance?** Mô phỏng bất lợi. Khi chọn 1 trong 10 ứng viên, chọn theo trung bình cho Pass^5 thật cao hơn chọn theo Pass^5 ước lượng ở **6/6** cấu hình (ví dụ 0,0550 so với 0,0473). Codex chạy thêm biến thể có ràng buộc Pass@1 và test tách riêng: vẫn thua 6/6, từ −0,0006 đến −0,0112.

**7. Tổng quát?** Về nguyên lý thì có. Mô phỏng dùng giả định Beta và hiệu ứng logit độc lập, thuận lợi cho phương án trung bình. Kết quả có thể khác trên dữ liệu thật.

**8. Thí nghiệm nhỏ nhất?** Lấy một ma trận task × skill × lượt, tính hai quy tắc offline trên một nửa số lượt, kiểm trên nửa còn lại.

**Con số đã rút lại.** Bản đầu dẫn "đúng dấu 0,65 so với 0,38" ủng hộ Pass^5. Codex chỉ ra quy tắc luôn giữ đạt 0,92 trong cùng thiết lập, nên con số đó gây hiểu nhầm.

## Tìm gap khác từ hạn chế thật của SkillForge
**Gap A · Regression thật hay nhiễu.** Dữ liệu SkillsBench công khai (`supporting/flips.py`, Codex tái lập khớp):

| | gemini-3.5-flash, 86 task | minimax-m3, 74 task |
|---|---:|---:|
| Regression một lượt | 0,093 | 0,059 |
| Mốc A/A (hai lượt không skill) | 0,085 | 0,099 |
| Hiệu, CI 95% | 0,008 [−0,025; 0,041] | −0,041 [−0,074; −0,005] |
| Regression lặp lại ở lượt giữ riêng | 16,7% [5,2; 26,8] | 15,4% [3,1; 26,7] |

Phần lớn "regression" quan sát được không lặp lại. Nhưng không vượt mốc A/A **không** chứng minh skill vô hại. Codex đưa phản ví dụ có 80% task bị hại mà hiệu vẫn âm, và `power.py` cho thấy kiểm định này hầu như không có power. Gap này thành D1.

**Gap B · Điểm phân kỳ có phải nguyên nhân không.** SkillForge giả định điểm khác nhau giữa lượt đúng và lượt sai mang thông tin nhân quả, và không kiểm. Gap này thành D2.

**Gap C · Tổn thất Pass^k do cổng duyệt.** Kết hợp RQ1 và RQ2 dưới ngân sách hữu hạn. Gap này thành D3.

## Điều chưa xác minh
- Độ lớn thật của bias trong SkillForge.
- Mức tương quan thật giữa việc mở skill và khả năng thành công của lượt chạy.
- Hành vi khi nhiều skill dùng chung.
