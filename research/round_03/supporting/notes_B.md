# Notes B — 9 paper credit assignment / hindsight / value cho LLM agents

**Phạm vi đọc.** Đọc bản text (và `pdftotext -layout` cho một số bảng) của phần method, thí nghiệm chính, ablation, limitations và các phụ lục về hyperparameter/chi phí. **Không đọc**: chứng minh chi tiết (HiPER App. A, HPO App. D, HSL App. D–E, TACA App. F chỉ đọc lướt F.7), prompt đầy đủ, phần lớn case study, NeurIPS checklist, và số liệu nằm trong hình không trích được (GiGPO Fig. 4, HSL Fig. 3–4 chỉ đọc được nhãn số, HPO Fig. 5/7). Không chạy lại code. Venue do người giao việc xác minh; riêng `memr2.txt` in chữ "Preprint", arXiv 2605.21768v1 (bản text này không tự chứng minh venue).
**Quy ước.** "suy luận" = suy ra từ method, tác giả KHÔNG nêu. "≠" = điểm không nhất quán tôi thấy trong chính văn bản.

---

## 1. GiGPO — Group-in-Group Policy Optimization (NeurIPS 2025)

1. **Bài toán mới?** Không. Credit assignment nhiều bước với reward thưa là bài toán cũ; mới ở ràng buộc "critic-free, không thêm rollout" (Sec. 1).
2. **Cách cũ.** GRPO/RLOO cho cả trajectory một advantage (Eq. 1, 3); PPO dùng critic; ArCHer/AgentQ dùng value net/MCTS; per-state rollout (Fig. 1 giữa).
3. **Hạn chế cụ thể.** GRPO xoá khác biệt giữa các bước; per-state rollout quá đắt và khó chấm action chưa thực thi (Sec. 4).
4. **Core insight.** Các rollout cùng task, cùng s1 tự nhiên đi qua lại cùng một state, nên có sẵn nhóm so sánh ở mức bước mà không cần rollout thêm.
5. **Phần mới thật.** Anchor state grouping (Eq. 4, 6) + step relative advantage trên discounted return (Eq. 5, 7), cộng tuyến tính A = A^E + ω·A^S (Eq. 8).
6. **Kế thừa.** GRPO/RLOO, PPO clip + KL (Eq. 9), discounted return, veRL.
7. **Vì sao chạy.** So các action tại cùng state loại được phương sai do phần prefix; γ=0.95 khiến action đi vòng có return thấp hơn (Fig. 3). >65% state thuộc nhóm có size >1 (Sec. 5.5).
8. **Lợi ích.** So với GRPO (bản w/o std): ALFWorld 72.8→86.1 (1.5B), 77.6→90.2 (7B); WebShop succ. 56.8→67.4 và 66.1→75.2 (Table 1). Search QA avg 42.1 (3B), 47.2 (7B) so với StepSearch/ZeroSearch/Search-R1 (Table 2).
9. **Ablation lõi.** Fig. 4 (1.5B): bỏ A^S hoặc A^E đều giảm rõ; text không cho số, chỉ có hình. Không có ablation riêng cho "grouping theo state" so với "chỉ thêm discount theo bước" (suy luận).
10. **Tổng quát/chi phí.** 3 cỡ Qwen2.5; 2 env + 7 QA set. 2–8×H100, 150–200 iteration. Phần thêm: 0.01s + 0.53s trên 362.83s/iter. ≠ Paper ghi "<0.002%", nhưng 0.54/362.83 ≈ 0.15%.
11. **Hạn chế.** Tác giả nêu: phụ thuộc state matching; không có state lặp thì về GRPO. *Suy luận:* (a) "cùng state" được khớp bằng observation, còn policy thấy cả lịch sử (history length 2, hoặc full ở QA), nên hai lần gặp không cùng phân phối tương lai; (b) nhiều lần gặp trong cùng một trajectory không độc lập, thứ hạng giữa chúng do γ quyết định; (c) càng gần hội tụ, nhóm có size 6–8 và hành vi giống nhau, nên A^S ít thông tin; (d) nhóm size 2 và size 50 được tin như nhau.

**Đóng góp:** methodological (chính), empirical, artifact verl-agent.

