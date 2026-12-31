# Notes C — 8 paper main track (mem1, mmpo, acon, hist2state, memrl, jitrl, cfdistill, unfaithful)

Quy ước: **[TG]** = tác giả nói; **[suy luận]** = tôi suy ra từ phương pháp/số liệu, tác giả không viết. Venue do người giao việc xác minh, tôi không kiểm lại. "pp" = điểm phần trăm.

---

## 1. MEM1 — Learning to Synergize Memory and Reasoning (mem1.txt)

1. **Bài toán mới?** Không. Context tăng vô hạn đã được xử lý bằng summarizer/RAG (§2). Phần mới về bài toán chỉ là cách ghép N câu hỏi thành task multi-objective (§3.3).
2. **Cách cũ:** nối toàn bộ lịch sử (ReAct, Search-R1, DeepResearcher) hoặc gắn external memory (A-MEM).
3. **Hạn chế cụ thể:** module memory thường train tách khỏi policy; agent RL thì để prompt dài dần (§1–2).
4. **Core insight:** token reasoning có thể kiêm working memory. Nếu xoá hết context cũ, chỉ giữ `<IS>` mới nhất, outcome reward tự ép policy học cách nén (§3.1).
5. **Kỹ thuật mới:** rollout tỉa context (Alg. 1, dòng 14) + masked trajectory với 2D attention mask để tính log-prob/value đúng khi context đổi mỗi turn (§3.2, Fig. 3).
6. **Kế thừa:** PPO, veRL, pipeline Search-R1, mask token `<info>`, EM reward.
7. **Vì sao hoạt động:** không còn đường nào khác để mang thông tin sang turn sau, nên muốn có reward phải lưu đúng thứ cần.
8. **Lợi ích:** Table 1, 16-objective: EM 1.97 so với 0.567 của Qwen2.5-14B-Inst và 0.730 của 7B+A-MEM; peak token 10.4 vs 38.4 (×10²). Ở 2-objective lại thua 14B (0.709 vs 0.732). WebShop 70.87 vs AgentLM-13B 70.80 (Table 2), tức gần như hoà, lợi ích chính là token.
9. **Ablation cô lập core:** không có ablation "RL trên cùng task 2-objective nhưng giữ full context", nên không tách được lợi ích của consolidation khỏi lợi ích của việc train trên 2-objective (Search-R1 chỉ train 1-objective, App. A.4.2) **[suy luận]**. Có: prompt/rollout không train (truncate) 0.262 → MEM1 0.709 ở 2-obj; RL vs SFT 0.709 vs 0.433 ở 2-obj, 1.900 vs 0.000 ở 16-obj (App. D.1 Table 4); format reward làm giảm 0.709 → 0.466 (App. D.2).
10. **Tổng quát/chi phí:** 1 backbone train (Qwen2.5-7B Base); QA (Wiki RAG, web QA zero-shot) + WebShop; 4×H100/H200 (App. A.1).
11. **Limitations:** [TG] cần reward kiểm chứng được. [TG, App. A.7] position id của `<IS>` không khôi phục đúng attention gốc. **[suy luận]** (a) 16 câu hỏi ghép là độc lập nên "long horizon" chủ yếu là nhiều slot, không phải phụ thuộc nhân quả dài; (b) 1.97/16 EM ≈ 12% mỗi câu, vẫn thấp; (c) thông tin đã xoá là mất vĩnh viễn, không có cơ chế phát hiện/khôi phục.

**Loại đóng góp:** methodological (chính), problem (task augmentation), empirical.

**Tín hiệu bị bỏ phí**
- Reward EM là tổng trên từng sub-question (App. A.4.1), và câu trả lời tách bằng dấu ";". Vector đúng/sai theo câu bị cộng thành một scalar, dù biết từng câu được tra ở turn nào (prompt bắt mỗi query chỉ hỏi một câu). Đây là credit assignment có cấu trúc gần như miễn phí.
- `<info_t>` bị xoá khỏi context (Alg. 1 dòng 14) nhưng trainer vẫn có đủ. Có thể kiểm đáp án có trong `<info_t>` mà vắng trong `<IS_{t+1}>`: nhãn "mất thông tin khi nén" trực tiếp. Không được dùng.
- Critic PPO cho V tại từng token (Fig. 3). Hiệu V trước/sau biên `<IS_t>`→`<IS_{t+1}>` là ước lượng mất mát do nén; chỉ dùng trong advantage chung, không phân tích.

