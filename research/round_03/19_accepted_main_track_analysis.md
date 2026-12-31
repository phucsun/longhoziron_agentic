# 19 · Phân tích 27 paper đã được nhận ở main track (2025–2026)

**Phạm vi và độ tin cậy**
- Venue lấy từ file danh sách chính thức của từng hội nghị (`<site>/static/virtual/data/<conf>-orals-posters.json`), trường `sourceurl` phân biệt main track với Datasets/Position/Workshop. Đối chiếu ngày 2026-12-25.
- 26 bài do ba Claude subagent đọc phần method, thí nghiệm chính, ablation, limitations trên bản arXiv; Skill-Pro do Claude chính đọc §4. Subagent không phải external review. Bản arXiv có thể khác camera-ready.
- **Không có phân tích reviewer comments**: OpenReview trả 403 kèm bước xác minh chống bot, tôi không vượt qua. Vì vậy tài liệu này **không** nói vì sao bài được nhận, chỉ nói bài đóng góp gì.
- Ghi chú đủ 11 mục mỗi bài, kèm vị trí bảng/phương trình: [notes_A](supporting/notes_A.md), [notes_B](supporting/notes_B.md), [notes_C](supporting/notes_C.md). Chỗ nào ghi "suy luận" là nhận định của người đọc, không phải của tác giả.

Nhãn: **M** methodological · **P** problem · **S** scientific insight · **T** theoretical · **E** empirical.

## A. Skill, prompt và memory viết bằng văn bản

| Paper (venue) | Bài toán mới? | Insight | Phần kỹ thuật mới | Bằng chứng tách riêng phần lõi | Loại |
|---|---|---|---|---|---|
| SkillOpt 2605.23904 (NeurIPS 2026, spotlight) | Không | Skill là external state, áp kỷ luật của optimizer | Edit budget, rejected-edit buffer, slow/meta update | Table 3 có, nhưng **không bỏ gate** dù kết luận gain nhạy với gate | M, E |
| SkillOS 2605.06614 (NeurIPS 2026) | Không | Chất lượng curation chỉ lộ ở task liên quan về sau | Train curator trên nhóm task phụ thuộc nhau | Bỏ grouping 61,2 → 57,3; std bản đủ là 4,6 | M |
| SkillRL 2602.08234 (NeurIPS 2026) | Không | Skill library và policy cùng tiến hoá | SkillBank hai tầng + evolution theo ngưỡng | Bỏ SFT còn 65,2, thấp hơn GRPO 77,6 | M |
| SkillGen 2605.10999 (NeurIPS 2026) | Khung mới | Skill là can thiệp: đo cả repair lẫn regression | Contrastive induction + paired verification | Bản đủ thắng A1–A5 (Fig. 3); không tách contrastive pairs | M, E |
| FGSE 2611.14326 (NeurIPS 2026) | Một phần | Update là giả thuyết có thể bác bỏ | Ba bộ probe T/F/R + thu hẹp precondition | Bỏ probe bác bỏ: harmful update 3,6% → 10,6% | M, T |
| GEPA 2507.19457 (ICLR 2026, oral) | Không | Trace ngôn ngữ giàu thông tin hơn scalar reward | Reflective mutation + Pareto theo từng instance | Pareto +12,44 so với SelectBest +6,05 | M, E |
| ACE 2510.04618 (ICLR 2026) | Chẩn đoán "context collapse" | Context là playbook sửa theo từng mục | Delta update, merge không cần LLM | Bỏ incremental: 70,3 → 56,9 | M, S |
| ReasoningBank 2509.25140 (ICLR 2026) | Không | Lưu chiến lược từ cả thành công lẫn thất bại | Schema memory + MaTTS | Thêm failure 46,5 → 49,7; nhãn ngẫu nhiên vẫn 47,6 | M, E |
| AWM 2409.07429 (ICML 2025) | Không | Sub-routine trừu tượng tái dùng tốt hơn trajectory | Vòng induce–integrate–utilize | Rule 35,6 ngang LM 35,5 | M |
| Skill-Pro/ProcMEM 2602.01869 (ICML 2026, spotlight) | Không | Chấm thay đổi skill bằng log cũ như PPO | PPO Gate: importance ratio trên trajectory đã có | Chưa trích số ablation (chỉ đọc §4) | M |
| Unfaithful self-evolvers 2601.22436 (ICML 2026) | Câu hỏi tương đối mới | Agent dùng raw trajectory, gần như bỏ qua insight đã cô đọng | Bộ can thiệp Empty/Shuffle/Filler | Bản thân can thiệp là phép cô lập | S, E, P |

## B. Credit assignment và RL cho agent

