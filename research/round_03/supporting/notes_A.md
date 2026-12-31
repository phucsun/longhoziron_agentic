# Notes A: 9 paper (skill / memory / prompt evolution)

Quy ước. "Suy luận" = tôi rút ra từ phương pháp hoặc bảng số, tác giả không nói. Số không gắn nhãn lấy trực tiếp từ paper. "pp" = điểm phần trăm. Venue do caller xác minh, tôi không kiểm lại. Bản text của SkillOpt và SkillGen là bản arXiv/preprint, có thể khác camera-ready.

---

## 1. SkillOpt
1. **Bài toán mới?** Không. Tối ưu skill/prompt từ trajectory đã có; họ định khung lại thành "train" một skill document (§1, §2).
2. **Trước đó:** human skill, one-shot LLM skill, Trace2Skill, TextGrad, GEPA, EvoSkill (§4 Baselines).
3. **Hạn chế nêu ra:** sửa không có "step size", rewrite tự do xóa rule tốt; một số method không có held-out gate (§3.4, §4.1).
4. **Core insight:** xem skill là external state của frozen agent, áp kỷ luật optimizer: edit budget, gate, momentum (§1, Fig. 1).
5. **Phần mới:** tổ hợp edit budget L_t (§3.4), rejected-edit buffer theo epoch (§3.5), slow/meta update so hai epoch liền kề trên cùng task (§3.6; Alg. 1 dòng 29-35).
6. **Kế thừa:** reflection từ trajectory (GEPA/Reflexion), validation selection, add/delete/replace edit.
7. **Vì sao chạy:** edit nhỏ giữ các version gần nhau nên lịch sử accept/reject còn có nghĩa; gate chặn chẩn đoán nghe hợp lý nhưng gây hại.
8. **Lợi ích:** tốt nhất hoặc hòa 52/52 cell (Table 1). GPT-5.5 direct chat trung bình 58.8 → 82.3 (+23.5), hơn oracle best-baseline (76.9) +5.4. Codex +24.8, Claude Code +19.1.
9. **Ablation (Table 3; SearchQA/Spreadsheet/LiveMath, default 87.1/77.5/61.3):** bỏ edit budget 84.6/75.7/57.3; bỏ rejected buffer 85.5/72.9/58.9; bỏ meta+slow 86.3/55.0/59.7. **Không có ablation bỏ validation gate**, dù §4.2 kết luận gain nhạy với gate.
10. **Tổng quát/chi phí:** 7 target model, 6 benchmark, 3 harness. Train 20.8M-213.8M token/skill, 0.6M-46.4M token mỗi điểm (Table 6). Chỉ 1-4 edit được nhận.
11. **Hạn chế.** Tác giả (App. B): cần verifier, tốn rollout, một skill duy nhất, có thể mang heuristic của train distribution. **Suy luận:**
    - Ô GPT-5.5 ở Table 1 (87.3 / 80.7 / 66.9) không khớp cấu hình default ở Table 3 (87.1 / 77.5 / 61.3). Chúng trùng với các ô tốt nhất của sweep: constant schedule 87.3 và 80.7 (Table 2e), lr=8 66.9 (Table 2d). Có vẻ hyperparameter được chọn theo từng benchmark trên số test; paper không giải thích.
    - Hai mục "lr=4" lệch nhau: Table 2d cho 56.5 trên LiveMath, Table 3 cho 61.3. Không có std hay số seed, nên chênh 2-5 pp ở ablation khó phân biệt với nhiễu.
    - Split mâu thuẫn: Table 2 ghi train-size ablation dùng 4:1:5, App. C ghi 2:1:7.
    - Gate chấp nhận khi score tăng ngặt (Alg. 1 dòng 20): lật một task là đủ. Dsel bị dùng lại qua mọi step nên thiên lệch do adaptive reuse.

**Loại:** methodological (tích hợp), empirical.

**Tín hiệu bị bỏ phí:**
- Gate chạy s_cur và s̃ trên **cùng** Dsel (Alg. 1 dòng 2, 17) nên có sẵn vector cặp repair/regression theo task, nhưng chỉ so mean và cache một scalar theo hash (dòng 15-20).
- Edit bị loại chỉ ghi "edit đã thử + mức tụt điểm" (§3.5), ở mức **bundle tới L_t edit**. Không biết edit nào gây hại; edit tốt nằm trong bundle xấu bị loại theo.
- Buffer reset mỗi epoch (dòng 5). Phân nhóm improvement/regression có làm ở slow update, nhưng chỉ 20 task train, một lần mỗi epoch (§3.6), không dùng cho gate.
- `support_count` của merge (prompt C.2) là do LLM ước lượng, không đối chiếu với hiệu quả đo được.