---

## 2. MMPO — Meta-Cognitive Memory Policy Optimization (mmpo.txt)

1. **Mới?** Không; tối ưu policy tóm tắt đệ quy đã có MemAgent, MEM1.
2. **Cách cũ:** RL theo outcome cuối trên recursive summary.
3. **Hạn chế:** reward cuối không định vị summary nào làm hỏng memory (§1).
4. **Core insight:** chất lượng memory trung gian ≈ độ rõ của belief mà nó sinh ra; đo bằng entropy câu trả lời cho một anchor question hỏi "tiến độ + còn thiếu gì" (Eq. 4–5).
5. **Kỹ thuật mới:** R_k = α·σ(−H_BE(m_k)) + r_final (Eq. 6), advantage theo độ sâu k trong nhóm (Eq. 7), rồi lấy trung bình các k ≥ t (Eq. 8).
6. **Kế thừa:** workflow MemAgent/MEM1 giữ nguyên, GRPO, clipped PPO, entropy cấp token.
7. **Vì sao:** H(y|m,q) = H(y|m,q,s) + I(y;s|m,q) (Eq. 18); nếu số hạng đầu ổn định thì entropy giảm khi memory xác định trạng thái tốt hơn (Eq. 21–24, giả định A1–A2).
8. **Lợi ích:** Table 1: 7B trung bình +3.14pp và 14B +3.12pp ở 224K–3.5M. Table 2: 16-obj EM 2.43 vs MEM1 1.97. Table 3: WebShop 77.25 vs 70.87.
9. **Ablation core:** Table 4 (56K, 7B): Outcome Only 80.47; direct-answer 78.17; gap-only 82.02; progress+gap 82.98. Table 6: NLL 79.12, memory length 79.84, random-question 80.05.
10. **Tổng quát/chi phí:** 2 cỡ Qwen2.5; RULER-HotpotQA, multi-obj QA, WebShop; +12% wall-clock train, 0% khi suy luận (App. E.3); G=16 (App. F).
11. **Limitations:** [TG] proxy phụ thuộc anchor question (App. G). **[suy luận]**
   - Eq. 3 dùng phân phối thật P(s|m), Eq. 4 dùng phân phối của LLM. Memory **sai nhưng tự tin** có H_BE thấp và được thưởng. Paper không có thí nghiệm confident-wrong; r_final chỉ neo ở mức trajectory.
   - Bằng chứng ngay trong paper: direct-answer probe tương quan |r| = 0.54 với accuracy nhưng làm giảm 80.47 → 78.17. **Tương quan với outcome không bảo đảm là reward tốt.**
   - Ý nghĩa thống kê: cả 10 số RL-MemAgent-7B là bội của 1/128 (vd 80.47 = 103/128), còn 5/10 số MMPO-7B thì không (82.38, 81.03, 82.98, 79.56, 75.22), gợi ý tập/giao thức đánh giá khác nhau. Với n≈128, SE ≈ 3.5pp, lớn hơn mức tăng ~3pp. Paper không báo seed/CI; Fig. 5b nói 500 episode cho phân tích tương quan.
   - 7B ở 28K giảm: 82.03 → 81.03.

**Loại:** methodological; scientific insight (belief clarity); lý thuyết chỉ ở mức biện minh, không có bound.

**Tín hiệu bị bỏ phí**
- Eq. 5 lấy **trung bình** entropy trên token của câu trả lời greedy y*, rồi vứt nội dung y*. Nhưng y* nói rõ "còn thiếu gì": có thể đối chiếu với o_{t+1..T} hoặc với đáp án để biết belief đúng hay sai (calibration), không chỉ chắc hay không.
- Eq. 6–7 chuẩn hoá mức tuyệt đối của H_BE theo độ sâu k. ΔH_BE từng bước (thứ mà Fig. 3b cho thấy tương quan r = −0.684) không được dùng làm reward.
- G=16 rollout/prompt cùng độ sâu k thấy cùng chunk o_k (workflow MemAgent đọc tuần tự), nên có 16 memory khác nhau cho **cùng lịch sử quan sát**: đủ để ước lượng P(success|m_k) thực nghiệm và hiệu chuẩn H_BE. Chỉ dùng để tính mean/std.

---

## 3. ACON — Optimizing Context Compression (acon.txt)