| Paper (venue) | Bài toán mới? | Insight | Phần kỹ thuật mới | Bằng chứng tách riêng phần lõi | Loại |
|---|---|---|---|---|---|
| GiGPO 2505.10978 (NeurIPS 2025) | Không | Rollout cùng task đi qua lại cùng state, tạo sẵn nhóm so sánh | Anchor-state grouping + step advantage | Bỏ A^S hoặc A^E đều giảm (chỉ có hình) | M |
| HiPER 2602.16165 (ICML 2026) | Không | Làm phân cấp ngầm thành tường minh | Hierarchical advantage estimation | HAE +4,2 so với GiGPO cùng prompt; riêng prompt cho PPO +13,1 | M, T |
| PiCA 2605.09287 (NeurIPS 2026) | Không | P(thành công) tăng theo pivot step | Reward = log f(t) − log f(t−1) | Không tách L_gold và L_final | M |
| TACA 2611.11330 (NeurIPS 2026) | Cơ chế giải thích mới | Dấu credit của tool phụ thuộc lệch độ dài | Prop. 3.1 + advantage projection | Projection −2,97, Contrast −2,66, Replay −3,03; một seed | S, T, M |
| HPO 2607.16257 (ICML 2026) | Không | So occupancy của policy với hindsight | Kantorovich potential của W1 làm step advantage | Không so với k-NN đơn giản | M, T |
| HSL 2607.04235 (ICLR 2026) | Không | Nhận ra goal đã đạt dễ hơn đạt goal | Relabel mọi goal + masking + reweighting | Fig. 4: bỏ phần nào cũng kém | M |
| RLVMR 2507.22844 (ICLR 2026) | Một phần | Hành vi siêu nhận thức gắn tag thì kiểm được bằng luật | Reward theo tag, chuẩn hoá trong nhóm tag | Bỏ A^MR 56,3 → 45,3; bỏ cold-start → 40,6 | M |
| CITA 2610.02330 (NeurIPS 2026) | Không | Giá trị chỉ có nghĩa khi so tại cùng context | Học hiệu giá trị từ ba nguồn cặp | Bỏ L_gap 49,70 → 41,92 TSR | M |
| JitRL 2601.18510 (ICML 2026, spotlight) | Không | Memory là critic phi tham số, cộng advantage vào logit | Nghiệm đóng của bài toán phạt KL | Cùng memory: sửa logit hơn sửa prompt (48,35 → 52,31) | M, T |
| Counterfactual Distillation 2603.16843 (NeurIPS 2026) | Không | Experience là can thiệp làm lệch policy | Tái tạo hành động đã đổi khi bỏ experience | Bỏ e so với giữ e: 72,0 → 78,4 | M, S |

## C. Memory và nén context

| Paper (venue) | Bài toán mới? | Insight | Phần kỹ thuật mới | Bằng chứng tách riêng phần lõi | Loại |
|---|---|---|---|---|---|
| MEM1 2506.15841 (ICLR 2026) | Không | Token reasoning kiêm working memory | Rollout tỉa context + 2D attention mask | Không có bản "cùng task, giữ full context" | M, P |
| MMPO 2605.30159 (NeurIPS 2026) | Không | Memory tốt thì belief rõ | Reward theo entropy của câu trả lời "tiến độ + còn thiếu" | Outcome 80,47 → 82,98 | M |
| Memory-R2 2605.21768 (NeurIPS 2026) | Tương đối | Rollout có memory khác nhau thì so sánh nhóm không công bằng | Reroll cục bộ từ cùng memory state | LoGo −3,05; curriculum −25,55 | M, P |
| MemRL 2601.03192 (NeurIPS 2026) | Không | "Giống" không đồng nghĩa "có ích" | Q cho từng memory, cập nhật EMA | Chủ yếu bằng đồ thị | M |
| ACON 2510.00615 (ICML 2026) | Không | So cặp nén/không nén cho tín hiệu giàu hơn reward | Sửa guideline bằng feedback tương phản | Bỏ phần tương phản chỉ 51,2 → 50,6 | M |
| From History to State 2605.05413 (NeurIPS 2026) | Đóng khung một phần | Tách quy trình (vào weight) khỏi trạng thái (state block) | Tracker sinh cả state lẫn reward | Bỏ state block 76,8 → 61,2 | M |

Đọc thêm ở mức method, ngoài 27 bài: **MemAgent** 2507.02259 (ICLR 2026, oral), base paper ở file 21; **MaxIM** 2611.12825 (NeurIPS 2026); **Mem-T** 2601.23014 (ICML 2026, chỉ lướt).

## Điều đếm được
- 21/27 bài làm trên bài toán không mới theo ghi chú đọc. 6 bài có phần đóng khung hoặc câu hỏi mới: SkillGen, FGSE, TACA, RLVMR, Memory-R2, unfaithful self-evolvers (ACE và From History to State ở ranh giới).
- Nhiều ablation không cô lập được phần được gọi là lõi (SkillOpt, PiCA, MEM1, ACON) hoặc phần phụ đóng góp nhiều hơn phần lõi (HiPER, Memory-R2, RLVMR).
- Hai điều này mô tả các bài **đã được nhận**. Tôi không có mẫu bài bị từ chối, nên không suy ra được yếu tố quyết định.