---

## 2. SkillOS
1. **Bài toán mới?** Không hẳn. RL cho memory/skill curation đã có; mới ở horizon dài và các thao tác update/delete (§1, §2).
2. **Trước đó:** curation bằng prompt/heuristic (ReasoningBank, MemP), hoặc RL trên task stream ngắn.
3. **Hạn chế:** stream ngắn chủ yếu thưởng insert, ít tín hiệu cho update/delete (§2).
4. **Core insight:** chất lượng curation chỉ lộ ra ở task liên quan về sau, nên phải train trên **nhóm task phụ thuộc nhau** (§3.2.1).
5. **Phần mới:** grouped training instance (App. B.2) + composite reward r = r_task + λf r_fc + λu r_cnt + λc r_comp (Eq. 1), tách curator khỏi executor đóng băng.
6. **Kế thừa:** GRPO, SKILL.md format, BM25, prompt/env của GiGPO.
7. **Vì sao chạy:** task đầu tạo skill, task sau trong nhóm chấm skill đó; reward phụ làm dày tín hiệu trễ.
8. **Lợi ích:** ALFWorld, executor Qwen3-8B: 61.2±4.6 so với ReasoningBank 55.7±3.1 và No Memory 47.9 (Table 1). Executor Gemini-2.5-Pro: 80.2 so với SkillOS-gemini 79.3. Reasoning trung bình 73.8 so với 69.6 (Table 2).
9. **Ablation (Table 3, ALFWorld):** đủ 61.2; bỏ r_cnt 58.6; bỏ r_comp 60.0; **bỏ grouping 57.3**. Table 3 không có std. **Suy luận:** std của bản đủ là 4.6 (Table 1), nên cả ba mức giảm (1.2-3.9 pp) đều nằm trong 1 std.
10. **Tổng quát/chi phí:** 4 executor (Gemini-3.1-Flash-Lite ở App. C.1), ALFWorld, WebShop, 3 bộ reasoning; 3 run. 16 H100, 2.5-5 ngày mỗi domain.
11. **Hạn chế.** Tác giả (App. D): BM25 đơn giản, skill chỉ là một file Markdown. **Suy luận:** r_cnt do Qwen3-32B chấm theo văn bản, không theo hiệu quả; phụ thuộc nhãn nhóm (6 task type của ALFWorld có sẵn); ALFWorld test chỉ 140 task.

**Loại:** methodological, empirical.

**Tín hiệu bị bỏ phí:**
- N rollout của GRPO chạy **cùng nhóm task** với repo khác nhau, tạo ma trận (rollout × task) ghép cặp. r_task lấy trung bình thành một scalar, và "advantage A_n is assigned uniformly to all tokens in c_n" (Eq. 2, §3.2.2). Quyết định ở vị trí i chỉ ảnh hưởng task > i, nhưng vẫn nhận công/tội của task ≤ i.
- Paper đo skill nào được dùng (Fig. 6: coverage, số skill/ví dụ) nhưng chỉ để phân tích, không đưa vào reward hay credit.
- Task đầu của mỗi nhóm chạy với repo rỗng, tức có sẵn baseline no-skill, nhưng bị loại khỏi r_task và không dùng làm đối chứng.

---