1. **Mới?** Không; nén context cho agent đã có (§2).
2. **Cách cũ:** FIFO, retrieval, LLMLingua, prompt nén chung; hoặc RL gộp nén vào agent (MEM1).
3. **Hạn chế:** heuristic dễ vỡ; RL đòi quyền truy cập weight (§1, Table 7).
4. **Core insight:** so sánh cặp "thành công khi không nén / thất bại khi nén" cho tín hiệu ngôn ngữ giàu hơn scalar reward để sửa **guideline** nén (§3.3).
5. **Kỹ thuật mới:** UT: feedback tương phản trên D_cont (Eq. 8–9); CO: rút gọn dựa trên task thành công; rồi distill compressor (Eq. 10–11). Alg. 1.
6. **Kế thừa:** textual gradient/prompt optimization (TextGrad, OPRO), sequence-level KD, LoRA.
7. **Vì sao:** cùng task, chỉ khác nén, nên khác biệt outcome được quy cho nén.
8. **Lợi ích:** Table 1 AppWorld history: Prompting 43.5 → UT 51.2 → UTCO 56.5 (No compression 56.0), peak 9.93 → 7.33 (×10³). Qwen3-14B agent 25.6 → 33.9 (§4.4). OfficeBench: vẫn dưới no-compression (74.74 vs 76.84).
9. **Ablation core:** Table 3: bỏ contrastive feedback chỉ **51.2 → 50.6**, tức 0.6pp ≈ **1 task trên 168** **[suy luận]**. Đổi optimizer o3 → gpt-4.1 mất 3.6pp. Thành phần được quảng bá là lõi gần như không có bằng chứng riêng. Thêm một vòng UT: 56.5 → **47.0** (Table 14), dao động lớn hơn toàn bộ mức tăng UT.
10. **Tổng quát/chi phí:** agent gpt-4.1, 4.1-mini, gpt-5-chat, Qwen3-14B; AppWorld, OfficeBench, 8-obj QA, WebVoyager (70 task, 35.7 → 48.6 với history). Tối ưu < $2 + ~$20 rollout; latency **tăng** 73.24s → 87.68/101.92s (Table 4).
11. **Limitations:** [TG] chủ yếu GPT; không bảo đảm hội tụ; phá KV-cache; latency (App. A). **[suy luận]** (a) D_cont chứa cả task lật do nhiễu, vì tác giả thừa nhận T=0 vẫn không tất định (App. B.3) và mỗi điều kiện chỉ chạy 1 lần; (b) một guideline tĩnh cho cả benchmark; (c) ghép history+observation tụt còn 45.8 (Table 14), chưa giải thích.

**Loại:** methodological, empirical.