**Tín hiệu bị bỏ phí.**
- Trung bình nhóm trong Eq. 7 chính là ước lượng Monte Carlo của V(s̃). Nó chỉ dùng để trừ rồi bỏ. Không có V(s')−V(s) giữa các anchor kề nhau dù mọi cạnh s→a→s' đã có trong rollout (Alg. 1 dòng 12–13).
- |G_S(s̃)| (độ bất định) được đo ở Fig. 5 nhưng không vào trọng số Eq. 7–8; nhóm size 1 (tới gần 35%) cho A^S = 0, không phân biệt được với "action trung bình".
- Nhóm bị dựng lại rồi vứt sau mỗi iteration: không tích luỹ thống kê state–action giữa các iteration hoặc giữa các task.

---

## 2. HiPER — Hierarchical RL with Explicit Credit Assignment (ICML 2026)

1. **Mới?** Không; HRL/options cũ. Mới là áp dụng cho subgoal ngôn ngữ mở trong một LLM.
2. **Cách cũ.** Options/Option-Critic/h-DQN với tập option cố định; LLM agent RL phẳng: PPO, GRPO, GiGPO (Sec. 2).
3. **Hạn chế.** Phẳng: tín hiệu phải lan qua toàn horizon, dễ lạc subgoal (Fig. 2), yếu ở Pick2/Look. Option-critic: hai mức học song song, không ghép nối (Sec. 4.3).
4. **Core insight.** Trajectory thành công có phân cấp ngầm; nên làm nó tường minh và cho estimator khớp với cấu trúc đó.
5. **Phần mới thật.** HAE: low-level GAE trong segment, bước cuối bootstrap vào V^high tại biên (Eq. 6–7); high-level GAE theo macro-step (Eq. 8); switching advantage (q−β)(V^high−V^low) (Eq. 9–10).
6. **Kế thừa.** Options/semi-MDP, GAE, PPO, ReAct, critic hai head.
7. **Vì sao chạy.** Rút ngắn horizon hiệu dụng ở mức cao; Thm 4.3 (informal): Var(A^HAE) ≤ Var(A^flat) dưới giả định value chính xác và λ=1.
8. **Lợi ích.** ALFWorld 95.3 vs GiGPO 86.7 (1.5B), 97.4 vs 90.8 (7B); WebShop 71.4 vs 67.4, 83.3 vs 75.2 (Table 1). Đạt ~80% sau ~50 bước so với ~140 của PPO/GRPO (Sec. 5.3).
9. **Ablation lõi.** Table 2 (1.5B, ALFWorld, cùng prompt Plan-Execute): PPO 81.3, GRPO 69.8, GiGPO 91.1, HiPER 95.3. Phần do HAE là +4.2 so với GiGPO+PE; riêng prompt đã cho PPO +13.1. Không có ablation từng thành phần (bỏ switching advantage, bỏ bootstrap chéo).
10. **Tổng quát/chi phí.** 2 model Qwen2.5, 2 benchmark, 3 seed. Bộ nhớ +0.8% so với PPO nhưng vẫn cần critic. Critic nhỏ: 1.5B/0.5B rớt còn 87.5; 7B/1.5B còn 96.1 (Table 3).
11. **Hạn chế.** Không có mục limitations. *Suy luận:* (a) **phụ thuộc KEEP penalty**: c_KEEP=0 chỉ đạt 76.6 (Table 4), THẤP hơn PPO+PE 81.3 và GiGPO+PE 91.1, vậy lợi ích HAE không đứng riêng được; (b) V^high chỉ được huấn luyện tại biên segment (Eq. 12) nhưng Eq. 9 gọi nó ở MỌI bước, kể cả bước KEEP — ngoài support; (c) lợi thế switching thuần critic, không có return thật; (d) λ=0.95 trong thực nghiệm, còn unbiased cần λ=1 và critic hoàn hảo; (e) subgoal không được kiểm chứng là đã đạt hay chưa.

**Đóng góp:** methodological (chính), theoretical (vừa), empirical.

**Tín hiệu bị bỏ phí.**
- δ^switch = V^high(s)−V^low(s,o) (Eq. 9) là máy phát hiện "subgoal đã lỗi thời" ở từng bước, nhưng chỉ dùng cập nhật policy; khi inference bị bỏ hoàn toàn.
- δ^high_k (Eq. 8) chấm từng subgoal bằng văn bản, nhưng không lưu/so sánh các subgoal khác nhau tại cùng loại state, không tái dùng giữa task.
- Dùng 128 env độc lập (App. C.1), nên không có cặp rollout cùng task để kiểm định critic. Độ chính xác của critic không được báo cáo.

---

## 3. PiCA — Pivot-Based Credit Assignment for Search Agentic RL (NeurIPS 2026)

1. **Mới?** Không; step reward cho search agent đã có (StepSearch, TIPS, IGPO).
2. **Cách cũ.** Outcome-only (Search-R1); step reward cục bộ (StepSearch); information/answer-likelihood gain bằng cách nối đáp án vàng (TIPS).
3. **Hạn chế.** Reward thưa; credit cô lập từng bước; distribution shift do ghép ground truth vào chuỗi (Sec. 1).
4. **Core insight.** Xác suất thành công tăng theo tích luỹ "pivot step" (sub-query/sub-answer vàng); thưởng theo độ tăng tương đối của xác suất đó.
5. **Phần mới thật.** Reward model f(t)=P(l=1|s_t,a_t) học bằng loss kép: L_gold trên pivot (Eq. 8) + L_final trên outcome (Eq. 9); reward = log f(t)−log f(t−1) (Eq. 7).
6. **Kế thừa.** PBRS, PPO+GAE, PRM kiểu outcome, dữ liệu StepSearch/MuSiQue, nhãn từ DeepSeek-V3.
7. **Vì sao chạy.** Tín hiệu dày, phụ thuộc lịch sử, gắn với outcome; reward pivot ~0.8 vs non-pivot ~0.45 (Fig. 5).
8. **Lợi ích.** EM avg 0.396 vs TIPS 0.336 (3B); 0.426 vs 0.417 (7B) (Table 1). ≠ 7B: abstract ghi +4.4%, phần contributions ghi +2.2% (0.426/0.417 = +2.2%). 3B "15.2%" không khớp baseline avg nào trong Table 1 (so với TIPS là ~17.9%). Không thắng mọi ô: NQ-3B và 2Wiki-7B thua TIPS; Webwalker 13.97 < Search-R1 13.99, HLE 6.46 < IGPO 7.02 (Table 5).
9. **Ablation lõi.** Chỉ bằng đường cong (Fig. 3–4): F1; F1+penalty (sụp sau step 100); F1+penalty+PiCA. **Không có** ablation tách L_gold khỏi L_final, hay log-ratio khỏi reward khác. Table 3 so với PPO: +6.6% đến +34.0% EM.
10. **Tổng quát/chi phí.** 4 policy (Qwen2.5-3B/7B, Qwen3-4B, Llama3.1-8B), 7 QA + 3 web benchmark. Phải huấn luyện reward model 3B trên ~60k trajectory có nhãn; 8×A800, 190 step.
11. **Hạn chế.** Tác giả nêu: chưa thử model lớn; cần giám sát ngoài. *Suy luận:* (a) **telescoping**: với γ=λ=1 (Sec. 5.1), tổng reward từ bước t bằng log f(T)−log f(t−1); −log f(t−1) chỉ phụ thuộc state nên đóng vai baseline. Nếu không có normalize/penalty, PiCA ≈ PPO + một bonus outcome học được + baseline tốt hơn, chứ không thêm credit riêng cho action; (b) f(T) khác 0 nên không thoả điều kiện terminal của PBRS, và step penalty (Eq. 11) cũng phá tính bất biến policy; (c) log g(t) trong Eq. 8 không xác định khi g≤0, text không nói cách xử lý; (d) f học trên trajectory DeepSeek-V3, giá trị là của policy khác; (e) PPO với 10 lượt (Table 6, trung bình 7 set ≈0.429) đã ngang PiCA 4 lượt (0.426): tăng ngân sách lượt là đối thủ mạnh; (f) baseline PPO không nhất quán: MT-PPO 7B 0.295 ở Table 1, còn Table 3 hàm ý ≈0.380.

**Đóng góp:** methodological (chính), empirical. Lý thuyết chủ yếu mượn từ PBRS.

**Tín hiệu bị bỏ phí.**
- f(t) là xác suất thành công online có thể dùng để dừng, quay lui hoặc phân bổ lượt search khi inference; paper chỉ dùng trong training. Calibration của f không được báo cáo (Table 4 chỉ đo pivot accuracy 0.916, precision 0.836, recall 0.872).
- Reward model bị đóng băng (Fig. 1) trong khi mỗi batch PPO sinh cặp (trajectory, outcome) on-policy miễn phí, đúng loại nhãn của Eq. 9, nhưng không dùng để hiệu chỉnh lại.
- 5 trajectory cho mỗi câu hỏi khi tạo dữ liệu (App. data generation) chỉ thành nhãn độc lập, không dùng làm cặp so sánh.

---

## 4. TACA — When Credit Turns Against Tools (NeurIPS 2026)

1. **Mới?** Hiện tượng suy thoái đã được báo cáo nhiều nơi (Sec. 3.1); cái mới là *cơ chế giải thích* của nó.
2. **Cách cũ.** Lọc void turn (SimpleTIR), kiểm soát off-policy variance, credit cục bộ (GiGPO).
3. **Hạn chế.** MT-GRPO gán cùng advantage cho call chạy đúng và phần suy luận sai về sau; tool token có thể bị credit âm tổng thể.
4. **Core insight.** Dấu của credit tool gộp chỉ phụ thuộc chênh lệch số tool token/turn giữa trajectory đúng và sai: C_tool ∝ m̄⁺−m̄⁻ (Prop. 3.1, Eq. 3).
5. **Phần mới thật.** Prop. 3.1 + phân tích covariance theo độ dài (Eq. 5); Advantage Projection (Eq. 6); Decision Contrast có shrinkage (Eq. 7).
6. **Kế thừa.** MT-GRPO, token-mean loss, dual clip, replay/self-imitation (Eq. 8).
7. **Vì sao chạy.** Chặn việc trung bình tool token bị đẩy xuống, vẫn giữ chênh lệch A_i−A_j; replay giữ khả năng viết call.
8. **Lợi ích.** Avg 6 benchmark so MT-GRPO: 28.63→33.24 (1.5B), 39.90→43.51 (3B), 42.59→45.97 (7B), 13.61→15.17 (Llama-1B) (Table 1, 4). TACO 41.98→53.70; WebShop 56.8→67.2, chỉ +2.2 so với GiGPO 65.0 (Table 2).
9. **Ablation lõi.** Table 3 (1.5B): bỏ Projection −2.97, bỏ Contrast −2.66, bỏ Replay −3.03. Replay (ít mới nhất) đóng góp lớn nhất. Không có biến thể "chỉ Projection trên MT-GRPO", nên chuỗi nhân quả credit âm → suy thoái chưa được can thiệp trực tiếp.
10. **Tổng quát/chi phí.** 4 model, toán/code/WebShop; 4×A800. Không thấy bảng overhead. **Một seed huấn luyện (42)** (Table 7).
11. **Hạn chế.** Tác giả nêu: chưa đo biến thiên theo seed, chưa thử SWE dài; contrast cần đủ mẫu hai nhóm; replay phụ thuộc chất lượng call. *Suy luận:* (a) C_tool<0 là tổng hệ số, không phải hướng gradient của xác suất tool; (b) Projection cộng cùng b cho mọi tool token, nên call lỗi trong trajectory sai cũng được nâng; (c) T_x và N_x do policy tự chọn, có thể khác nhau ở phần suy luận trước quyết định; (d) phân tích Fig. 2–4 trên DAPO-Math 3B, còn main results train trên MATH.

**Đóng góp:** scientific insight (chính), methodological, theoretical nhẹ, empirical.

**Tín hiệu bị bỏ phí.**
- **Trạng thái thực thi từng call** (thành công/lỗi) được đo ở Fig. 2b, 5a–b, 7d và App. F.7 nhưng không xuất hiện trong Eq. 6–10. Tín hiệu bước miễn phí, xác minh được, dùng để chẩn đoán chứ không để gán credit.
- Buffer replay chỉ lọc theo đáp án cuối đúng (Sec. 4.3), nên có thể chứa call lỗi; call chạy đúng trong trajectory sai bị bỏ.
- U_x (Eq. 7) là ước lượng giá trị tool theo từng prompt nhưng bị bỏ sau mỗi batch.
- Cặp (call lỗi → retry thành công) trong cùng trajectory là cặp sửa lỗi tự nhiên, không được dùng.

---

## 5. HPO — From Outcomes to Actions: Hindsight Policy Optimization (ICML 2026)

1. **Mới?** Không; variance của MC policy gradient ở horizon dài.
2. **Cách cũ.** GRPO baseline cố định V̄(s0); PPO critic.
3. **Hạn chế.** Baseline s0 lệch V(s_t) ngày càng nhiều khi số turn tăng (Fig. 2, Thm 3.3); critic cần warm-up; so sánh từng điểm trong không gian ngôn ngữ không chia sẻ thống kê.
4. **Core insight.** MC policy gradient = so policy occupancy với hindsight occupancy theo tỉ số điểm (Lemma 4.2); thay KL bằng W1 trong không gian embedding thì các ý định gần nhau chia sẻ tín hiệu.
5. **Phần mới thật.** Dùng Kantorovich potential của W1(ρ_π, ρ^h_π) làm step advantage (Eq. 13–16).
6. **Kế thừa.** GRPO, dạng A^E+ωA^S (Eq. 17, cùng dạng GiGPO Eq. 8), optimal transport, encoder Qwen3-Embedding-0.6B.
7. **Vì sao chạy.** Potential 1-Lipschitz nên Var ≤ D²/4, trong khi tỉ số điểm có Var = χ² có thể rất lớn (Lemma 4.4).
8. **Lợi ích.** SearchQA avg 3B: HPO_off 39.2 vs GRPO 34.7, PPO 34.6; 7B: HPO_on 44.1/off 43.9 vs PPO 40.5, GRPO 39.5 (Table 1). TextCraft 3B 86 vs 81; 7B 93 vs PPO 89 (Table 2).
9. **Ablation lõi.** Fig. 5: chỉ dùng A^S vẫn học ổn, model cuối "only marginally worse" (không cho số); Fig. 7 quét ω. Không có ablation W1 vs k-NN/khoảng cách tới tập thành công đơn giản.
10. **Tổng quát/chi phí.** 2 cỡ Qwen2.5, 2 task; +2.03s/iter (~0.8%). HPO_off cần thêm 8 trajectory đúng mỗi query.
11. **Hạn chế.** Không có mục limitations riêng; tác giả thừa nhận có bias. *Suy luận:* (a) HPO_off được thêm dữ liệu thành công mà baseline không có; thiếu baseline SFT/replay với cùng dữ liệu; (b) App. A.2: chọn checkpoint tốt nhất theo kết quả TEST; (c) **không so với GiGPO** dù cùng dạng công thức; GiGPO báo 42.1/47.2 trên bộ QA này, cao hơn 39.2/43.9 (setup khác, không so trực tiếp được); (d) gần embedding ≠ gần hệ quả: hai query gần nghĩa có thể một đúng một sai; (e) credit là liên kết "giống trajectory thành công", không phải tác động nhân quả của action; (f) ablation encoder chỉ báo p-value của Kendall τ, không báo τ.

**Đóng góp:** theoretical + scientific insight (chính), methodological, empirical.

**Tín hiệu bị bỏ phí.**
- **Transport plan** (Eq. 1): coupling nói bước thất bại nào ứng với bước thành công nào. Chỉ giữ dual potential vô hướng; mất thông tin "đáng lẽ nên làm gì".
- Eq. 16 chuẩn hoá (f*−mean)/std nên xoá luôn độ lớn W1. Khi policy đã gần hindsight, nhiễu bị khuếch đại lên cùng thang với tín hiệu thật.
- Potential của các bước trong trajectory thất bại nhưng giống trajectory thành công không được dùng để tìm điểm rẽ hỏng.

---

## 6. HSL — Spinning Straw into Gold (ICLR 2026)

1. **Mới?** Không; hindsight relabeling từ HER (2017). Mới ở setting LLM agent, POMDP, goal ngôn ngữ.
2. **Cách cũ.** SFT demo, ETO/DPO, SelfImit; HER/GCSL relabel goal cuối của trajectory thất bại; BAGEL relabel offline bằng model cố định.
3. **Hạn chế.** Demo đắt; RL cần trajectory return cao; HER cần state đầy đủ; BAGEL một goal/trajectory và không cập nhật theo agent (Sec. 2).
4. **Core insight.** Nhận ra goal đã đạt khi nhìn lại dễ hơn thực hiện goal đó.
5. **Phần mới thật.** Relabel MỌI goal đạt được dọc trajectory, liên tục on-policy; irrelevant-action masking (Eq. 3) + reweighting w=(n/T)^α·n (Sec. 3.4).
6. **Kế thừa.** HER/GCSL, SFT, ETO; relabeler Llama-3.3-70B.
7. **Vì sao chạy.** Thm 1 (Eq. 2): bound giảm theo coverage κ và δ_E; reweighting nhắm κ, masking nhắm δ_E.
8. **Lợi ích.** ALFWorld unseen: SFT 78.36→97.76, DPO 82.84→94.78; WebShop SFT 63.81→66.97, DPO 69.54→70.52 (Table 1). 3 seed: unseen SFT+HSL 96.27±2.11 vs SFT 75.87±4.31; WebShop DPO+HSL 70.28 vs 69.27 (Table 2). Với 800 demo, DPO+HSL đạt 92.5 unseen, vượt DPO full 82.8.
9. **Ablation lõi.** Fig. 4 (ALFWorld): RelabelFailure (kiểu HER), UniWeight, NoMask đều kém bản đầy đủ; RelabelFailure không hưởng lợi khi thêm demo. Số chỉ có trong nhãn hình, không gán chắc được từng điểm.
10. **Tổng quát/chi phí.** 1 agent model (Llama-3.2-1B), 3 benchmark. Relabel tốn 62.03s/step so với 11.53s rollout và 24.03s tối ưu (App. F); 8×A100 <1 ngày.
11. **Hạn chế.** Tác giả nêu: phụ thuộc relabeler mạnh; relevance nhị phân; goal space định trước; cần demo gốc; phân phối goal lệch (put nhiều, examine <5%). *Suy luận:* (a) lợi ích có vẻ phụ thuộc vào goal space lồng nhau và liệt kê được; WebShop tăng ít (DPO +1.0 điểm); (b) goal hiếm không được sinh thêm — phương pháp nén khám phá chứ không tạo khám phá; (c) 10% nhãn sai (180/200 đúng) vào thẳng SFT, lỗi kiểu "đạt subtask nhưng gán thành task" (Fig. 7) có thể dạy dừng sớm.

**Đóng góp:** methodological (chính), theoretical (vừa), empirical.

**Tín hiệu bị bỏ phí.**
- Mỗi trajectory cho cặp (I gốc: thất bại, I′: thành công) trên CÙNG chuỗi action — cặp đối chứng về điều kiện hoá theo goal — nhưng chỉ dùng vế dương (Eq. 3).
- Action z_t=0 bị mask (Eq. 3) thay vì làm negative; nhiễu loạn này chính là phần agent hay sai.
- Phần prefix của trajectory thất bại gần đạt I (khoảng cách tới goal gốc) không được chấm; trajectory K=0 bị loại hẳn (Sec. 3.3).
- Không dùng độ tin cậy của relabeler, dù accuracy theo loại goal đo được (Fig. 6).

---

## 7. RLVMR — Verifiable Meta-Reasoning Rewards (venue do người giao xác minh)

1. **Mới?** Một phần: đặt tên và đo "inefficient exploration" (Sec. 2); về bản chất là reward shaping cho hành vi lặp.
2. **Cách cũ.** SFT, ETO, GRPO outcome-only, GiGPO.
3. **Hạn chế.** SFT giòn (7B: 63.3 L0 → 37.5 L2); GRPO tổng quát hơn nhưng lặp nhiều (7B L2: 31.2% repetitive) (Fig. 3).
4. **Core insight.** Hành vi siêu nhận thức gắn tag thì kiểm được bằng luật rẻ, nên thưởng được từng bước.
5. **Phần mới thật.** Bộ tag planning/explore/reflection/monitor + reward luật (Sec. 3.4.1); chuẩn hoá advantage trong nhóm cùng tag (Eq. 3), trộn α=0.5 (Eq. 4).
6. **Kế thừa.** ReAct, GRPO/PPO clip, cold-start SFT với nhãn từ GPT-4.
7. **Vì sao chạy.** Phạt gián tiếp việc thăm lại, thưởng việc sửa sau chuỗi lỗi; giảm vòng lặp.
8. **Lợi ích.** ALFWorld L2: 7B 83.6 vs GiGPO 67.2, GRPO 52.3; 1.5B 56.3 vs 48.0 (Table 1). ScienceWorld L2: 7B 32.2 vs ETO 28.1; 1.5B 26.5 vs ETO 15.6. Repetitive 7B L0 21.5→2.3.
9. **Ablation lõi.** Table 3 (1.5B, L2, ALFWorld/ScienceWorld): full 56.3/26.5; bỏ A^MR 45.3/20.3; bỏ outcome 12.5/7.8; bỏ cold-start 40.6/18.8.
10. **Tổng quát/chi phí.** 2 cỡ Qwen, 2 env text. 200 trajectory annotate bằng model mạnh; 100 epoch RL (baseline 150). Không thấy std/seed trong phần đã đọc.
11. **Hạn chế.** Không có mục limitations. *Suy luận:* (a) **confound cold-start**: các baseline RL trong Table 1 không có cold-start; bỏ CS thì RLVMR 40.6 < GiGPO 48.0 trên ALFWorld L2. GRPO+CS (45.3) so với GRPO (29.7) là +15.6, lớn hơn +11.0 của reward mới. Câu "directly attributed to" reward (Sec. 4.1) không đứng vững; (b) planning reward = trajectory thành công, tức lặp lại outcome; (c) tag do model tự khai, reward phụ thuộc tag nên có thể hack bằng cách chọn tag; (d) luật "object/location mới" gắn với env dạng ALFWorld; (e) phạt quay lại có thể hại task cần quay lại thật.

**Đóng góp:** problem (vừa), methodological (chính), empirical.

**Tín hiệu bị bỏ phí.**
- μ_tag trong Eq. 3 bị trừ đi, nên không có tín hiệu nào cho biết *khi nào* nên plan/explore/reflect. Đây đúng là câu hỏi của metacognition mà paper nêu.
- <monitor> không có reward nào được định nghĩa (Sec. 3.4.1).
- Cặp "chuỗi lỗi → reflection → action sửa" được phát hiện bằng luật nhưng chỉ quy về bit 0/1; nội dung sửa không được lưu hay đối chiếu.

---

## 8. Memory-R2 — LoGo-GRPO (text ghi "Preprint"; venue do người giao xác minh)

1. **Mới?** Tương đối: chỉ rõ rollout memory phân kỳ làm so sánh nhóm GRPO không công bằng. RL cho memory đã có (Memory-R1, Mem-α).
2. **Cách cũ.** Heuristic/prompt (Mem0, A-MEM); RL outcome-level (Memory-R1).
3. **Hạn chế.** Sau session đầu, các rollout có M_t khác nhau nhưng vẫn chuẩn hoá chung (Sec. 3.3).
4. **Core insight.** Reroll cục bộ từ cùng memory state cho so sánh công bằng; nhánh global giữ mục tiêu dài hạn.
5. **Phần mới thật.** LoGo-GRPO: reward theo session qua vị trí bằng chứng (Eq. 11) + local rerollout từ anchor M_{t−1} (Eq. 13–15).
6. **Kế thừa.** GRPO, dual clip, curriculum, multi-role shared policy; ý tưởng rollout cùng state giống VinePPO/GiGPO Fig. 1 giữa (suy luận).
7. **Vì sao chạy.** Cùng điểm xuất phát nên advantage local không lẫn với lỗi từ session trước.
8. **Lợi ích.** LoCoMo overall F1 50.60 vs Memory-R1 43.14; B1 44.01 vs 36.44; J 80.99 (Table 1). Bản OSS J 87.10.
9. **Ablation lõi.** Table 2: LoGo→GRPO F1 49.67→46.62 (−3.05), M-Fail 6.72→10.20. Các phần "phụ" lớn hơn nhiều: bỏ curriculum −25.55, single agent −10.53, bỏ length norm −6.14. Text không nói GRPO có được bù cùng ngân sách rollout.
10. **Tổng quát/chi phí.** 3B/7B, 4 OOD benchmark, nhiều answer agent, 3 seed. Train trên 2 hội thoại (328 QA). 16 global rollout, tỉ lệ local 0.5, N_local=4 (App. A); không báo chi phí training.
11. **Hạn chế.** Tác giả nêu: chỉ hội thoại text. *Suy luận:* (a) **credit mồ côi cho xoá/ghi đè**: Eq. 11 gán QA(M_T,Q_t) cho session t. Nếu session t'>t xoá fact của t, session t bị phạt, còn t' chỉ nhận r_{t'} và penalty kích thước — thậm chí được lợi vì memory nhỏ hơn; (b) nhánh local cũng chỉ chấm Q_t (Eq. 14), nên không thấy hại lên Q_{<t}, và dừng ngay sau t nên không thấy tác động về sau; (c) cần nhãn vị trí bằng chứng, khó có ngoài LoCoMo; (d) hai loại advantage chuẩn hoá riêng rồi trộn, không có căn cứ về thang.

**Đóng góp:** problem + scientific insight (chính), methodological, empirical.

**Tín hiệu bị bỏ phí.**
- **Retention gap** QA(M_t,Q_t)−QA(M_T,Q_t): vế đầu chỉ cần chấm M_t đã cache, vế sau có ở Eq. 11. Hiệu này đo trực tiếp mức các session sau làm hỏng fact của t và chỉ ra ai phá, nhưng không được tính.
- Bất đồng dấu giữa Â^G và Â^L ở cùng session là dấu hiệu tác động dài hạn trái với cục bộ; bị trộn vào loss (Eq. 17).
- M-Fail (thiếu bằng chứng nào trong memory) chỉ dùng để chẩn đoán, dù dùng cùng nhãn vị trí bằng chứng với reward.

---

## 9. CITA — Choosing Before Acting: Comparative Value Estimation (NeurIPS 2026)

1. **Mới?** Không; value/PRM cho tool agent đã có (AgentPRM, IPR). Đóng khung "so sánh trước khi thực thi" là phần mới vừa phải.
2. **Cách cũ.** Prompt/search (ToolChain*), step-reward RL (StepTool, IPR, AgentPRM), world model (WebDreamer, WKM, DyMo).
3. **Hạn chế.** Log chỉ có action đã chọn; rollout-based value đắt và nhiễu. Pilot: 49% fork (39/80) model xếp hạng ngược với success thực nghiệm; 95% thất bại không cứu được sau lùi 1 bước, 76% sau 4 bước (Fig. 1).
4. **Core insight.** Giá trị chỉ có nghĩa khi so với lựa chọn khác tại cùng context; dạy trực tiếp *hiệu* giá trị.
5. **Phần mới thật.** CIM học từ 3 nguồn cặp + L_gap (Eq. 8); Bayesian tool-graph sandbox (Eq. 3–4); dùng CIM vừa chọn action (Eq. 10–11) vừa làm reward (Eq. 12).
6. **Kế thừa.** GRPO, PRM, tool graph, LLM-as-judge.
7. **Vì sao chạy.** Cặp chung context triệt nhiễu chung; loại tool dẫn vào ngõ cụt trước khi gọi.
8. **Lợi ích.** TSR trung bình 49.70; WKM 36.41, WebDreamer 35.11 (Table 9); tác giả báo +7.55 Tool F1/+9.93 TSR so với baseline mạnh nhất (Sec. 4.2).
9. **Ablation lõi.** Table 3/6 (F1/TSR; full 60.47/49.70): bỏ L_gap 54.86/41.92; bỏ CIM guide 55.12/43.68; bỏ r_cmp 56.21/44.37; bỏ D_sandbox 51.78/38.64; bỏ D_obs 52.37/39.58; K=1 54.90/42.76.
10. **Tổng quát/chi phí.** 2 backbone, 3 benchmark. 4.84s/task vs SFT 3.10, WebDreamer 11.92 (Table 9), K=3. Chi phí offline chỉ mô tả định tính.
11. **Hạn chế.** Tác giả nêu: cần log và tool graph, chưa xử lý tool thay đổi. *Suy luận:* (a) **off-policy**: action thực thi là argmax của CIM trên K mẫu, không phải mẫu từ policy; không thấy hiệu chỉnh importance trong GRPO; (b) **winner's curse**: cùng CIM đóng băng vừa chọn action vừa chấm reward (w_cmp=0.6 > w_task=0.4), lỗi đánh giá cao được thưởng hai lần; (c) sandbox: kỳ vọng p_i ≈ g cho mọi tool và q_ij là tần suất cạnh (Eq. 3), nên nhãn chủ yếu mã hoá độ phổ biến + độ dài path, không phải chất lượng tool — vậy mà là nguồn đóng góp lớn nhất; (d) TSR do GPT-4o chấm, tính cả "partial" là thành công (Eq. 23), chạy trên tool simulator; (e) trên benchmark dài nhất (Toolathlon) CIM chỉ đúng hướng 61.5%, Pearson 0.31 (Table 2, 5).

**Đóng góp:** methodological (chính), scientific insight (pilot ranking reversal), empirical.

**Tín hiệu bị bỏ phí.**
- Mỗi bước có K=3 ứng viên với điểm V·c; hai ứng viên bị loại và khoảng cách điểm không được lưu làm dữ liệu so sánh hay loss cho policy (Eq. 11–12 chỉ dùng action được chọn).
- Confidence c_ϕ chỉ làm trọng số (Eq. 10, 12); không dùng để quyết định khi nào cần kiểm chứng bằng rollout thật.
- CIM đóng băng khi GRPO chạy (App. chi tiết huấn luyện), trong khi outcome on-policy của chính rollout do CIM dẫn dắt là dữ liệu hiệu chỉnh đúng phân phối.
- Dữ liệu Fig. 1b (khả năng cứu theo số bước lùi) là nhãn "điểm không thể quay lại" nhưng chỉ dùng làm động cơ.

---

## Quan sát chéo

1. **Phần tăng do "credit mới" thường nhỏ hơn phần do prompt/cold-start/curriculum.** HiPER: prompt cho PPO +13.1, HAE +4.2 so với GiGPO+PE; RLVMR: cold-start +15.6, reward +11.0; Memory-R2: LoGo 3.05 vs curriculum 25.55; TACA: replay (−3.03) ≥ projection (−2.97).
2. **Baseline cùng tên, số khác xa.** PPO 1.5B ALFWorld: 54.4 (GiGPO Table 1) vs 68.2 (HiPER Table 1), chênh 13.8, ngang mức gain mà các paper tuyên bố. PiCA tự mâu thuẫn về PPO (Table 1 vs 3).
3. **Mâu thuẫn "bỏ outcome".** HPO nói chỉ A^S là đủ (Fig. 5); RLVMR bỏ outcome sụp còn 12.5; GiGPO bỏ A^E giảm mạnh. Cách hoà giải (suy luận): A^S của HPO dựng từ tập thành công nên đã chứa outcome.
4. **Giả định chung chưa kiểm: value gắn với policy sinh dữ liệu.** PiCA và CITA đóng băng value model khi policy đổi; HPO_off dùng thành công của policy khởi tạo. PiCA chỉ kiểm nhãn pivot ở step 100 (acc 0.905), không kiểm calibration của f; CITA không báo cáo kiểm tra lại CIM sau GRPO.
5. **Credit đo tương quan, hiếm khi đo can thiệp.** Chỉ Memory-R2 (local rerollout) thực sự can thiệp tại cùng state. GiGPO so cùng state nhưng dữ liệu quan sát; HPO, PiCA, CITA dựa vào sự giống nhau hoặc value học được. Không paper nào dùng một ít rollout can thiệp để *kiểm định* credit của mình.
6. **Value ở mức bước bị bỏ khi inference.** HiPER δ^switch, PiCA f(t), GiGPO V(s̃) đều không dùng lúc test; chỉ CITA dùng.
7. **Độ bất định bị bỏ.** GiGPO |G_S|, HPO độ lớn W1, HSL accuracy theo goal đều đo được nhưng không vào trọng số. Ngoại lệ một phần: TACA shrinkage n/(n+η), CITA c_ϕ.