## 3. SkillRL
1. **Bài toán mới?** Không. Memory-augmented RL đã có (EvolveR, MemRL, Mem0+GRPO).
2. **Trước đó:** lưu raw trajectory hoặc bản nén, thường bỏ failure (§1).
3. **Hạn chế:** dài, nhiễu, không rút ra nguyên tắc; memory không đồng tiến hóa với policy.
4. **Core insight:** trừu tượng hóa kinh nghiệm thành skill, cho library và policy cùng tiến hóa (§1).
5. **Phần mới:** SkillBank hai tầng general/task-specific (§3.2); vòng evolution kích hoạt khi Acc(C) < δ (Eq. 7, Alg. 1 dòng 26-29).
6. **Kế thừa:** GRPO, SFT từ teacher (o3), retrieval theo embedding.
7. **Vì sao chạy:** general skill dẫn exploration trong sparse reward; SFT dạy cách dùng skill trước RL.
8. **Lợi ích:** ALFWorld 89.9 so với GRPO 77.6; WebShop 72.7 so với 66.1 (Table 1); search QA 47.1 so với EvolveR 43.1 (Table 2).
9. **Ablation (Table 3, ALFWorld/WebShop; đủ 89.9/72.7):** bỏ hierarchy 76.8/61.4; thay skill bằng raw trajectory 61.7/50.2; **bỏ SFT 65.2/46.5**; bỏ evolution 84.4/70.3.
10. **Tổng quát/chi phí:** Qwen2.5-7B là chính, thêm Kimi-K2.5 (Table 5); 9 benchmark. 8 H100, khoảng 30 giờ; 7,500 SFT trace cho ALFWorld (Table 4).
11. **Hạn chế.** Tác giả (App. A): phụ thuộc teacher mạnh, tốn compute, library phình gây nhiễu retrieval. Checklist tự ghi **không có error bar**. **Suy luận:**
    - Bỏ SFT (65.2) còn **thấp hơn GRPO thuần** (77.6): đưa skill cho policy chưa SFT có hại. Không có đối chứng "SFT bằng trace o3 nhưng không skill", nên không tách được gain của skill khỏi gain của distillation từ o3.
    - Khi Qwen-7B tự làm teacher, kết quả là 42.5 (Table 5), cũng dưới GRPO 77.6.
    - Update là phép hợp SkillBank ∪ S_new (dòng 29): library tăng 55 → 100, không có bước kiểm định hay xóa.

**Loại:** methodological, empirical.

**Tín hiệu bị bỏ phí:**
- Mỗi group có G trajectory cùng task, cùng skill, reward khác nhau (Eq. 8). Chỉ dùng cho gradient của policy, không quay lại đánh giá skill.
- Skill mới được thêm mà không so with/without. Acc(C) trước và sau mỗi lần evolution (5 step/lần) có sẵn nhưng chỉ dùng làm trigger.
- Agent trích dẫn ID skill trong `<think>` (Fig. 6, ví dụ gen_001), tức có log sử dụng theo từng bước, nhưng không khai thác để tính credit.
- Train rollout thất bại không đi vào evolution; chỉ validation failure, tối đa 5-10 mẫu (Table 4).

---

## 4. SkillGen
1. **Bài toán mới?** Không; tác giả nêu khung mới là xem skill như intervention (§1, §2).
2. **Trước đó:** Trace2Skill, SkillX, EvoSkill, CoEvoSkills.
3. **Hạn chế:** học chủ yếu từ success, hoặc tóm tắt failure riêng lẻ; không kiểm net effect của skill (§1).
4. **Core insight:** skill là can thiệp; cần đo repair n01 **và** regression n10 trên cùng instance (Eq. 11-12).
5. **Phần mới:** contrastive induction ghép failure với success gần nhất (Eq. 7); paired verification + feedback keep/remove/add/emphasize (Eq. 13-14); best-of-K + gate (Eq. 16-17).
6. **Kế thừa:** potential outcomes (Rubin), clustering + LLM summary, vòng refine.
7. **Vì sao chạy:** contrast chỉ ra bước bị thiếu mà chính agent đã từng làm được; gate giữ nguyên baseline khi skill không giúp.
8. **Lợi ích:** cả 8 model đều tăng trung bình, +3.27 đến +10.08 pp; 80 entry: 50 tăng, 25 không đổi, 5 giảm (Table 1).
9. **Ablation (Fig. 3):** A1-A5 (ICL thay skill, bỏ refinement, bỏ gate, bỏ failure lessons, plain text), bản đủ thắng mọi cặp; số chính xác chỉ có trong hình, tôi không trích. Fig. 7c: ở round 8, ứng viên mới nhất Δ = −3.1 pp, best-of-K +8.1 pp. **Không có ablation tách riêng contrastive pairs C.**
10. **Tổng quát/chi phí:** 8 model chính, thêm τ-Bench và ChemLLMBench; transfer 120 cặp off-diagonal, 70% không âm, 42% > +5 pp. Trung bình 5.6M token, khoảng $8.2/skill (Table 4).
11. **Hạn chế.** Tác giả (App. C.9): skill đã qua gate vẫn regress. Llama-3.1-8B ALFWorld OOD: 51 repair, 57 regression (67.45 → 65.10); Mistral-Nemo yield prediction 43.33 → 20.00. **Suy luận:**
    - Eq. 12 không chệch chỉ "for a fixed, non-adaptively chosen skill" (lời tác giả), nhưng Eq. 16 lấy argmax trên K=8 với cùng Dver, và refinement cũng đọc Dver. Ước lượng G_m(s*) vì vậy lạc quan. Fig. 7 đo trên chính Dver, nên +8.1 chứa selection bias.
    - Dver = 30% pool (App. C.4). Pool 30 (τ-Bench, ChemLLMBench) → khoảng 9 instance; pool 150 → 45. Ngưỡng max{2, ⌈0.05m⌉, 1} nghĩa là net 2-3 instance.
    - **Mô phỏng của tôi** (skill không có tác dụng, 8 ứng viên độc lập, m=45, 10-30% instance đổi kết quả): xác suất qua gate 64-90%, so với 11-25% khi chỉ có 1 ứng viên; bias kỳ vọng của giá trị max 6.7-11.6 pp. Ứng viên thật có tương quan nên đây là mức gần trần.