**Tín hiệu bị bỏ phí** (giàu nhất trong 8 bài)
- Bảng 2×2 ghép cặp (r_base, r'): Alg. 1 dòng 18 chỉ giữ ô **1→0**. Ô **0→1** (nén biến thất bại thành thành công) bị loại từ dòng 11 (I⁺), dù chính tác giả nêu nó là hiện tượng đáng chú ý (App. C.2, Example D.2–D.3) và nó nói thông tin nào gây distraction. So sánh |0→1| với |1→0| còn cho ước lượng nhiễu nền; không báo cáo.
- K=5 guideline × task cho ma trận thành công theo task; Alg. 1 chỉ lấy argmax trung bình. Mất thông tin "guideline nào hợp task nào".
- Feedback ở mức cả trajectory: không định vị lần nén h'_t đầu tiên gây lệch, dù chỉ cần thay h'_t bằng h_t tại từng t là đo được hiệu ứng nhân quả (cả hai đều có sẵn).

---

## 4. From History to State — Constant-Context Skill Learning (hist2state.txt)

1. **Mới?** Đóng khung mới một phần (recurring workflow, context-to-weights); SFT+RL cho agent thì không mới.
2. **Cách cũ:** ReAct giữ lịch sử, memory/skill dạng text, agent training vẫn dùng prompt dài.
3. **Hạn chế:** đọc lại quy trình và lịch sử mỗi bước, độ dài tăng theo t (Eq. 1).
4. **Core insight:** tách **quy trình tái dùng** (vào weight) khỏi **trạng thái từng bước** (state block nhỏ, tường minh); cùng tracker sinh cả state và reward (§3.1, §3.3).
5. **Kỹ thuật mới:** tracker tất định Update/Render (Alg. 1) + reward shaping căn theo chính các field đó (Eq. 7).
6. **Kế thừa:** LoRA, SFT next-action, GRPO, reward shaping, split ETO.
7. **Vì sao:** state block gần Markov cho họ task nên policy không cần lịch sử.
8. **Lợi ích:** Qwen3-8B SFT+RL: ALFWorld unseen 89.6%, WebShop 76.8%, SciWorld unseen 66.4% (Table 1); prompt token/turn giảm 2–7× (Table 2). So với bài khác gần như hoà: GiGPO 90.8 ở ALFWorld, EMPO2 76.9 ở WebShop (Table 6, số chép lại, [TG] không kiểm soát hoàn toàn).
9. **Ablation core (chỉ WebShop, Table 3):** bỏ state block 76.8 → 61.2; chỉ terminal reward 72.2. Không train: +state block 5.6 → 23.6. Fig. 3: bỏ riêng step cost còn 71.2, thấp hơn cả terminal-only 72.2.
10. **Tổng quát/chi phí:** 4 backbone, 3 benchmark; 1×A100 80GB; SFT/RL: ALFWorld ~173/~650 phút, WebShop ~143/~86 phút, SciWorld ~90/~130 phút (Table 7).
11. **Limitations:** [TG] tracker/reward đặc thù từng họ; chỉ text; không zero-shot sang skill mới. Tracker do LLM sinh: SFT 61.2 (ngang 62.2) nhưng SFT+RL chỉ 65.8 vs 76.8 (Table 5). **[suy luận]** khoảng cách chủ yếu xuất hiện ở **RL**, gợi ý chất lượng reward/state khi khám phá mới là nút thắt, không phải khả năng bắt chước; so sánh với ReAct không công bằng vì tracker chứa tri thức miền; dùng 1 seed train.

**Loại:** methodological, empirical; phần nào problem framing.

**Tín hiệu bị bỏ phí**
- Eq. 8 chuẩn hoá return trên **mọi bước t của K rollout**, nên return bước sớm và bước muộn bị so chung một mean. Tracker cho m_t **rời rạc, so khớp chính xác được** giữa các rollout: có thể tính baseline V(m_t) theo trạng thái trùng nhau. Không làm.
- Chuyển tiếp subgoal của tracker trên expert, SFT và RL cho xác suất thành công theo từng subgoal (điểm nghẽn). Chỉ dùng thành bonus cố định viết tay (Table 8).
- Lỗi của tracker sinh tự động: replay 15,111 state chỉ kiểm parse (App. 7.8), không kiểm **aliasing** (cùng b_t nhưng expert action khác nhau), dù D_k (Alg. 2) có đủ dữ liệu để đo.

---

## 5. MemRL — Runtime RL on Episodic Memory (memrl.txt)

1. **Mới?** Không; chọn memory theo utility đã có trong episodic control và M-MDP (§2–3, tác giả trích Zhou et al. 2025a).
2. **Cách cũ:** RAG theo similarity, MemP, Mem0, Self-RAG.
3. **Hạn chế:** "similar ≠ useful"; không có thước đo utility thực (§2, §4.2).
4. **Core insight:** xem việc truy hồi là hành động, học Q cho từng memory từ reward môi trường.
5. **Kỹ thuật mới:** triplet (z, e, Q) (Eq. 5); recall theo similarity rồi chọn theo điểm trộn z-score (Eq. 6–7); cập nhật EMA (Eq. 4).
6. **Kế thừa:** M-MDP, EMA/MC update, tóm tắt kinh nghiệm kiểu MemP.
7. **Vì sao:** Q lọc memory giống về nghĩa nhưng ít giúp ích.
8. **Lợi ích:** Table 1 (Last/CSR): trung bình 0.772/0.798 vs MemP 0.736/0.760. Transfer (Table 2) 0.794 vs 0.766.
9. **Ablation core:** Fig. 5 λ ∈ {0,…,1}, tốt nhất 0.5 (chỉ đồ thị, OS). Fig. 4 có/không RL (đồ thị). Table 3: cross-task 0.798 vs single-task 0.761; trên HLE 0.606 vs 0.610. Bỏ norm+gate: forgetting 0.041 → 0.073 (§5.4.2).
10. **Tổng quát/chi phí:** 4 backbone API, mỗi benchmark một backbone (App. E.4 bổ sung GPT-4o-mini); 5 cột benchmark; ~32K token/câu trên HLE.
11. **Limitations:** [TG] credit mơ hồ khi truy hồi nhiều memory (nhắc Shapley); phụ thuộc task similarity; false positive reward. **[suy luận]**
   - **Q đo tỉ lệ thành công thô, không phải uplift.** Memory hay được gọi cho task dễ sẽ có Q cao dù vô ích. r = 0.861 (Fig. 7a) giữa Q và success không phân biệt được hai khả năng này. Không có nhánh đối chứng không memory theo từng task.
   - Eq. 2 viết Q(s,m) nhưng Eq. 5 lưu một Q cho mỗi m, nên lý thuyết theo cặp (s,m) (Thm A.1) không khớp cài đặt.
   - Runtime Learning chạy lại **cùng** task 10 epoch; tác giả tự gọi mức tăng HLE là "Runtime Memorization" (App. B.3).
   - Không seed/CI.

**Loại:** methodological; theoretical (nhẹ, EMA chuẩn); empirical.

**Tín hiệu bị bỏ phí**
- §4.3: **mọi** memory trong M_ctx (k2 = 3 hoặc 5, Table 8) nhận cùng một r. Qua 10 epoch, cùng task được chạy với các tập memory khác nhau: đủ để hồi quy đóng góp biên, nhưng không dùng.
- Phase A trả k1 = 5–10, chỉ dùng k2. Các ứng viên **suýt được chọn** không để lại log; nếu ngẫu nhiên hoá nhẹ thì có ước lượng off-policy.
- Eq. 4 không lưu **số lần truy hồi**: Q sau 1 lần và sau 20 lần được z-score ngang nhau (Eq. 7), dù App. H có đếm "selected=19, success=19".
- Lượt no-memory (C(s)=∅, Eq. 6) và baseline No Memory cho sẵn mức nền theo task; không trừ vào r.

---

## 6. JitRL — Just-In-Time RL Without Gradient Updates (jitrl.txt)

1. **Mới?** Không; continual/test-time adaptation bằng memory đã có (Reflexion, AWM, EvoTest).
2. **Cách cũ:** đưa kinh nghiệm vào prompt, hoặc cập nhật weight (WebRL, GRPO).
3. **Hạn chế:** ICL yếu khi context dài; gradient RL đắt, dễ quên (§1).
4. **Core insight:** dùng memory như critic phi tham số rồi cộng thẳng advantage vào logit; đây là nghiệm đóng của bài toán có phạt KL (Eq. 8–12, Thm 4.1).
5. **Kỹ thuật mới:** ước lượng kNN V̂, Q̂ (Eq. 4–6) + cập nhật logit (Eq. 10) + mở rộng tập ứng viên bằng action trong memory (Eq. 23).
6. **Kế thừa:** nghiệm softmax của KL-regularized RL (kết quả chuẩn), kNN episodic control, optimism bonus.
7. **Vì sao:** can thiệp vào phân phối action nên không phụ thuộc việc LLM có chịu đọc memory hay không.
8. **Lợi ích:** WebArena Avg/Final 46.98/51.35 vs Memory 41.36/43.00 (Table 1); Jericho Zork1 53.0 vs EvoTest 46.8 (Table 3).
9. **Ablation core:** Table 8, cùng memory: prompt update vs logit update: Admin 48.35 → 52.31, Reddit 54.57 → 57.64. Đây là ablation sạch nhất trong nhóm, nhưng chỉ 2 domain. Không có ablation bỏ exploration bonus hay bỏ evaluator.
10. **Tổng quát/chi phí:** Gemini-2.5-flash, GPT-5-mini, DeepSeek-V3.2 (+Llama, Qwen3-32B); WebArena, Jericho (3 game); $290 vs ~$9,900 của WebRL, nhưng đắt hơn các baseline training-free $200–250 (Table 9).
11. **Limitations:** [TG, mục Limitations sau §6] phụ thuộc tập ứng viên của base model đóng băng; evaluator LLM chấm sai credit thì advantage sai. Kém hợp với thông tin khó biểu diễn bằng text. **[suy luận]**
   - **Cài đặt không phải công thức được chứng minh.** Eq. 25 / Alg. 1 Step 5 chia advantage cho max|A|. Chênh lệch nhỏ do nhiễu cũng bị phóng lên biên độ ~β, và khi dữ liệu → ∞ policy hội tụ về nghiệm khác π* của Thm 4.3.
   - Action chưa thấy: với xác suất 1−λ gán Q = 0, tức A = −V̂(s); dấu của V̂ quyết định khám phá hay tránh, không có chủ đích.
   - Return WebArena dùng γ = 0.1 (Table 11) nên gần như myopic; credit dài hạn thực ra đến từ LLM evaluator (§4.1); paper không đo độ đúng của evaluator.
   - Abstract nói vượt WebRL, nhưng **cùng backbone** 70B JitRL thua 40.88 vs 46.06 (Table 13); Table 2 (60.00 vs 46.06) dùng Gemini cho JitRL. Trên 8B on-the-fly JitRL thắng 32.97 vs 27.27 (Table 12).
   - App. O so GRPO tốt nhất 40.7 với "53.0 cùng Qwen3-32B", nhưng Table 14 ghi JitRL Qwen3-32B = **42.1**; 53.0 là số Table 3 (Gemini). Khoảng cách thật ở cấu hình đó ~1.4 điểm, dù GRPO tốn 3,200 episode so với 50.
   - β không thấy trong Table 10–11.

**Loại:** methodological, theoretical (dẫn xuất chuẩn), empirical.

**Tín hiệu bị bỏ phí**
- |N(s,a)| và phương sai của G_j trong Eq. 5 bị bỏ: trung bình 1 mẫu và 10 mẫu có trọng số như nhau, rồi Eq. 25 xoá luôn độ lớn. Bonus Eq. 6 chỉ dùng |N(s)|, vốn gần như hằng số = k.
- Evaluator xuất **usefulness và certainty riêng** (App. G.1.2) rồi gộp thành một điểm −3..+3; độ chắc chắn không đi vào ước lượng.
- Độ tương đồng Jaccard (Eq. 24) chỉ dùng để lọc, không làm trọng số kernel trong Eq. 4–5.
- Reward từng bước đến từ Evaluator(τ) (Alg. 1 Step 7). Prompt Jericho bảo evaluator căn theo thang điểm game thấy trong trajectory (App. G.2.2), nhưng không có bước nào hiệu chuẩn điểm LLM với outcome thật của môi trường.

---

## 7. Counterfactual Distillation (cfdistill.txt)

1. **Mới?** Không; học từ reflection/experience đã có (Early Experience, Agent Q, HOPE).
2. **Cách cũ:** RLVR (GRPO); playbook lúc test (ACE); world-modeling SFT (EarlyExp).
3. **Hạn chế:** RLVR gộp feedback thành scalar và "sharpen" phân phối: tăng Pass@1, ít tăng Pass@k lớn (§1, Fig. 1).
4. **Core insight:** experience e là can thiệp ngữ cảnh làm lệch policy; bỏ e khỏi input và bắt model tái tạo a'_τ từ h_τ thì độ lệch đó đi vào weight (§3.2).
5. **Kỹ thuật mới:** L_cf trên (h_τ, a'_τ) thu từ cây rollback có reflection (§3.1–3.2, Eq. 2); biến thể on-policy có thêm L_refl (§3.3).
6. **Kế thừa:** context distillation, rejection-sampling SFT (rehearsal), GRPO, Reflexion, rollback.
7. **Vì sao:** a' có xác suất thấp dưới π(·|h) nhưng cao dưới π(·|h,e); SFT mở rộng support.
8. **Lợi ích:** CodeContests Qwen2.5-72B Pass@128 47.88 vs GRPO 36.97 vs base 33.94, nhưng Pass@1 **17.12 < 20.45** của GRPO (Table 2). Sokoban RL+CD Pass@1 78.70 vs GRPO kéo dài 70.70 (Table 3).
9. **Ablation core:** Table 4: thêm L_cf vào rehearsal: Pass@128 59.33 → 62.00 (7B), 67.33 → 72.00 (14B); Pass@1 27.67 → 27.88, 37.17 → 36.50. Table 5: bỏ e so với giữ e: Sokoban Pass@128 72.00 → 78.40; WebShop 84.80 → 89.20.
10. **Tổng quát/chi phí:** Qwen2.5 7–72B, Llama 8B/70B; 5 benchmark; ~3h tương đương 10 bước GRPO (Table 12) nhưng khởi tạo từ checkpoint GRPO; 4–8 GPU GB200.
11. **Limitations:** [TG] cần feedback giàu và môi trường replay được. **[suy luận]**
   - L_cf huấn luyện trên a' **không đòi nhánh đó thành công** (định nghĩa D_cf §3.2 và App. D.4 không nêu bộ lọc outcome; chỉ reflection on-policy mới lọc, §3.3).
   - Thiếu đối chứng quan trọng: a'_τ **lấy mẫu lại không có e**, hoặc rollback tại bước ngẫu nhiên. Vì thế chưa tách được "nội dung reflection" khỏi "đa dạng do rẽ nhánh". Table 7 chỉ so chiến lược lấy mẫu ở Stage 1.
   - WebShop Pass@1 không tăng (66.38 vs 67.32, Table 5) và Pass@8 thấp hơn GRPO (75.80 vs 76.20, Table 10). SD là theo lần đánh giá, không theo seed train ([TG], App. D.6).

**Loại:** methodological; scientific insight (support vs sharpening); empirical.

**Tín hiệu bị bỏ phí**
- Mỗi lần rẽ nhánh cho **cặp action cùng trạng thái chính xác** (a_τ, a'_τ) kèm outcome hai nhánh (§3.1, replay). Đây là ước lượng Q(h,a') − Q(h,a) sạch hiếm có. L_cf chỉ giữ a' làm nhãn dương; a_τ và hiệu outcome bị bỏ (không preference/advantage).
- log π(a'|h,e) − log π(a'|h) là độ lớn can thiệp của e, tính được ngay; không dùng để lọc cặp mà e không có tác dụng hoặc đặt trọng số.
- Cây (d = 3, BFS) cho tỉ lệ thành công theo nút, tức độ khó và độ đúng của τ do model tự chỉ ra. Không kiểm định τ có đúng là bước gây lỗi.

---

## 8. Agents Are Not Always Faithful Self-Evolvers (unfaithful.txt)

1. **Mới?** Câu hỏi (faithfulness với experience) tương đối mới; tác giả tự nhận "first systematic". Công cụ can thiệp nhân quả kế thừa từ faithfulness của CoT/ICL (§6).
2. **Cách cũ:** các framework (ExpeL, Dynamic Cheatsheet, ReasoningBank, G-Memory) chỉ báo cáo success rate tổng.
3. **Hạn chế:** không biết lợi ích có đến từ **nội dung** experience hay không (§1).
4. **Core insight:** bất đối xứng: agent phụ thuộc raw trajectory nhưng gần như bỏ qua nội dung condensed experience, kể cả khi chỉ có condensed.
5. **Kỹ thuật mới:** bộ can thiệp Empty/Shuffle/Irrelevant (raw), Empty/Corrupt/Irrelevant/Filler (condensed) (§3.2–3.3).
6. **Kế thừa:** 4 framework, Integrated Gradients (§5.2), kiểu can thiệp từ nghiên cứu CoT.
7. **Vì sao:** nếu nội dung có vai trò nhân quả thì phá nội dung phải đổi hành vi.
8. **Kết quả chính** (đọc từ hình): ExpeL/GPT-4o ALFWorld 75: bỏ raw → 0, raw irrelevant → 33.6; condensed corrupt 76.9, filler 75.4 (Fig. 2). ReasoningBank Shopping 59.4: bỏ condensed 56.7, **filler 63.6** (Fig. 4). G-Memory ALFWorld 72.4: raw 50.0–66.4, condensed 70.9–73.9 (Fig. 5).
9. **Ablation cô lập:** bản thân can thiệp là phép cô lập; condensed-only (§4.2) loại giả thuyết "raw lấn át". Không có thí nghiệm **sửa** (vd. làm condensed cụ thể hơn rồi đo lại).
10. **Tổng quát/chi phí:** 4 framework, 13 backbone (theo abstract; §3.1 ghi "10 LLMs"), 9 môi trường. Chi phí: không nêu.
11. **Limitations:** tôi không thấy mục limitations riêng. **[suy luận]**
   - Định nghĩa là "behavioral change" (§1) nhưng đo bằng **success rate gộp**. Lật 10 task lên và 10 task xuống sẽ trông như "không nhạy". Kết luận "bỏ qua" vì thế yếu hơn dữ liệu cho phép.
   - Fig. 4: panel CMS và Reddit có **5 cột can thiệp giống hệt nhau** (47.8, 65.9, 60.4, 59.3, 65.9) dù baseline khác (60.4 vs 49.1). Nhiều khả năng lỗi vẽ/chép; không nên trích số hai panel này khi chưa hỏi tác giả.
   - Condensed ở đây là insight **giữa các task**, prompt không train. Không suy ra cho memory **trong task** hoặc policy đã train.
   - IG chỉ là xấp xỉ bằng chuẩn gradient embedding, tính ở turn cuối (App. D.7).

**Loại:** scientific insight, empirical, problem.

**Tín hiệu bị bỏ phí**
- Mỗi task chạy dưới ~10 điều kiện, tức **outcome ghép cặp theo task**. Table 1 chỉ phân tích chiều "đúng khi không có, sai khi có" (tỉ lệ loại lỗi), không báo chiều ngược lại hay số lượng tuyệt đối. Ma trận task × điều kiện cho uplift theo task và kiểm định McNemar.
- Trajectory đầy đủ có sẵn nhưng không đo bước đầu tiên action lệch khỏi bản gốc.
- Ở model open-weight có logit: KL giữa π(·|có E) và π(·|E bị phá) tại từng bước là thước đo faithfulness trực tiếp hơn success rate; không báo cáo.

---

## Quan sát chéo

1. **Không bài nào đo hiệu ứng biên của memory lên hành động rồi dùng nó để học.** MemRL dùng success thô (Eq. 4), MMPO dùng độ tự tin (Eq. 6), ACON dùng một ô của bảng ghép cặp (Alg. 1 dòng 18), JitRL dùng điểm LLM. Bài unfaithful cho thấy vì sao thiếu sót này nguy hiểm: có memory block và dùng nội dung memory là hai việc khác nhau.
2. **Mâu thuẫn bề mặt về condensed memory.** Unfaithful: phá nội dung hầu như không sao. hist2state: bỏ state block sau train mất 15.6pp. JitRL: cùng memory, đưa vào logit tốt hơn đưa vào prompt 3–4pp. Giả thuyết hoà giải (chưa kiểm chứng): nội dung chỉ được dùng khi policy được **train** để dùng, hoặc khi nó cụ thể theo trạng thái, hoặc khi đi vòng qua bước đọc.
3. **Tương quan với success bị dùng làm bằng chứng giá trị.** MMPO |r| = 0.68, MemRL r = 0.861. MMPO tự phản ví dụ: probe có |r| = 0.54 vẫn làm giảm accuracy (Table 4).
4. **Cặp cùng trạng thái là tài nguyên bị bỏ nhiều nhất:** CD (a, a' cùng h_τ), ACON (H, H' cùng task), MMPO (16 memory cùng chuỗi chunk), hist2state (m_t trùng khớp giữa K rollout).
5. **Ablation của cơ chế lõi thường yếu hơn kết quả chính:** ACON contrastive 0.6pp (1/168 task); MEM1 không có đối chứng RL full-context cùng task; CD thiếu đối chứng rẽ nhánh không reflection. Hầu hết không có seed train/CI.
6. **Bất định bị xoá trước khi ra quyết định:** JitRL chia max|A| (Eq. 25), MemRL z-score Q không kèm số lần (Eq. 7), JitRL gộp certainty vào điểm.

## Phạm vi chưa đọc
- Danh mục tham khảo của cả 8 bài (chỉ lướt), checklist NeurIPS của cfdistill.
- acon: phần lớn App. D (ví dụ định tính, toàn văn prompt); Table 8–12 chỉ thấy caption/mô tả, không đọc số.
- memrl: phần còn lại của chứng minh A.3–A.4, phần lớn App. H case study, App. I prompt, App. D chi tiết baseline.
- jitrl: phần cuối prompt App. G (Jericho). cfdistill: App. A–B và phần cuối App. E. mem1: phần giữa prompt WebShop.
- unfaithful: App. A–B, Table 4–7 và số liệu Fig. 8+ trong D.3–D.8 (chỉ đọc lời mô tả).
- Hình: chỉ xem ảnh trang 4–5 của unfaithful; các hình khác chỉ dựa vào text trích xuất, nên số từ đồ thị MemRL (Fig. 4–8), MMPO (Fig. 3, 5) và hist2state (Fig. 3) cần đối chiếu PDF trước khi trích.
- Không kiểm tra code, OpenReview hay novelty so với công trình khác.
