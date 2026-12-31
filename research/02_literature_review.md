# 02 · Tổng quan tài liệu 2024–2026

Bảng đầy đủ mọi trường cho từng bài: [03_related_work_matrix.csv](03_related_work_matrix.csv) (73 dòng). File này tổng hợp theo chủ đề và chỉ ra bài nào thực sự ràng buộc hướng nghiên cứu.

## Cách tìm và giới hạn
- Nguồn: ACL Anthology, arXiv, tìm web, và tìm kiếm độc lập của Codex. Snowball từ các bài gần nhất.
- Đây là tìm kiếm có hệ thống theo chủ đề, **không phải** systematic review theo chuẩn PRISMA. Không có số lượng bài sàng lọc và loại ở từng bước.
- Mức đọc của Claude: 1 bài toàn văn, 29 bài đọc phần phương pháp hoặc kết quả liên quan, 43 bài chỉ abstract và mở đầu. CSV ghi mức đọc riêng của Claude và Codex.
- Venue lấy từ ACL Anthology hoặc comment arXiv của tác giả. Loại thứ hai được ghi rõ là chưa đối chiếu proceedings.
- Trong CSV, hạn chế gắn `[SL]` là suy luận của chúng ta. "Trích abstract" là nguyên văn, chưa kiểm lại từ bảng số liệu.

## Theo 13 nhóm chủ đề
**1. Skill learning và induction.** Trace2Skill, SKILL-KD, SkillCAT, SkillGen (hai bài khác nhau: 2511.14670 và 2605.10999), TRACE, Trace2Tower. Học từ cặp đúng/sai đã là cách làm phổ biến. Tương phản thành công–thất bại tự nó không còn mới.

**2. Experience-based agents.** 2601.22436 (ICML 2026) can thiệp lên kinh nghiệm và thấy agent thường không dựa vào kinh nghiệm cô đọng. 2610.27714 thấy đối chứng filler cùng token đảo ngược kết luận về lợi ích của memory. Hệ quả: mọi pilot phải có filler cùng độ dài và phải kiểm xem hành vi có đổi không.

**3. Skill retrieval và activation.** Skill Following (Findings EMNLP 2026), SkillApt, Skill++, Skill-Use, SelSkill. Selection bias khi so nhóm có và không retrieval đã được nêu rõ, và đã có cách đo ghép cặp.

**4. Skill validation và selection.** PAWL, COBRA-Skills, PACE, 2611.40028, EvoSkillQA, ASSAY, SkillSandbox. Đã có kiểm định tuần tự, audit ngẫu nhiên, phân bổ ngân sách bằng bandit và kiểm soát FDR.

**5. Skill library evolution.** PAWL, Blind Curator, Beyond Gain, SkillForge của Ge et al., CoEvolve.

**6. Consistency và reliability.** τ-bench đặt ra Pass^k. 2603.29231, 2605.10516 (NeurIPS 2026) và 2602.07150 đo reliability. 2609.25299 đã đưa consistency vào cổng duyệt skill.

**7. Success–failure learning.** Demystifying Agent Skills §5.4 đã bỏ nhãn kết quả: Gemini trên TB2 giảm 74,62→40,00 ở cấu hình 3 đúng 2 sai, nhưng TB-Pro lại tăng 54,62→63,85. 2512.13598 làm việc tương tự với textual gradient.

**8. Procedural knowledge.** WebXSkill, SkillCenter, 2610.08875.

**9. Failure attribution và recovery.** REFLECT, CausalFlow, Causal Agent Replay, Forth-and-Back, 2608.19760, CreditBench. Attribution bằng can thiệp và replay đã là một dòng nghiên cứu đông.

**10. Counterfactual evaluation.** Regression Tax, CTA, Which Failure, 2611.33943, 2609.33153.

**11. Selection bias và causal inference.** Kallus 2022, Kline & Walters 2021 cung cấp sẵn phần toán để chặn tỷ lệ đơn vị bị hại.

**12. Risk-sensitive decision-making.** InfAlign có mục tiêu Worst-of-N, về toán rất gần Pass^k. Codex còn dẫn Pass@K Policy Optimization (2505.15201), Tamar et al. 2015. Claude chưa đọc hai bài này.

**13. Continual learning và memory.** VERGE-Mem, ProactAgent, DCB.

## Mười bài quyết định kết luận
| Bài | Vì sao quyết định |
|---|---|
| [2609.33153](https://arxiv.org/abs/2609.33153) §3.5, §3.7 | Đã công bố phản ví dụ của RQ1 và định nghĩa đại lượng của D1 |
| Skill Following, Findings EMNLP 2026 | Đã nêu selection bias của retrieval và đo ghép cặp |
| [PAWL 2612.38463](https://arxiv.org/abs/2612.38463) | Đã xử lý thiếu exposure và việc duyệt/gỡ skill |
| [2611.33943](https://arxiv.org/abs/2611.33943) | Đã phân tích lại SkillsBench có tính nhiễu, lấy mất phần thực nghiệm của D1 |
| Kline & Walters, Econometrica 2021 | Đã có công cụ toán của D1 |
| [InfAlign 2412.19792](https://arxiv.org/abs/2412.19792) | Tối ưu cho Worst-of-N, làm yếu phần toán của RQ2 |
| [Demystifying 2608.14036](https://arxiv.org/abs/2608.14036) | Đã làm ablation nhãn của D2 bản đầu |
| [CoEvolve 2610.33539](https://arxiv.org/abs/2610.33539) | Đã dùng counterfactual rẽ nhánh để tìm pivot rồi cập nhật skill, trên ALFWorld |
| [DCB 2612.36782](https://arxiv.org/abs/2612.36782) | Đã dùng replay định vị quyết định, sinh lesson, so với bản không lesson |
| [SkillSandbox 2610.10088](https://arxiv.org/abs/2610.10088) §5.1 | Phản chứng: bằng chứng từ task nguồn gần như không dự báo lợi ích trên task mới |

## Điều chưa phủ hết
Bài mới xuất hiện hằng tuần: ba bài ảnh hưởng trực tiếp tới D2 đều đăng trong tháng 12/2026. Tìm không thấy không có nghĩa là chưa ai làm.