**Loại:** methodological, scientific insight (khung intervention), empirical.

**Tín hiệu bị bỏ phí:**
- Bảng 2×2 (Eq. 11) đủ cho McNemar/CI, nhưng gate chỉ dùng hiệu n01 − n10. 3-0 và 13-10 được coi như nhau dù độ tin cậy khác hẳn.
- Có kết quả từng instance của cả K ứng viên trên cùng Dver (ma trận K × m) nhưng chỉ giữ argmax. Không dùng để ước lượng nhiễu, hiệu chỉnh selection, hay **học điều kiện áp dụng** (instance nào nên bật skill).
- Skill hoặc bật cho mọi instance hoặc tắt hẳn (Eq. 17). Q_repair và Q_regress (Eq. 13) là nhãn sẵn cho routing nhưng chỉ được đổi thành lời khuyên văn bản.
- Khi gate off, mọi ứng viên và bằng chứng bị bỏ.

---

## 5. FGSE (falsgate)
1. **Bài toán mới?** Một phần: đặt câu hỏi "khi nào được ghi vào memory" thành admission control. Self-evolving memory thì đã có.
2. **Trước đó:** ghi thẳng lesson (Reflexion, ExpeL-style, ACE, A-Mem).
3. **Hạn chế:** gain cục bộ không đảm bảo an toàn; lesson rộng gây boundary/archive harm (§3, Fig. 2).
4. **Core insight:** update là giả thuyết có thể bác bỏ: tìm phản ví dụ trước khi commit.
5. **Phần mới:** hypothesis (c, b, e, v) (Eq. 3); ba bộ probe T/F/R (Eq. 5, 27-28); gate ba điều kiện (Eq. 8); thu hẹp precondition một lượt (Eq. 30-31).
6. **Kế thừa:** ReAct, memory retrieval, verifier của benchmark, empirical-Bernstein và KL bound.
7. **Vì sao chạy:** probe nhắm vào ranh giới lộ overgeneralization sớm hơn probe ngẫu nhiên (App. D.2, Fig. 7).
8. **Lợi ích (Table 1, DeepSeek-V3.1):** WebArena 39.8, AppWorld avg 78.8 (ACE online 68.2), τ-Retail/Airline 0.724/0.487. Harmful updates 3.6% so với ACE online 7.9% (Table 5).
9. **Ablation (Table 2 và 6):** bỏ falsification probes: WebArena −2.4, P_fail 5.0 → 18.6%, harmful 3.6 → 10.6%. Bỏ structured hypothesis giảm mạnh nhất: WebArena −4.2, AppWorld −5.9.
10. **Tổng quát/chi phí:** 3 backbone, 14 bộ dữ liệu (Fig. 4). Khoảng 5.55×10^5 LLM call và 8.41×10^5 verifier call cho phần báo cáo (Table 4). 104/380 ứng viên được commit (§6.3).
11. **Hạn chế.** Tác giả: chỉ nhắc verifier học được hoặc xấp xỉ như future work (§7). **Suy luận:**
    - **Định lý không bao phủ gate được chạy.** Theorem 1 dùng LCB/UCB (Eq. 12); thí nghiệm dùng tỉ lệ thực nghiệm (Eq. 8; App. A.4 nói rõ). Với budget mặc định (8/16/16) và 0/16 lỗi, tôi tính UCB_F (Eq. 57, |H|=3, α=0.05 chia đều) ≈ 0.39, trong khi δ = 0.05. Cần khoảng 206 probe không lỗi mới đạt. Regression slack ≈ 0.92 so với β = 0.01, cần khoảng 1,375 probe. Tức gate có đảm bảo sẽ **không bao giờ commit** ở budget này.
    - 1/16 = 6.25% > δ, nên gate thực tế là "0 lỗi trên 16". Hypothesis có tỉ lệ lỗi thật 10% vẫn qua phần này 18.5% số lần.
    - P_fail (Eq. 7) tính cả E_h = 0 mà không trừ trạng thái gốc: agent vốn đã sai ở probe đó vẫn bị quy lỗi cho h.
    - Định lý có điều kiện theo từng round; không kiểm soát sai số tích lũy trên hàng trăm ứng viên. Hypothesis được test riêng lẻ, không test tương tác dù tối đa 5 cái cùng bật (Table 3 phụ lục, Eq. 37).
    - Fig. 4 theo domain cho P_fail 3.8-19.8% và harmful 1.9-13.1%, cao hơn con số headline 5.0% / 3.6%; paper không nói cách gộp.
    - Nhiều baseline ở Table 1 khác backbone (GPT-4, GPT-4o-mini...).

