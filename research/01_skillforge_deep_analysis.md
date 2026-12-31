# 01 · Phân tích sâu SkillForge

Nguồn chính: Wan et al., *SkillForge: Learning from Success–Failure Boundaries for Consistent Long-Horizon Agents*, EMNLP 2026 main ([PDF](https://aclanthology.org/2026.emnlp-main.1954.pdf)). Đã đọc toàn văn, gồm phụ lục.

Có một bài khác trùng tên: Ge et al., *SkillForge: Co-Evolving Skills and Agents via Dynamic Skill Lifecycles* ([2610.09832](https://arxiv.org/abs/2610.09832), NeurIPS 2026). Bài đó dùng agentic RL và không phải bài gốc của dự án.

**Nhãn bằng chứng**
- **[CM]** đã chứng minh hoặc có số liệu trong bài
- **[TG]** tác giả nhận định
- **[SL]** suy luận của chúng ta từ số liệu trong bài
- **[TN]** cần thực nghiệm mới biết

## 1. Research problem
Agent có thể giải được một task ở một lượt chạy nhưng thất bại ở lượt khác. Bài đo khoảng cách này bằng Pass@1 và Pass^5, rồi tìm cách học skill để thu hẹp nó. **[TG]**

## 2. Motivation
Với các task có cả lượt đúng lẫn lượt sai, model đã có năng lực giải. Thứ còn thiếu là làm đúng đều đặn. So sánh hai loại lượt trên cùng task được kỳ vọng sẽ lộ ra quyết định phân biệt chúng. **[TG]**

## 3. Core insight
"Ranh giới thành công–thất bại" trong cùng task là nguồn học skill tốt hơn việc tóm tắt riêng lượt đúng hoặc riêng lượt sai. Ablation ủng hộ việc có tương phản giúp ích **[CM]**. Bài không can thiệp vào điểm phân kỳ, nên chưa chứng minh điểm đó là *nguyên nhân* của kết quả **[SL]**.

## 4. Mathematical formulation
| Eq. | Nội dung | Ghi chú |
|---|---|---|
| 1 | Giữ task có kết quả lẫn lộn (có cả lượt đúng và lượt sai) | Chọn mẫu theo độ khó của chính model |
| 2 | Generator sinh skill từ nhóm trajectory tương phản | Tối đa 6 trajectory mỗi nhóm |
| 3 | δ_t = r_t^s − r_t^∅, thuộc {−1, 0, +1} | Hiệu theo task. Miền giá trị này ứng với một lượt mỗi nhánh |
| 4 | δ̄ = trung bình δ_t trên T_val^[s] | Mẫu số là số task |
| 5 | Giữ s khi u_s ≥ 5 và δ̄ > 0 | u_s đếm episode, không đếm task |

Pass^k của một task có c lượt đúng trong n lượt: C(c,k)/C(n,k). RC = Pass^5 / Pass@1.

Điểm chưa rõ trong đặc tả **[SL]**: Eq. 4 trung bình theo task nhưng Eq. 5 đếm episode. Log ở D.2 có 21 lượt mở, nhiều hơn khoảng 15 task validation, nên không khớp với cách hiểu một lượt mỗi task. Bài không nói một task mở nhiều lượt được gộp thế nào, baseline có dùng chung không, và có ghép seed không.

## 5. Architecture và data flow
```
chạy nhiều lượt/task ─► lọc task kết quả lẫn lộn (Eq.1)
   ─► sinh skill tương phản (Eq.2)
   ─► Stage 1: LLM tinh chỉnh theo 4 tiêu chí
   ─► Stage 2: hợp nhất skill trùng
   ─► Stage 3: agent tự mở skill trên validation, lọc theo Eq.3–5
   ─► thư viện cuối; lúc chạy agent thấy tên + mô tả, gọi load_skill để đọc nội dung
```
§2.3 mô tả `load_skill` nạp theo từng lớp. Phụ lục B.7 lại dùng `load_skill_report(path)` nạp toàn bộ. Hai mô tả không khớp nhau. **[CM: đọc trực tiếp]**

## 6. Training và inference pipeline
- Không cập nhật trọng số. "Học" ở đây là viết và lọc văn bản skill.
- Khi thu trajectory, bài thay đổi temperature (0,5–1,0) và reasoning budget. Vì vậy khác biệt giữa lượt đúng và lượt sai có thể đến từ cấu hình decoding, không chỉ từ quyết định của agent. **[SL]**
- Khi đánh giá: temperature 1,0, 5 lượt mỗi task.

## 7. Experimental settings
- Benchmark: τ²-bench Airline, τ²-bench Retail, Terminal-Bench.
- Thư viện cuối: Airline 7 skill, Terminal-Bench 5, Retail 25.
- Pool ứng viên tối đa 50. Generator chạy ở temperature 0,25/0,15.
- τ²-bench chính thức tách train/test là 30/20 (airline) và 74/40 (retail), kiểm từ repo τ²-bench.
- Từ tỷ lệ chia, validation chỉ khoảng 15 task (airline) và 37 task (retail) **[SL]**.

## 8. Kết quả chính đã kiểm lại
| Tuyên bố | Kiểm lại | Kết luận |
|---|---|---|
| Tăng cả năng lực lẫn nhất quán | Suy Pass^5 = Pass@1 × RC từ Table 1: cả hai tăng ở 9/9 cấu hình | Đúng về mô tả |
| Thu hẹp khoảng cách tới 37% | Gemini 3 Flash trên Terminal-Bench giảm 36,7%; trên Airline giảm 29,2% (Pass^5 0,369→0,479) | Đúng cho ô tốt nhất |
| Tiết kiệm 23,6% token | Là so với ablation Full Prompt, không phải với baseline dựng quy trình | Phải nêu rõ đối tượng so sánh |
| Judge thay nhãn thật vẫn dùng được | Fig. 6: judge đồng thuận 77% vẫn giữ phần lớn mức tăng | Đúng; gợi ý nhãn chính xác không phải điều kiện bắt buộc |

## 9. Assumptions
1. Điểm khác nhau giữa lượt đúng và lượt sai mang thông tin nhân quả. **[TN]**
2. Baseline độc lập trên cùng task là phản thực tế tốt cho lượt agent tự mở skill. Nói chung không đúng, xem 04. **[SL, có phản ví dụ]**
3. Router lúc validation giống lúc triển khai với toàn bộ thư viện. **[TN]**
4. Skill được đánh giá riêng lẻ thì vẫn tốt khi dùng chung. **[TN]**
5. Năm lượt mở là đủ để quyết định. Mô phỏng và phép tính chính xác cho thấy quá ít. **[SL]**

## 10. Limitations tác giả nêu
Phạm vi benchmark, lỗi do thực thi quy trình, và việc truy xuất skill phụ thuộc vào model.

## 11. Hidden limitations
**Cổng Stage 3 rất nhiễu [SL].** Codex tính chính xác: với 5 lượt mỗi nhánh và xác suất đúng 0,668, một skill vô dụng vẫn qua cổng 36,8% số lần. Mô phỏng của Claude cho 36% (15 task × 1 lượt) và 44–46% (× 5 lượt). Đây là xác suất dưới mô hình giả định, không phải tỷ lệ sai đo được của SkillForge.

**Ví dụ loại skill trong phụ lục không có ý nghĩa thống kê [CM + SL].** `escalate-emergency-flight-requests`: 0,714 so với 0,810 trên 21 lượt (khớp 15/21 và 17/21). Hiệu −0,095, SE khoảng 0,131. Kiểm định McNemar cho p ≥ 0,5 trong cả trường hợp thuận lợi nhất.

**Số liệu báo cáo có chỗ không khớp [SL].**
- B.5 gọi 55,2% là tỷ lệ thành công khi không có skill. Con số đó trùng với RC; Pass@1 trong Table 1 là 66,8%.
- 286/431 bằng 66,4%, bài ghi 66,6%.
- Có 4 skill dưới 30 lượt gọi, bài nói 3.
- Một skill có 163 lượt mở, vượt 100 episode của airline test (20 task × 5 lượt), nên chưa rõ Table 2 lấy từ tập nào.
- Pass@1 báo cáo của cả 3 model không thể ra từ đúng 5 lượt trên test chính thức (100 episode airline, 200 episode retail). Có thể tác giả chạy nhiều đợt hoặc loại episode. Chưa biết, và chưa phải bằng chứng sai sót.
- CI ở Table 4 có nửa độ rộng khoảng 0,0445. Để đạt mức đó khi bootstrap theo task cần khoảng 270–390 task, trong khi test chính thức có 60.

**Vai trò của cổng Stage 3 [CM].** Fig. 4 cho thấy bỏ validation thì kết quả gần ngang ở k=1 nhưng tụt nhanh khi k tăng. Cổng hiện tại, dù nhiễu, đã đóng góp vào consistency. Đây là bằng chứng *bất lợi* cho giả thuyết rằng cổng dựa trên trung bình làm hại Pass^5.

**Hai kết quả token không cùng chiều [CM].** Fig. 4 ghi No Skill dùng ít token hơn mọi biến thể có skill. Table 3 (Terminal-Bench) ghi on-demand giảm 16,7% token so với No Skill. Hai số có thể đến từ benchmark khác nhau, nên không nên nói chung là "skill tiết kiệm token".

## 12. Failure modes
- Skill đúng nhưng không được mở (router).
- Skill được mở khi lượt chạy vốn đang đi đúng, làm cổng thấy lợi ích ảo.
- Skill tốt nhưng hiếm dùng, bị loại vì u_s < 5.
- Skill riêng lẻ tốt, dùng chung thì che nhau.
- Bài học chỉ đúng với task nguồn. Dữ liệu ngoài cho thấy nguy cơ này có thật ([2610.22984](https://arxiv.org/abs/2610.22984), [2610.10088](https://arxiv.org/abs/2610.10088)).

## 13. Reproducibility
- Bài nói code nằm trong supplemental. Chúng ta **không tìm thấy repo công khai chính thức**, và trang ACL không cho thấy liên kết đính kèm nào tại thời điểm kiểm.
- Repo [YuyaoGe/SkillForge](https://github.com/YuyaoGe/SkillForge) thuộc bài trùng tên, không dùng để tái lập bài này.
- Chưa có raw log theo từng task, nên không thể đo độ lớn thật của các vấn đề ở mục 11.

## 14. Kiểm lại research note 25/12/2026
Note gốc giữ nguyên, không sửa. Kết quả đối chiếu:

| Nhận định trong note | Kết quả |
|---|---|
| Các công thức Eq. 1–5, định nghĩa Pass^k | Khớp bài gốc |
| Số liệu Table 3, 73%, 77% | Khớp bài gốc |
| Thiếu bằng chứng công bố về skill bị loại | Cần sửa: D.2 có công bố một skill bị loại kèm số liệu |
| Conditioning theo lượt mở gây bias | Đúng về nguyên lý, cần tách ba cơ chế (xem 04) và đã có tiền lệ công bố |
| Trung bình có thể xung đột với Pass^5 | Đúng về toán, chưa có bằng chứng là vấn đề lớn trong thực tế |
