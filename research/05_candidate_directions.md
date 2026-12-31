# 05 · Các hướng ứng viên

Ba hướng đã được viết ra và gửi Codex. Hai hướng bị loại, một hướng bị thu hẹp. Bản gửi nguyên văn nằm ở `supporting/directions_draft_sent_to_codex.md` và `supporting/D2_revised_sent_to_codex.md`.

| Hướng | Kết quả |
|---|---|
| D1 · Skill thật sự làm hỏng bao nhiêu task | REJECT |
| D2 · Quyết định có tác động nhân quả ở task nguồn có cho bài học dùng được ở task mới không | REVISE, chỉ được chạy phép thử loại sớm |
| D3 · Tổn thất Pass^k do cổng duyệt skill | REJECT |

---

## D2 · Tác động nhân quả tại task nguồn có dự báo lợi ích trên task mới không?

**1. Problem.** Các phương pháp như SkillForge rút bài học từ điểm phân kỳ giữa lượt đúng và lượt sai. Chưa rõ điểm đó có gây ra kết quả không, và nếu có thì bài học rút từ đó có giúp task khác không.

**2. Motivation có bằng chứng.**
- Judge chỉ đồng thuận 77% vẫn giữ phần lớn lợi ích của SkillForge (Fig. 6), nên chưa rõ cơ chế nằm ở đâu.
- Kinh nghiệm được người kiểm là đúng giúp sửa task nguồn, nhưng held-out không vượt no-experience ở 4/5 cấu hình (2610.22984).
- LLM judge tốt nhất, khi đã biết kết quả, định vị đúng bước quyết định ở 39% số trajectory và không đo được độ lớn của tác động (CreditBench).

**3. Closest prior work.**

| Bài | Đã làm | Chưa thấy làm |
|---|---|---|
| CoEvolve 2610.33539 | Rẽ nhánh từ cùng prefix, tìm pivot, cập nhật skill và memory; ALFWorld 0,7985 so với 0,6791 khi bỏ counterfactual | So pivot với điểm phân kỳ ngẫu nhiên ghép cặp. Ablation bỏ hẳn nguồn dữ liệu counterfactual |
| DCB 2612.36782 | Replay định vị quyết định, sinh lesson, so với bản viết lại không có lesson | Tách riêng việc chọn điểm có δ cao; môi trường ngoài trò chơi |
| 2612.10564 | Chặn một hành động rồi học skill; không hơn lượt chạy thường (đều 23/36) | Agent ngẫu nhiên, δ có bất định, môi trường thật |
| SkillSandbox 2610.10088 §5.1 | So hiệu ứng của **skill** ở task nguồn với lợi ích held-out: gần như không phân biệt được trên ALFWorld | Hiệu ứng của **quyết định** ở task nguồn |

**4. Unresolved gap.** Chưa tìm thấy bài đo trực tiếp quan hệ giữa độ lớn δ của một quyết định và lợi ích held-out của bài học rút từ đúng quyết định đó, có đối chứng ghép cặp và ước lượng δ trên bank replay độc lập. Đây là khe hẹp.

**5. Research question.** Với cùng generator, cùng độ dài và cùng ngân sách, bài học từ quyết định có δ cao có giúp task chưa gặp nhiều hơn bài học từ điểm phân kỳ ngẫu nhiên ghép cặp không?

**6. Testable hypothesis.** H1: G(H) − G(R) > 0. Ngưỡng có ý nghĩa thực dụng: +5 điểm phần trăm.

**7. Expected contribution.** Một kết quả đo, theo cả hai chiều. Nếu H1 đúng: có căn cứ để chi ngân sách replay khi học skill. Nếu hiệu ứng được chứng minh nhỏ hơn 5 điểm: định vị lỗi chính xác hơn không phải đòn bẩy đáng kể *trong thiết lập này*. Không phải phương pháp mới.

**8. Mathematical formulation.**
- δ(s,a,b) = P(Y=1 | do(a), s, π) − P(Y=1 | do(b), s, π)
- G(k) = E_{x~test}[P(Y=1 | x, k) − P(Y=1 | x, ∅)]
- Chọn H = argmax δ̂_A trên bank A. Xác nhận bằng δ̂_B(H) − δ̂_B(R) trên bank B độc lập, để tránh winner's curse.

**9. Mechanism.** Quyết định có δ cao chứa thông tin về cấu trúc môi trường. Nếu cấu trúc đó lặp lại ở task khác, bài học chuyển được. Nếu δ cao chỉ do chi tiết riêng của task nguồn (vị trí đồ vật chẳng hạn), bài học không chuyển được.

**10. Difference from prior work.** Khác CoEvolve ở đối chứng ghép cặp và bất định của δ. Khác SkillSandbox ở đại lượng: tác động của quyết định, không phải của skill. Khác biệt này là về phép đo, không phải về hệ thống.

**11. Baselines.** R: điểm phân kỳ ngẫu nhiên ghép theo vị trí, loại task, độ dài, số token. L: điểm do LLM quy trách nhiệm. Filler cùng độ dài. Không có bài học. Ở quy mô đầy đủ: thêm SkillSandbox và CoEvolve.

**12. Benchmarks và metrics.** ALFWorld cho pilot (khôi phục được trạng thái bằng cách chạy lại chuỗi hành động). Quy mô đầy đủ thêm một môi trường khác. Metric chính là success rate; phụ là Pass^k, số bước, tỷ lệ hành vi thay đổi tại tình huống liên quan.