**Loại:** problem (framing), methodological, theoretical (nhưng lệch với triển khai), empirical.

**Tín hiệu bị bỏ phí:**
- Audit record lưu Δ_h(x) của mọi probe (Eq. 40), nhưng gate chỉ dùng ba trung bình và bỏ độ bất định; S_fail có phạt cỡ mẫu (Eq. 34) chỉ dùng để phân tích.
- Hypothesis bị reject "excluded from retrievable memory" và không quay lại proposer H_φ. Phản ví dụ tìm được không thành tri thức âm.
- Seed-level sign consistency (App. D.2, Fig. 8) tách rất rõ commit/reject nhưng không nằm trong gate.
- Vi phạm sau commit chỉ cập nhật u_t rồi gỡ khỏi retrieval (Eq. 38-39), không kích hoạt refine lại precondition.

---

## 6. AWM
1. **Bài toán mới?** Không; học routine/skill từ kinh nghiệm đã có. Mới ở web navigation với workflow memory.
2. **Trước đó:** agent không thích nghi; Synapse lấy ví dụ đầy đủ; SteP dùng workflow viết tay.
3. **Hạn chế:** ví dụ cụ thể làm lệch lựa chọn element; viết tay tốn công (§3.2.1).
4. **Core insight:** sub-routine trừu tượng, thay giá trị cụ thể bằng biến, tái dùng tốt hơn cả trajectory (§2.3).
5. **Phần mới:** induction module I(E) → W bằng LM và vòng online induce-integrate-utilize (§2.3, Fig. 4).
6. **Kế thừa:** BrowserGym, evaluator của Pan et al. (2024), element filtering của MindAct/Synapse.
7. **Vì sao chạy:** workflow nhỏ ghép thành workflow lớn dần (Fig. 6).
8. **Lợi ích:** WebArena 35.5 so với BrowserGym 23.5 (+12.0 pp, 51.1% tương đối) (Table 1). Mind2Web cross-task step SR 45.1 so với MindAct 36.2 (Table 3).
9. **Ablation:** LM induction và rule-based **gần như bằng nhau trên WebArena: 35.5 và 35.6** (Table 5); Mind2Web step SR 45.1 và 43.4 (Table 6). Text so với code: 45.4 và 45.1 (Table 7). **Không có ablation cho evaluator.**
10. **Tổng quát/chi phí:** GPT-4, GPT-3.5; 2 benchmark. Bớt khoảng 2 step/task (5.9 so với 7.9). Không thấy báo chi phí token.
11. **Hạn chế.** Tác giả: agent khó biết khi nào nên lệch khỏi workflow (action F1 57.3 so với 60.6); workflow online có thể sai (§3.2). **Suy luận:** ablation WebArena không ủng hộ luận điểm "trừu tượng hóa là nguyên nhân"; memory chỉ thêm, không xóa; Table 11: gộp offline+online làm task SR cross-task rơi 4.8/4.0 → 1.6, tức các bộ workflow can thiệp lẫn nhau.

**Loại:** methodological, empirical.

**Tín hiệu bị bỏ phí:**
- Trajectory bị evaluator chấm 0 bị vứt hoàn toàn (§2.3 online: chỉ induce khi L_eval = 1).
- Utility rate 0.94, coverage 0.40 (Table 10) chỉ là thống kê sau; không đo workflow nào **giúp** hay **hại**, và không dùng để tỉa memory.
- Điểm lệch khỏi workflow là nhãn tự nhiên cho precondition, được nhận ra trong phần thảo luận nhưng không ghi lại.

---

## 7. ReasoningBank
1. **Bài toán mới?** Không; test-time learning với memory. Memory-aware scaling (MaTTS) là khía cạnh mới hơn.
2. **Trước đó:** Synapse (trajectory), AWM (workflow), chỉ từ success.
3. **Hạn chế:** bỏ failure, mức trừu tượng thấp (§1, §2).
4. **Core insight:** lưu chiến lược ở mức reasoning từ cả success lẫn failure; memory và test-time scaling cộng hưởng (§3.3).
5. **Phần mới:** schema title/description/content + trích từ failure (§3.2); MaTTS parallel (self-contrast) và sequential (§3.3).
6. **Kế thừa:** LLM-as-a-judge, embedding retrieval, best-of-N, self-refine.
7. **Vì sao chạy:** nhiều rollout cùng query cho contrast, lọc mẫu ngẫu nhiên.
8. **Lợi ích (Table 1):** WebArena tổng thể Gemini-2.5-flash 40.5 → 48.8 (AWM 44.1); pro 46.7 → 53.9; Claude-3.7 41.7 → 46.3. SWE-Bench-Verified pro 54.0 → 57.4 (Table 2).
9. **Ablation:** success-only 46.5 → thêm failure 49.7 (Fig. 7, Shopping). MaTTS so với vanilla TTS ở k=5: 55.1 và 52.4 (Fig. 4). Số experience retrieve: 1 → 49.7, 2 → 46.0, 3 → 45.5, 4 → 44.4 (Fig. 13).
10. **Tổng quát/chi phí:** 3 backbone + Gemma-3-12B (17.1 → 24.1, Table 6); 3 benchmark. Token +4.3% so với No Memory (Table 5).
11. **Hạn chế.** Tác giả (App. E): retrieval/consolidation đơn giản, phụ thuộc judge. **Suy luận:**
    - **Nhãn đúng/sai đóng góp ít.** Fig. 8 (tôi đọc từ ảnh trang 11), judge accuracy 100/90/80/70/60/50% cho SR 52.4/49.7/48.7/49.7/47.6/47.6. Nhãn **ngẫu nhiên** vẫn đạt 47.6, trên No Memory 39.0 và trên success-only 46.5. Khoảng 64% gain so với nhãn hoàn hảo còn lại khi nhãn không mang thông tin.
    - Thêm experience thứ hai làm giảm SR, nhưng bank chỉ append (App. A.2).
    - Các ablation chạy trên một subset (Shopping, 187 task), không có std trong phần tôi đọc.
    - Text §4.4 nói scaling "reduces performance" với memory yếu, còn số lại tăng (40.6 → 41.2; 44.4 → 45.5).

**Loại:** methodological, empirical, scientific insight (synergy).

**Tín hiệu bị bỏ phí:**
- k rollout cùng query (MaTTS) cho ước lượng tỉ lệ thành công và phương sai mỗi task; chỉ dùng để LLM viết tối đa 5 memory item.
- Prompt bắt agent "explicitly discuss if you want to use each memory item" mỗi bước (App. A.2): log sử dụng ở mức item, không khai thác.
- JSON lưu cả trajectory gốc và query cho mỗi entry, nhưng không cập nhật giá trị của item theo kết quả của các task đã retrieve nó.
- Không có đối chứng bật/tắt memory cho cùng query, nên không biết item nào gây hại.

---