**13. Compute.** Xem [09](09_pilot_experiment_plan.md). Phép thử loại sớm 576 episode; toàn pilot khoảng 6.100 lượt chạy.

**14. Failure cases.** δ cao nhưng tình huống không lặp lại. Agent bỏ qua bài học. Quá ít task có đủ nhiều điểm phân kỳ để ghép cặp. δ quá nhiễu để chọn.

**15. Reviewer objections.** "CoEvolve cộng một đối chứng." "Chỉ ALFWorld và model nhỏ." "Kết quả âm đã có ở 2610.22984 và 2610.10088." Phản biện thứ ba là mạnh nhất.

**16. Falsification criteria.** Cận trên CI 90% của G(H) − G(R) dưới +5 điểm, *trong điều kiện* bank B xác nhận H có δ cao hơn R và kiểm tra hành vi cho thấy agent dùng bài học. Thiếu một trong hai điều kiện thì kết quả không có giá trị bác bỏ.

**17. Minimum viable experiment.** Bỏ qua replay. Chọn tay 12 quyết định có nguyên nhân rõ và dễ lặp lại, viết bài học, so với bài học từ điểm ngẫu nhiên. Nếu cả lựa chọn thuận lợi nhất này cũng không tạo khác biệt thì dừng.

---

## D1 · Skill thật sự làm hỏng bao nhiêu task? — REJECT

1. **Problem.** Task đúng khi không có skill và sai khi có skill thường được đếm là "regression", dù có thể chỉ là nhiễu.
2. **Motivation.** Trên SkillsBench, tỷ lệ regression gần bằng mốc A/A (0,093 so với 0,085).
3. **Closest prior.** Kline & Walters 2021; 2609.33153 §3.7; Kallus 2022; 2611.33943.
4. **Gap còn lại.** Chỉ còn áp dụng cho benchmark khác.
5. **RQ.** Tỷ lệ task có p₁ < p₀ − ε là bao nhiêu?
6. **Hypothesis.** Phần lớn regression một lượt không tái lập.
7. **Contribution dự kiến.** Chặn sắc cho tỷ lệ này theo số lượt; kiểm toán dữ liệu công khai.
8. **Math.** δ_ε = P(p₁ − p₀ < −ε); chặn bằng LP từ các moment E[p₀ᵃp₁ᵇ], a,b ≤ n.
9. **Mechanism.** Nhiễu lượt chạy sinh E[p₀(1−p₁)] > 0 ngay cả khi p₁ = p₀.
10. **Difference.** Chỉ còn khác miền ứng dụng.
11. **Baselines.** Đếm flip, reliable change, mô hình phân cấp.
12. **Benchmarks.** SkillsBench.
13. **Compute.** Rất thấp với dữ liệu có sẵn; cao nếu phải chạy thêm lượt.
14. **Failure cases.** Chặn quá rộng khi chỉ có 3 lượt.
15. **Objections.** Toán đã có từ 2021, phân tích lại đã có từ 11/2026.
16. **Falsification.** Regression lặp lại trên phần lớn lượt giữ riêng.
17. **MVE.** Đã chạy (`flips.py`, `replicate.py`).

**Vì sao loại.** Hai phần đóng góp chính đều đã có người làm. 2611.33943 phân tích 8.769 trial của cùng benchmark, gồm lượt giữ riêng và hoán vị nhãn.

---

## D3 · Tổn thất Pass^k do cổng duyệt skill — REJECT

1. **Problem.** Cổng duyệt dùng trung bình có điều kiện, còn mục tiêu báo cáo là Pass^5.
2. **Motivation.** Hai mục tiêu có thể trái dấu.
3. **Closest prior.** PAWL, PACE, COBRA-Skills, 2611.40028, InfAlign.
4. **Gap còn lại.** Admission theo Pass^k dưới ngân sách hữu hạn.
5. **RQ.** Nhắm thẳng Pass^k có cho thư viện tốt hơn không?
6. **Hypothesis.** Chọn theo Pass^k có ràng buộc Pass@1 tốt hơn chọn theo trung bình.
7. **Contribution dự kiến.** Tách tổn thất thành thiếu lượt mở, sai mục tiêu và nhiễu.
8. **Math.** G_k = E_t[p₁ᵏ − p₀ᵏ]; tối đa hoá G_k với ràng buộc G_1 ≥ −ε.
9. **Mechanism.** Pass^k thưởng việc đưa task về gần 1.
10. **Difference.** Thay metric trong các cổng có sẵn.
11. **Baselines.** Eq. 5, luôn giữ, PACE, PAWL, constrained best-arm identification.
12. **Benchmarks.** τ²-bench, SkillsBench.
13. **Compute.** Một vòng 10 ứng viên × 37 task × 5 lượt cần 2.035 episode.
14. **Failure cases.** Ước lượng Pass^5 quá nhiễu khi ít lượt.
15. **Objections.** "Thay một thống kê trong cổng có sẵn."
16. **Falsification.** Không hơn chọn theo trung bình ngoài mẫu.
17. **MVE.** Đã chạy mô phỏng (`sim.py`), kết quả bất lợi 6/6.

**Vì sao loại.** Mô phỏng của chính chúng ta ngược với giả thuyết, và đóng góp kỹ thuật thấp.