## 8. ACE
1. **Bài toán mới?** Không; context adaptation. Đóng góp chẩn đoán là "brevity bias" và "context collapse" (§2.2).
2. **Trước đó:** GEPA, MIPROv2, Dynamic Cheatsheet (rewrite nguyên khối).
3. **Hạn chế:** rewrite làm context sụp: 18,282 token/66.7 → 122 token/57.1, dưới baseline 63.7 (Fig. 2).
4. **Core insight:** context nên là playbook chi tiết, tăng dần, sửa theo từng mục (§3).
5. **Phần mới:** delta update theo bullet có ID + counter, merge không dùng LLM (§3.1); grow-and-refine (§3.2); tách Reflector.
6. **Kế thừa:** kiến trúc của Dynamic Cheatsheet, ReAct.
7. **Vì sao chạy:** sửa cục bộ không xóa tri thức cũ; KV cache làm context dài rẻ (§4.7).
8. **Lợi ích:** AppWorld offline trung bình 59.4 so với ReAct 42.4, GEPA 46.4 (Table 1). FiNER/Formula offline 78.3/85.5 so với GEPA 73.5/71.5 (Table 2).
9. **Ablation:** không incremental update: test-normal trung bình 56.9 so với 70.3 (Table 18), đây là ablation tách core rõ nhất. Bỏ Reflector + multi-epoch 55.1, bỏ multi-epoch 56.8, đủ 59.4 (Table 3).
10. **Tổng quát/chi phí:** DeepSeek-V3.1 là chính, thêm GPT-OSS-120B, GPT-5.1, Llama-3.3-70B; 5 bộ. So với GEPA: latency −82.3%, rollout −75.1% (Table 4a).
11. **Hạn chế.** Tác giả (§5): cần Reflector tốt; không có feedback tin cậy thì giảm (FiNER online không nhãn 67.3 so với base 70.7); task đơn giản không cần context dài. **Suy luận:**
    - Dòng ACE online ở Table 1 (69.6/53.6/66.0/48.9) **trùng với bản "+ offline warmup"** ở Table 3. ACE online thuần là 56.1 trung bình, so với DC 51.9: gain nhỏ hơn con số 7.6.
    - Dedup threshold 50/70/90% cho 77.0/73.9/78.6 (Table 20): không đơn điệu, biên độ 4.7 pp, lớn hơn mức đóng góp của Reflector (1.7) và multi-epoch (2.6) theo trung bình Table 3 (khác benchmark). Không có std.
    - Không có bước kiểm định trước khi thêm bullet; đây cũng là nguồn tiết kiệm chi phí so với GEPA (§4.7).

**Loại:** scientific insight (context collapse), methodological, empirical.

**Tín hiệu bị bỏ phí:**
- Counter helpful/harmful (§3.1) do model **tự gắn tag** khi đọc trajectory, không phải hiệu quả đo được; không kèm số lần bullet xuất hiện hay độ bất định, và không có ablation cho counter.
- Multi-epoch chạy lại cùng query với playbook khác (tối đa 5 epoch): có cặp trước/sau theo query, tức đo được bullet mới sửa/phá task nào. Không dùng.
- Thí nghiệm harmful reflector (Table 17: mỗi 5 step vẫn 76.1, chỉ −2.2 so với 78.3) cho thấy bullet có hại nằm lại playbook, nhưng chỉ được đọc như bằng chứng robustness.

---

## 9. GEPA
1. **Bài toán mới?** Không; prompt optimization cho compound AI system.
2. **Trước đó:** GRPO (nhiều rollout), MIPROv2 (Bayesian trên instruction + demo), TextGrad/Trace (greedy).
3. **Hạn chế:** RL cần hàng chục nghìn rollout; greedy kẹt local optimum (Fig. 6a).
4. **Core insight:** trace ngôn ngữ chứa nhiều thông tin hơn scalar reward; phản tư trên trace đáng giá hơn mỗi rollout (§1).
5. **Phần mới:** reflective mutation với feedback function μ_f (§3); Pareto theo **từng instance** (Alg. 2); system-aware merge (App. D.1).
6. **Kế thừa:** genetic search, MAP-Elites/illumination, DSPy.
7. **Vì sao chạy:** giữ ứng viên thắng ở ít nhất một instance bảo toàn chiến lược đa dạng.
8. **Lợi ích:** Qwen3-8B trung bình 54.85 so với GRPO 48.91, MIPROv2 47.84, baseline 45.23 (Table 1), với tới 35× ít rollout hơn. GPT-4.1-mini 65.22 so với TextGrad 59.14, MIPROv2 58.67 (Table 2).
9. **Ablation (Table 3, 4 benchmark, gain so với baseline):** Pareto +12.44, SelectBest +6.05, BeamSearch +5.11.
10. **Tổng quát/chi phí:** 2 model, 6 benchmark; toàn bộ thí nghiệm GPT-4.1-mini dưới $500 (App. E.3). Phần lớn rollout tiêu ở validation, "not for producing learning signals" (Obs. 1).
11. **Hạn chế.** Tác giả: phân bổ budget và thời điểm merge chưa rõ (Obs. 5); đề xuất validation động như future work (Obs. 1). Tôi không thấy mục Limitations. **Suy luận:**
    - Lọc vòng đầu so trung bình trên minibatch **3 mẫu** (Alg. 1 dòng 13-14; App. E.4), decoding temperature 0.6 hoặc 1.0: rất nhiễu theo cả hai chiều.
    - Pareto lấy max theo instance từ **một** lần chấm S[k][i]: điểm may mắn đẩy ứng viên vào frontier.
    - Trên IFBench/Qwen3-8B, GEPA+Merge 28.23 và SelectBest 30.44 **thấp hơn baseline 36.90** (Table 1, 3): không có đảm bảo không regress khi val khác phân phối test (val lấy từ IF-RLVR).
    - Không có std theo seed trong phần tôi đọc.

**Loại:** methodological, empirical, scientific insight (sample efficiency của phản hồi ngôn ngữ).

**Tín hiệu bị bỏ phí:**
- Ma trận điểm S (ứng viên × instance, Alg. 1 dòng 17) chỉ dùng để chọn cha và chọn bản cuối. Reflection LM không được cho biết con **làm hỏng** instance nào so với cha.
- Con không cải thiện minibatch bị bỏ (Alg. 1 dòng 14-19): prompt, trace và cặp trước/sau đều mất; cùng một đột biến hỏng có thể được đề xuất lại.
- Tập Pareto cho biết ứng viên nào thắng ở instance nào (dữ liệu cho routing theo input), nhưng đầu ra là một prompt duy nhất (dòng 21).
- Merge giải xung đột module bằng điểm tổng của hai ứng viên (Fig. 9, dòng 27), không dùng điểm theo instance hay module.

---

# Quan sát chéo
1. **Paired evidence được tạo ra rồi nén thành mean.** SkillOpt (Alg. 1 dòng 20), SkillGen (Eq. 16-17), FGSE (Eq. 8), GEPA (Alg. 1 dòng 14, 21) đều chạy trước/sau trên cùng instance. Không gate nào được triển khai có dùng độ bất định; FGSE có bound nhưng chỉ trong định lý.
2. **Validation set bị dùng lại không hiệu chỉnh.** SkillOpt mỗi step, SkillGen best-of-8, GEPA cả budget. Không paper nào đo selection bias của gate.
3. **Nhãn outcome có thể không phải nguồn gain chính.** ReasoningBank Fig. 8 (nhãn ngẫu nhiên 47.6 so với No Memory 39.0); AWM Table 5 (rule 35.6, LM 35.5); ACE Table 17. Phản chứng: ACE FiNER online không nhãn xuống dưới base (67.3 so với 70.7), nên kết luận phụ thuộc task.
4. **Mâu thuẫn: nhiều hay ít context?** GEPA Obs. 4: prompt ngắn đi cùng hiệu năng cao. ACE: context dài, để model tự lọc. ReasoningBank Fig. 13: từ 1 lên 4 experience giảm 49.7 → 44.4. AWM Table 11: gộp hai memory thì giảm. Biến gây nhiễu chưa ai tách: dài, liên quan, hay **xung đột** giữa các mục.
5. **Hiệu quả của một method không bền qua backbone.** AWM báo +12.0 pp với GPT-4; ReasoningBank đo lại AWM được +3.6 (flash), +0.9 (pro), −0.9 (Claude-3.7). Khác action space, baseline và tập task nên chỉ là gợi ý.
6. **Credit theo mục gần như vắng mặt.** SkillOS chia đều advantage; SkillRL và ReasoningBank có log trích dẫn skill nhưng không dùng; ACE dùng tag tự khai; SkillOpt loại nguyên bundle.
7. **Skill hiện diện chưa đủ để có lợi.** SkillRL bỏ SFT 65.2 < GRPO 77.6. SkillGen có skill qua gate mà vẫn 51 repair / 57 regression. Chưa paper nào biến repair/regression thành **quy tắc bật/tắt theo instance**; FGSE gần nhất, với precondition do LLM viết và một lượt thu hẹp.

# Phạm vi đọc
- **Đã đọc:** method, main experiments, ablation và limitations (nếu có) của cả 9 bài, cùng các phụ lục được trích ở trên.
- **Chưa đọc hoặc chỉ lướt:** phần lớn prompt template; ví dụ prompt dài của GEPA (App. K, L) và thí nghiệm kernel/adversarial chỉ đọc phần chính; bằng chứng đầy đủ của FGSE App. B (chỉ đọc setup, bound và phát biểu); nửa cuối App. B.2-B.3 và App. E-F của SkillOS; phần cuối prompt optimizer của SkillOpt; các bảng ACE theo GPT-OSS-120B và bảng token A.3; AWM §4.3 (HTML) và §5; case study của các bài.
- **Hình:** chỉ mở ảnh trang 11 của ReasoningBank. Số từ các hình khác lấy theo text trích xuất; tôi không suy số từ đường cong hoặc cột.
- **Tự tính, không có trong paper:** các bound FGSE, xác suất qua gate, mô phỏng SkillGen, tỉ lệ 64% của ReasoningBank.
