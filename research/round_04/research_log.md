# Research log · vòng 4

**Tiêu chí mới của người dùng (26/12/2026):** bài toán đã có; thay vài bước logic quan trọng cũng tính là đóng góp nếu có cải tiến đo được. Dùng lại Codex.

## Lượt Codex 1 · giải độc lập
- Codex đọc 80 rollout của pilot vòng 3: 46/50 lần sai đi kèm việc mất đáp án, 23 lần mất ở bước 2. Đề xuất ghép quan hệ khi ghi memory.
- Claude kiểm: đếm khác cách nhưng cùng hướng (31/50 lần sai có fact đã ghi rồi bị ghi đè). Điểm yếu của đề xuất: đếm theo "slot"; theo ký tự thì phần tiết kiệm nhỏ hơn.

## v1 · Contract-before-evict
- Baseline "xoá cũ trước" là baseline rơm (0,00 ở mọi ngân sách chật). Thay bằng xoá trọn chuỗi ứng viên.
- **Tập chính 60 câu: KHÔNG ĐẠT, loại v1.** Linkable, B=180: contract − nocontract = −0,05 [−0,20; +0,10], cần ≥ +0,10. Unlinkable B=180: −0,18 [−0,28; −0,10].
- Đáp án còn trong memory: 1,00 so với 0,80, tức ghép giữ thông tin tốt hơn; reader 4B dùng sai nhãn `r1 > r2`.
- B=120 (không phải chỉ số chính): +0,28 [+0,17; +0,40]. Không dùng để cứu kết luận.
- Chấm exact match và chấm chuỗi con cho cùng số ở B=120 và B=180. Số đầy đủ: `supporting/pilot_contract/result60.txt`.

## Lượt Codex 2 · phản biện bản tích hợp → SỬA
| Phản biện | Claude kiểm | Xử lý |
|---|---|---|
| Nhãn 1 ký tự xoá lợi thế ở B=180 | Đúng ở 180 ký tự; ở 40% tổng fact vẫn 0,99 so với 0,51 | Mã ngắn cho mọi nhánh, ngân sách theo tỉ lệ |
| Reader sai do nhiều ứng viên | Một phần: giữ đủ ba ứng viên, viết thành câu thường thì 16/16 thay vì 12/16 | Diễn đạt thành câu cho mọi nhánh |
| Nút đã ghép về sau lại cần | Đúng: ghép mù kém baseline tới 0,24 | v2: chỉ ghép hai quan hệ kề nhau trong kế hoạch câu hỏi |
| Chấm bằng chuỗi con thay vì exact match | Đúng | v2 chấm exact match; v1 báo cáo cả hai cách |

## v2 · Ghép theo kế hoạch câu hỏi
- Mô phỏng trích hoàn hảo, seed mới: ngân sách 45%, 5 bước ngẫu nhiên 0,99 so với 0,62; ca nút dùng lại 1,00 so với 1,00 (ghép mù 0,18).
- Tập chính 40 câu với gemma3:4b: đạt cả bốn điều kiện khoá trước.

## Lượt Codex 3 → THU HẸP
- Lọc theo kế hoạch, không phải luật kề nhau, tạo ra lợi thế ở ca nút dùng lại (40/40 memory giống hệt). Claude đã tái hiện.
- Còn lợi thế trước baseline mạnh nhất khi bằng chứng đến ngược chiều. Quyết định và phép thử kế tiếp: `27_v2_decision.md`.

## MuSiQue và Claude làm agent
- Phép thử 100 câu: đang trích. Số tạm 47 câu: ghép 0,55, giữ + xoá fact lẻ 0,53.
- Codex lượt 4 đề xuất ghi câu trích, gán chủ thể muộn: pilot đang chạy, `supporting/late_bind/`.
- Claude làm agent 8 câu: 6/8 đúng so với gemma 2/8; đủ chuỗi 5/8 theo Codex lượt 5. `28_claude_as_agent.md`.

## Pilot ghi câu trích, gán chủ thể muộn — BỎ (theo tiêu chí khoá trước)
- 48 bước, 20 câu mới, gemma3:4b. Đúng: ghi ngay 0,08; câu trích 0,25; lưu câu nguyên văn không dùng LLM 0,35.
- Câu trích − ghi ngay: +0,17 [+0,06; +0,27] (đạt). Nhận nhầm đoạn nhiễu: +0,33 (giới hạn +0,07, trượt). Câu trích − nguyên văn: −0,10 [−0,26; +0,06] (cần ≥ +0,05, trượt).
- Giới hạn: gemma 4B; điểm F1 ≥ 0,5 có thể chấm sai vài đáp án dài. Chưa thử với model mạnh.

## Đối chiếu công trình gần (26/12/2026) · Codex lượt 6
- Vấn đề "bỏ bằng chứng vì chưa biết nó quan trọng" **không mới**: ReMemR1 2509.23040 (ICLR 2026) gọi là "premature pruning of latent evidence"; PGM 2611.39321 nêu cùng lập luận.
- MHM-LRU 2607.01523 (NeurIPS 2026) đo trên MemAgent: khâu ghi ổn định, khâu giữ mới là nút thắt (< 30% ở 896K token). Điều này đi ngược ưu tiên hướng C, vốn dựa trên một câu sai.
- Codex sửa hai chỗ: CLM có lưu ngoài và truy xuất lại; "gần 400B token" là chi phí trong bài LCLM, không phải điều kiện bắt buộc. Bản nháp: `supporting/codex_raw/L6_draft.md`.

## 20 phiên Claude con sạch · hướng C → BỎ (theo tiêu chí khoá trước) · Codex lượt 7
- Opus 5.5, 5 câu MuSiQue mới x 4 lượt, mỗi lượt một phiên mới, không cho các bước giải. 20/20 phiên thành công.
- CHƯA GHI trong nhóm đến sớm: 0/9 (thêm 1 cái nguồn không nêu quan hệ; tính bất lợi nhất là 1/10). MẤT: 0. Đúng 5/5. Claude và Codex chấm độc lập, khớp nhau.
- Memory trung bình 363 ký tự; 6/20 lần vượt 400 và bị cắt, nhưng không mất bằng chứng vàng.
- Lỗi MuSiQue: 49.2 (nơi mất của Martin) và 48.1 (nơi sinh của Arie) không có trong đoạn được gắn nhãn.
- Giới hạn chính: câu hỏi lộ quan hệ cần tìm, nên bằng chứng "đến sớm" vẫn dễ nhận ra; phiên con có thể dùng kiến thức sẵn (52.m3 đoán Mingus trước khi đọc tới). n = 5.
- Dữ liệu: `supporting/claude_sessions/`.

## Phân tích kiến trúc và đề xuất sửa (26/12/2026) · Codex lượt 8 (độc lập) và 9 (phản biện)
- File `29_architecture_analysis.md`, `30_modification_proposal.md`. Bài mới tìm ra: CoEM 2609.36935, MemReread 2605.10268, EMBER 2606.05894, LongAgent 2402.11550.
- CoEM đã làm trước ý "giữ câu trích, quyết định sau" (hướng B và C).
- Codex lượt 8 chọn MHM-LRU làm gốc (không được đưa CoEM, MemReread). Lượt 9, có đủ nguồn, phân xử chọn PARSER.
- Lượt 9 sửa: đối chất phải cho phép đáp án mới (ở F.2 bằng chứng đúng lại đi kèm answer sai); đối chứng cùng số lần gọi; ngưỡng bỏ tính trên tổng số câu; MHM 8 ngăn đạt 55,47 ở 896K.

- Codex lượt 10: thêm thiết kế 2×2 theo cỡ model; bỏ ý "trả mọi manh mối"; bác suy luận từ MemDuet T6 rằng cải tiến mất trên model mạnh (bản API đã đổi cơ chế và bỏ huấn luyện).

## Hướng A · kết quả cuối (26/12/2026) · Codex lượt 12
- 100 câu, tiêu chí khoá trước: EM ghép 0,25; giữ 0,35; chênh −0,10 [−0,20; −0,01] → KHÔNG ĐẠT.
- Lượt "đọc thẳng" không chạy được (Ollama kẹt khi đổi context), chỉ là tham chiếu.
- Codex: 55 câu cả hai còn đường suy luận, ghép thắng 1 thua 15, nên nghi do ký pháp. Phép thử bộ giải tất định (`musique/solver.py`): phủ 59 và 60/100, đích duy nhất và đúng 57 và 58. → Loại cơ chế ghép trước khi xoá. Không loại bài toán memory.
- Memory đủ 100%: EM vẫn 0,38. Dùng bằng chứng là một nút thắt riêng ở model 4B.

## Chỉ dẫn mới và chọn baseline · Codex lượt 11 (độc lập)
- Codex không xem kết luận của Claude, cũng chọn PARSER; nghi khâu đọc (Unknown làm mất mắt xích), Claude nghi khâu gom.
- E1 (oracle chèn mắt xích, MuSiQue 16K): HUỶ trước khi chạy tập chính. Codex lượt 12 chỉ ra nhánh B lập kế hoạch thay agent chính; nhãn MuSiQue cũng không đủ suy ra đáp án.
- Điểm PARSER không RL gần như phẳng theo độ dài (T7: HQA 14K 76,04, 896K 72,92), nên nghiên cứu lỗi ở 14K là hợp lệ. Chuyển sang E2 trên tập gốc eval_100.

## E2 · phản biện sớm · Codex lượt 13
- Lúc phản biện mới có 7/256 câu, chưa câu nào sai: chưa có kết luận về nơi hỏng.
- Phát hiện trong code gốc: "unknown" là stop word, cả phản hồi bị bỏ dù có câu trích đúng (`subagent_sp.py:49-55,72-74`). 5 phản hồi trong 7 câu, 4 câu trích khớp nguyên văn đoạn vàng. Chưa biết có đổi điểm cuối không; thêm nhánh S để đo.
- Bốn nhãn lỗi tự động không đủ suy ra nguyên nhân → thêm kiểm tay.

## Nhánh kiến trúc song song với E2 · Codex lượt 14 (độc lập), 15 và 16 (phản biện)
- Hai bên độc lập cùng chỉ ra: danh tính và phương án cạnh tranh của bằng chứng không được bảo toàn.
- Claude đề xuất CLB; Codex bác: Hình 9 của bài đã giữ hai ứng viên, chi phí sinh tăng theo số ứng viên, giả mã mất liên kết, DrKIT đi trước. Hạ ưu tiên.
- Đọc lỗi E2: 2wiki-10937, hai phim Wild Geese cùng chunk, agent chỉ báo phim sai (xác minh bằng code) → APR.
- Codex lượt 16 sửa: 12 câu trượt chứ không phải 13; rút "5/45" và "HotpotQA gần cạn dư địa"; hiện tượng 3/49 câu, làm sai 1.
- Chưa chạy phép thử nào của nhánh này; E2 không bị đổi protocol. Lưu ý: `e2.py` được thêm cờ KEEP (mặc định tắt) trước yêu cầu giữ nguyên; tiến trình E2 đang chạy đã nạp bản cũ nên không bị ảnh hưởng.

## Đào sâu sau APR · Codex lượt 17 (độc lập)
- Hai bản viết độc lập cùng đi tới "báo tín hiệu trước, chỉ mở chi tiết khi đáng". Claude ghi bản của mình trước khi đọc L17.
- Đo CPU: tên trùng với đoạn vàng 9/128 (14K), 14/128 (112K). Tín hiệu trùng tên trong chunk bật ở 9/83 câu E2, PARSER sai 1.
- 9/20 câu A sai là không ra đáp án; 49% lượt không mang bằng chứng mới. Trần của việc đổi cách đọc: 4/87, đo trước khi sửa lỗi unknown.
- Claude tự kiểm: phần lớn sức dự báo của "bế tắc" có thể do lệch độ dài; so theo mốc thì cùng chiều nhưng mẫu quá nhỏ.
- Khoá P5a, P5b trước khi có kết quả B1. E2, B1, P4 không đổi.

## Codex lượt 18 (phản biện tài liệu 32) · REVISE
- Tái lập số liệu; chỉ ra lệch độ dài rất mạnh, "lượt" thực ra là truy vấn, 4/87 không phải trần lợi ích. Claude chạy lại và nhận cả ba.
- Sửa thiết kế: chạy đủ bốn ô 2×2; đối chứng leo thang tại cùng tiền tố. P5 làm rõ trước khi B1 bắt đầu, ngưỡng không đổi.

## Chọn chiến lược đọc · Codex lượt 19 (độc lập), 20 (phản biện)
- Hai bản độc lập cùng xếp chọn chiến lược thích nghi (B) sau cùng; chưa có dữ liệu về tính bổ trợ.
- Oracle ngây thơ thổi phồng 3–22 điểm với các chiến lược giống hệt nhau. Ước lượng đã sửa: chốt mốc trên tập riêng.
- Codex bác "khâu bằng chứng ít dư địa": F sai, G đúng ở 8/100 câu [4–15%]. Claude nhận và sửa.
- 100 câu E2: HQA 72, 2Wiki 76 (bài gốc 76,04 và 84,38); 2Wiki đang lệch 8,4, chờ đủ 128 câu.
- Codex lượt 21: H0 đạt; P-1 bản 2 vòng tròn thông tin → bản 3 chỉ thêm thẻ nhận dạng, không loại ứng viên.
- Codex lượt 22 (gán nhãn mù 15 câu): chỉ còn 6/100 câu là lỗi hệ thống có nhãn được xác nhận; 3 nhãn 2Wiki không được đoạn vàng chứng minh; sửa micro.py trước khi chạy. Tài liệu 34.
- Codex lượt 23 (độc lập, parent method): giữ PARSER để thí nghiệm, hướng D qua C. Cổng từ vựng của Claude thua BM25, bỏ. Khoá P7 (112K). Tài liệu 35.

## Giá trị biên của lượt đọc · Codex lượt 24 (độc lập), 25 (phản biện bản tích hợp)
- Hai bản độc lập cùng bác công thức U/C: bổ trợ, bắc cầu, chi phí phụ thuộc trạng thái, thiếu đối chứng.
- ITER (2608.27912) đã định nghĩa lợi ích biên theo lịch sử → không còn là đóng góp.
- Phát lại: BM25 phần dư hơn BM25 đoạn +5,2 [2,9;7,7]; nhưng top-5 đoạn BM25 không reader phủ 96% đoạn vàng, reader đọc hết 89%. Reader chỉ thêm 3 đoạn trên 141 câu.
- Bất đồng L24/Claude về giá trị lịch sử: phân xử bằng phép so cùng ngân sách, nội dung đoạn hơn đếm +3,0 [0,7;5,5].
- Codex 25 tìm ra R5 trả tới 10 đoạn, bộ chấm dùng gold, kho độn phá hoà lệch: đã sửa trước khi P8 chạy. P8 xếp sau P7.

## Kiểm toán mã · Codex lượt 26 (độc lập), 27, 28 (kiểm lại bản sửa)
- Báo cáo: `round_04/IMPLEMENTATION_AUDIT.md`. E2 tái tạo giống hệt từ cache; parse, lọc và điểm khớp mã gốc PARSER.
- Codex tìm lỗi CRITICAL ở P7 bổ sung (kho 607 thay vì 19.200 đoạn) mà test của Claude bỏ sót. Sửa trước khi chạy, không kết quả nào bị nhiễm.
- Kết luận BM25 95% so với reader 88–89% đứng vững qua ba cách gán và phép tính riêng của Codex.

## Độ nhạy cấu hình và P9 · Codex lượt 29–32
- Phát hiện: Ollama tự đặt presence_penalty 1,5 cho qwen3.5:4b; có tác dụng ở temperature 0. Ảnh hưởng mọi thí nghiệm từ E2. Không đổi giữa hàng đợi; đo bằng `supporting/sensitivity/` (24 câu, 4 cấu hình, 3 seed).
- Codex 29, 30: chốt 116 câu của P8 giờ chặn được nguồn thiếu, ID trùng, kể cả chạy -O.
- Tín hiệu khoảng cách điểm báo tra hụt AUC 0,80, nhưng lấy thêm đoạn BM25 rẻ hơn gọi reader ~5 lần với độ vớt gần bằng.
- NoLiMa: BM25 top-5 trúng 0%. P9 so mở rộng từ khoá với đọc. Codex 31 tìm ra rò nhãn (đoạn vàng dài hơn) và chấm dễ dãi; Codex 32 tìm lỗi dấu bằng 0. Đã sửa trước khi chạy.

## Cấu hình thực tế và phục hồi khi hụt · Codex lượt 33, 34 (độc lập), 35, 36 (phản biện)
- Backend: num_ctx chỉ là gợi ý và stop bị bỏ qua trên runner MLX; penalty tính trên 64 token gần nhất gồm cả prompt. Không prompt nào bị cắt. IMPLEMENTATION_AUDIT mục 9, `supporting/runtime_manifests/`.
- Ô c2 của độ nhạy vẫn có top_k 20/top_p 0,95; thêm cP trong X1 (`supporting/cfgx/`).
- Đọc Self-Route, Adaptive-k (kèm mã), CRAG, Adaptive-RAG, Doctor-RAG, Skill-RAG (kèm mã), D2R-RAG, VOI, Trace Triage, Pandora, tra cứu tài chính, RouteabilityBench. Tài liệu 37.
- Doctor-RAG nhận đáp án đúng lúc suy luận; D2R-RAG không hơn cách cố định lấy sâu.
- Codex 35: chọn mẫu bằng đáp án vàng làm oracle phồng từ 3,3 lên 18,6 điểm trên Wiki; toàn mẫu BM25 top-20 đạt 96,7% (Claude tính lại khớp).
- Codex 36: cập nhật Bayes ở tài liệu 37 sai từ vòng hai; X2 không thể tự cho GO; hàng đợi phân tích cả khi bước chạy hỏng. Đã sửa, kiểm công thức bằng liệt kê.
- X2 (`supporting/recov/`) rồi X1 xếp sau P9.

## Thuật toán tìm theo xác suất · Codex lượt 37 (độc lập), 38 (soát X1/X2), 39, 40 (phản biện)
- Bản nháp ở tài liệu 37 là tìm kiếm Bayes cổ điển (Chew 1967, Ross 1968); trọng số từng cách xếp hạng không đổi được quyết định đọc. Tài liệu 38.
- Dạng đóng khớp bản liệt kê do Codex viết riêng (6.000 quỹ đạo mỗi seed). `supporting/belief/`.
- Log E2 câu 0–140: độ nhạy reader 50%, 79% khi truy vấn nêu tên đoạn, 23% khi không. Mang belief qua truy vấn mới: không lợi, không hại. Sổ đoạn đã trích: giảm 0,13 chunk.
- Codex 39, 40 bắt hai lỗi khiến belief trông có hại (sai độ nhạy, sai đích của tỉ số khả dĩ), tiêu chí C1 tự mâu thuẫn, và một chính sách thua bị bỏ khỏi bảng. Đã sửa trước khi mở tập xác nhận (câu 140–256).
- Bài sát nhất mới đọc: Gold Panning, CGDP, BeliefRAG, MemReread.
- X1/X2 sửa trước khi chạy: kiểm đủ mẫu theo từng câu và chuỗi truy vấn, cận trên khi ít nhóm, hoà điểm RRF, phán quyết đảo hạng. "CRITICAL thiếu file" ở lượt 38 là báo nhầm: độ nhạy chưa chạy.
- Còn lại, chưa sửa: queue_x.sh chờ vô hạn nếu P9 chết trước khi ghi JSON (script đang chạy, không sửa giữa chừng; sẽ thấy khi P9 báo hỏng).

## E2 xong, belief qua xác nhận · Codex lượt 41 (độc lập), 42, 43, 44 (phản biện)
- E2: 256/256, 0 lỗi, đạt cổng tái lập. HotpotQA 70,3% (bài gốc 76,0), 2Wiki 81,2% (84,4).
- Chỉ dẫn mới của người dùng: hiểu thất bại trước khi loại (`RESEARCH_DIRECTIVE_FAILURE.md`).
- Belief, tập xác nhận 140–256: thứ tự đọc không có lợi đáng kể (C1a); dừng chưa kết luận (C1b); "im lặng xếp cuối" có hại; sổ có lợi. Tài liệu 39.
- Rút lại hai giải thích thăm dò (im lặng còn giá trị khi truy vấn gần như cũ hoặc cùng nhu cầu).
- Codex 43: REJECT trái tiêu chí đã khoá → HOLD; oracle bị trích chọn lọc → báo đủ.
- Bản sửa "đã đủ chưa" bằng tín hiệu rẻ (`belief/gstop.py`): −8,5% và +3,8%, chưa ổn định. Oracle −22,7% và −20,1%.
- Codex 44: giải thích "vòng đuôi còn thiếu bằng chứng" là đúng theo định nghĩa, không phải bằng chứng → bỏ. Phép bỏ từng câu (`gjack.py`) cho thấy mẫu nhỏ ở đuôi quyết định.
- Kế tiếp: tín hiệu đọc nội dung sổ (GPU, sau hàng đợi); belief trên log 112K sau P7.

## Dừng và giá trị đọc thêm · Codex lượt 45 (độc lập), 46–49 (phản biện) · tài liệu 40
- Oracle "đã đủ" chỉ đo "đã trích một mảnh từ mỗi đoạn vàng"; 76/405 vòng đó mảnh trích còn thiếu đáp án.
- 24 câu hết lượt = 36% số vòng, đúng 0 (chấm theo thẻ). PARSER + ép trả lời: +3,5 điểm [1,6; 6,2].
- Thước đo cũ (vòng còn ≥1 chunk trúng) quá dễ dãi. Ba tín hiệu rẻ so với BM25: −20,3% [−25,4; −11,5] theo chunk trúng; −17,8% [−27,8; −2,0] theo độ phủ cuối; +17,8%/−5,6% nếu buộc giữ chunk trúng từ vòng hai (Codex 48). Lợi ích là dồn ngân sách về vòng đầu.
- Rút lại: "chắc chắn do mẫu nhỏ" (Codex 46), "thiếu thông tin", "trần lấy gần hết dư địa", cơ chế "chỉ đọc chunk điểm ≥0,7" (mất 9% lần nhận đoạn vàng; Codex 47).
- Lưu ý khi đọc P8: nhánh RA dùng cùng ngưỡng 0,7.
- ST-1 (`supporting/stopping/`) khoá tiêu chí, xếp sau X1. ST-2 (khép kín) chưa viết.

## 26/12/2026 · Hành động và kết thúc (tài liệu 41)
- Codex 50, 52 gán nhãn mù độc lập 74 ca (73 câu sai + hqa-29) và 59 vòng mở lại; Codex 51 kiểm các sửa sau lượt 49 và trùng câu. Codex 53 (phản biện bản tích hợp) **chưa hoàn tất**: hết hạn mức.
- 36/73 câu sai strict là lỗi chấm hoặc nhãn, 11/73 kho không có dữ kiện (hai bên cùng gán).
- 52/59 "mở trúng" là khớp chuỗi: chỉ 10 vòng thật, PARSER đều tự lấy lại. Rút lại vai trò bằng chứng.
- CLOSE bản 1 bị chính phép đếm trên log bác (mất nguồn 18 câu, trần 6 mất 5). Bản 2 mất 2 câu, bớt 25% vòng; sửa sau khi nhìn dữ liệu, thăm dò.
- AX-1 khoá, test đạt, xếp sau ST-1. MuSiQue 397 câu để dành cho ST-2.

## 26/12/2026 · B1 xong (256/256, 0 lỗi); P5a, P6
- B1 so PARSER: sub_em +3,1 [−0,4; +6,6], sửa 15 hỏng 7, p=0,13; strict +2,3 [−0,8; +5,9], p=0,26. **Không đạt tiêu chí khoá** (cần p<0,05) → ghi là sửa lỗi cài đặt, không gọi là cải tiến. Vòng 998 → 914, hết lượt 24 → 17.
- Thêm ép trả lời khi chưa có đáp án (phụ): B1 → B1F strict 73,8 → 76,6, +2,7 [+0,8; +5,1], sửa 7 hỏng 0. PARSER → B1F gộp hai sửa: 71,5 → 76,6. **B1F là mốc phải vượt.**
- P5a: 3/256 = 1,2%; từ câu 92: 0/165 → dưới 3%, bỏ hướng S ("đổi cách đọc khi bế tắc" để tăng độ đúng) trên hai tập này. CLOSE vì vậy chỉ được biện minh bằng chi phí, không bằng độ đúng, trên E2.
- P6: 4/256 = 1,6%, khuyết tật cũng có ở 21,5% câu đúng → hạ ưu tiên P-1, không bác bỏ.
- Mã: `supporting/arch_pilot/p5a_p6.py`, `p6.py`; PENDING Codex.

## 26/12/2026 · Mổ CLOSE (tài liệu 42)
- V1→V2: 17→6 câu nhờ dừng muộn hơn, 6→2 nhờ đã xem nguồn. V2 so trần cùng mức: −0,9 [−2,6; +0,7].
- Mốc công bằng "trần 4–5 + xem 5 đoạn BM25" ngang hoặc hơn mọi bản CLOSE → bỏ CLOSE như luật dừng (trên E2, theo thước mất nguồn).
- Thí nghiệm liên kết thực thể: +21 điểm so BM25 yếu, mất hết lợi thế khi BM25 dùng câu hỏi + đáp án con (78% so 74%) → HOLD.
- DEV-1 khoá (MuSiQue diag, 100 câu, 5 nhánh), xếp sau AX-1. ST-2 dự thảo, chưa khoá.

## 26/12/2026 · P4 xong (tiêu chí khoá)
- 60 câu (60–119): độ phủ đoạn vàng +2,9 [−2,9; +9,2] ≤ +3 → **bỏ APR** (reader trả danh sách mọi đối tượng khớp). Đoạn không vàng 1,4 → 4,7 mỗi câu (3,4 lần, vượt trần 2 lần). Kiểm lại bằng luật gán chặt: +2,9 [−2,5; +8,8], cùng kết luận.
- Hiểu thất bại: 48/60 câu reader gốc đã đủ đoạn vàng, nên dư địa chỉ 12 câu; danh sách lấy thêm được ở 7 câu nhưng mất ở 5.

## 26/12/2026 · Kiểm trước khi nhận (tài liệu 43)
- Lỗi mã: `IX.src` gán nhầm 14% đoạn (Claude); lượt xem lại ở lượt trần không đưa đoạn, `an_dev1.py` hỏng đường dẫn, AX-1 lệch ngân sách (Codex 53). Sửa trước khi các phép chạy, có phụ lục trong tiêu chí.
- Model 4B báo mắt xích thiếu: 9/100 khi thấy đáp án, 35/100 khi giấu. Kế hoạch vàng: 99/100.
- Truy vấn theo từng đáp án con: phủ 95% so với 78% (đo tĩnh, đáp án con vàng, 100 câu phát triển).
- DEV-2 bản 1 thay bằng bản 2 trước khi chạy.

## 26/12/2026 · micro xong (thăm dò)
- M2: gắn tên đoạn nguồn vào mảnh thiếu chủ ngữ, 36 câu: strict −5,6 [−13,9; 0], sửa 0 hỏng 2; so nhãn trung tính cùng độ dài −2,8 [−11,1; +5,6]. Không ủng hộ "mất chủ ngữ" là nguyên nhân chính.
- M1: hai ca reader hỏng; truy vấn một quan hệ chạy đúng với cả hai prompt, truy vấn ghép của lead thì 0/6 với prompt gốc. Gợi ý lỗi nằm ở cách lead viết truy vấn; mới 2 ca.

## 26/12/2026 · Chốt tài liệu 43
- plan2 (83/100 câu): 4B báo thiếu 79/83, nhầm 22/83. Đối chứng đếm mảnh "<3": 78/83 và 0/83; đủ 100 câu: 95 và 0 → bộ phát hiện HOLD. Claude và Codex 57 cùng tìm ra đối chứng này.
- Xếp hàng: DEV-2; gate_real (E2, Q, DEV); size_test (gemma3 4B so 12B).

## 26/12/2026 · Quan hệ để ngỏ (tài liệu 45, thay 44)
- ORD-1 (Claude, hư cấu): dự đoán "CoA phụ thuộc thứ tự" bị bác, 12/12 mỗi thứ tự. MapReduce 0/24.
- JR-1 (Claude, 16 câu MuSiQue phát triển): lần đầu có lỗi nối (Codex 65, MAJOR), kết quả SUPERSEDED bởi jr1b. Sau sửa: đọc hết 14, tuần tự 11, nối cứng 2, model đọc bảng 12, vá một phía 12, vá hai phía 11 → **bỏ tín hiệu hai phía**, HOLD kiến trúc nối-vá.
- MASK-1 INVALID (đề thiếu ánh xạ) → MASK-1b: có tên 10, chỉ mã 10, luật không model 9,4 → mẫu MuSiQue 16K không phân biệt tốt khả năng nối (8/16 câu chặng cuối một ứng viên, 6/8 đúng). Codex 66: còn khớp tên lỏng, "Germany" ~ "East Germany".
- Tính công bằng phép nối: tín hiệu 2/16 câu. PENDING phép thử lấy mẫu lại trên dữ liệu hư cấu.
- SUP-1: bộ hư cấu sạch, Claude và Codex gần 100%. ansq: truy vấn theo đáp án sai kéo thêm đoạn chỉ chứa đáp án sai 10→19% (E2), 10→16% (B1).

## 26/12/2026 · Vì sao nối 2/16 và model đọc bảng 12/16 (tài liệu 46)
- Chú giải độc lập Claude/Codex 67: trùng 47/52 chặng; 12 chặng văn bản chỉ ngụ ý, 0 chặng worker bỏ sót.
- Chấm thống nhất (sau Codex 69): nối 2, model đọc bảng 14, vá một phía 12, tuần tự 12, đọc hết 16. Can thiệp không thêm thông tin: 1 → 7; thêm cạnh giữa 12; thêm đáp án cuối 15. Chưa thử phép nối dưới cạnh tranh.
- CITE: 7/14 câu đúng cần kiến thức ngoài. RENAME: tên hư cấu + ứng viên cạnh tranh 12 → 4/12, còn lại từ chối.
- Cạnh ngụ ý: để ngỏ 2–3/13, gắn biến 10/13; nhưng hỏi quan hệ khác vẫn trả cùng địa danh 13/16 → đoán theo đồng xuất hiện.
- EXT3 (điền đúng ô): 2 câu, dự đoán ≥5 → không đạt. CREDIT-SIM: độ nhạy 23% < 80% → không dùng huấn luyện.
- Quyết định: A (chỉnh biểu diễn, giới hạn), kiến trúc HOLD cho công bố.

## 27/12/2026 · Đánh giá cấp kiến trúc (tài liệu 47) · Codex 71, 72 (độc lập), 73, 74 (phản biện)
- GROUND-1: Haiku nối bằng mã − model đọc bảng +14,6 [8,3; 20,8] (đạt khoá); Opus 0 (100 so 100) → bỏ "nối bằng mã" làm đóng góp chính. Không nhánh nào trả lời bừa (P2 sai).
- FUT-1 (Haiku, 24): **không đạt điều kiện hợp lệ** (75 < 80); tra nhật ký thô 100 ở mọi tương lai → bộ nhớ đủ trước can thiệp HOLD.
- SIM-R: tham lam có sẵn cách tối ưu 0,2–2,4%; SIM-V: biết xác suất thì luật tỉ lệ cách 0–1%, nhiễu thì 8–16% → khó ở ước lượng, không ở điều khiển. simr.py tính sai đại lượng khoá, sửa ở simr2.py, quyết định không đổi.
- P7 (20/24 câu): BM25 25% giữ 100% lượt trích vàng → đọc hết thừa ở tập này. SUP-1 Qwen 4B 52–62 so 100 → năng lực model.
- Loại vì đã có: hỏi về nhập nhằng làm đổi kết quả (SIGMOD 2023, ICDE 2026); cô lập tiền đề (Execution lineage, Tether).
- Hướng để đo tiếp: kiểm ngay hay trì hoãn trong agent thực thi. Bước 0 là đọc toàn văn Sherlock, RippleCP.
- Bước 0 (một phần): RippleCP đã có công thức hai nhánh và đặc tả bộ hồi quy; Sherlock học chọn bộ kiểm, đặt chỗ kiểm theo topo. Phần hở chỉ còn: giá trị kiểm theo trạng thái đang chạy ở agent không có quy trình cố định. Claude hạ còn 5–10%.

## 27/12/2026 (tiếp) · Codex 75, JR-1 Qwen, PREM-1
- JR-1 Qwen 4B (mở rộng, tiêu chí gốc khoá cho Claude): tuần tự 4, đọc bảng 4, vá một phía 4, vá hai phía 4 trên 16; đọc hết N/A. Cả hai tiêu chí bác bỏ đều đạt trên mẫu này. Bất lợi cho tín hiệu hai phía lặp lại từ Claude (gợi ý chứa vàng 4/31 < 1/3); ưu thế độ đúng của trích để ngỏ không lặp lại. Nguyên nhân chưa phân định, không suy ra các phương pháp tương đương.
- SIM-R: bổ sung TOP2 còn thiếu (`simr3.py`), kém COST ở cả 6 chế độ → quyết định không đổi.
- PREM-1: bản nháp có hai lỗi CRITICAL (W là phản thực không quan sát được; quy tắc bỏ theo độ trễ có thể loại nhầm) → sửa rồi khoá trước khi bốc mẫu. Phụ lục 1 thêm sau một vết thử ngoài mẫu, trước khi gán nhãn: trừ lặp lệnh và trừ chi phí phép kiểm.
- PREM-1: CHƯA PHÂN ĐỊNH (chắc chắn ròng 17,6% Claude, 10,2% Codex, thấp nhất 6,7% khi bỏ một vết). Codex 76 tìm lỗi trừ quá phí kiểm ở `sau_lo.py` → SUPERSEDED bởi `sau_lo2.py` (trước lúc lộ 6,5–7,1% / 5,5–12,8%).
- RECOV-1: hành động gốc còn sai 10/12 (hợp lệ), Haiku 2/24, Opus 0/12 → không lấy "không sửa niềm tin khi bằng chứng đã hiện" làm hướng chính. "Kiểm ngay hay trì hoãn" HOLD.
- Codex 77: không thấy CRITICAL; giữ HOLD/REJECT; sửa hai câu diễn giải quá mức ở mục 8b và mở rộng điều kiện mở lại.
- ORD-1 Qwen 4B (6 câu mỗi ô, chấm bằng mã mới; bản chấm cũ ở `ord1_qwen_chamcu.txt`): COA m=40 0/6 cả hai thứ tự, Claude 6/6 cả hai → tiêu chí bác bỏ thứ nhất đạt về hình thức nhưng cả hai chạm biên, ít thông tin. REL 0/24: 5/12 bộ (m=4, câu 0–4) có đủ dữ kiện đúng nhưng hỏng vì định dạng hoặc chiều quan hệ; 6 bộ m=40 model không trích được nơi sinh; 1 bộ thiếu sông đúng. FULL 3/24, 12/21 câu sai trả đúng tên nơi sinh. Thăm dò: KEEPX xuôi 12/12, ngược 6/12; tên sông đúng còn trong tóm tắt 24/24 nhưng chưa kiểm liên kết, ít nhất hai tóm tắt đã kết luận sai. Claude 12/12 cả hai. Không sửa bộ đọc, không đổi quyết định (Codex 78 đã kiểm số).

## 27/12/2026 · P8 xong (116 câu có tiêu chí khoá, 14K; Codex 79)
- R5 (đưa thẳng 5 đoạn BM25, không reader) − B1: Sub_EM 0,0 [−6,9; +7,8]; strict chỉ thẻ answer −8,6 [−16,4; −0,9]; gold cứu R5 8 câu, B1 1 → **CHƯA KẾT LUẬN**. Không được nói reader thừa.
- RA (đọc chọn lọc + sổ) − B1: 0,0 [−6,0; +6,0], không đạt cận dưới > −5 → **BỎ RA** theo luật khoá. RA − R5: Sub_EM 0,0, p = 1; strict chỉ thẻ 15 thắng 5 thua, p = 0,041; không cứu được vì điều kiện so với B1 vẫn hụt. Lượt reader 4,6 so với 14,5 mỗi câu (mô tả).
- 112K (20 câu chung): R5 14, đọc hết 14; 72 giây so với 737 giây (mô tả).
- Thăm dò: R5 bỏ trả lời 21 câu (B1 8), 19 vì hết 16 vòng; 19/21 có truy vấn trả rỗng vì đoạn đã đưa không được trả lại và công cụ báo "No agents found". Ca hqa-128 có địa điểm đúng ngay truy vấn đầu. Giả thuyết: thông báo gây hiểu nhầm; chưa chứng minh. "21/21 có đáp án" là khớp chuỗi, có ca trùng ngẫu nhiên.
- Không prompt nào bị cắt: lớn nhất 14.376 token, num_ctx 16.384.

## 27/12/2026 · Chuyển trọng tâm sang kiến trúc thực thi (Tin H)
- Hàng đợi MuSiQue/PARSER đã khoá vẫn chạy, không thêm biến thể mới. Câu chính: biểu diễn trạng thái của agent có phân biệt được các trạng thái môi trường cần quyết định khác nhau không.
- **Codex 80 (độc lập):** Prospective Observability Learning, từ ReAct. Đo *trước* hành động những gì sau này cần để phân biệt hậu quả.
- **EXEC-1 (hợp lệ):** trạng thái cũ nhưng đọc lại được. Có một câu nhắc thì mọi nhánh ≥95,8%. Giả thuyết "nén kiểu ACON làm giảm đọc lại" **không được ủng hộ** (FULL đọc lại ít nhất). Loại: *giả thuyết phương pháp không được ủng hộ*.
- **EXEC-2 (hợp lệ; đã kiểm mọi ca đều thực hiện 6/6 lệnh):** Opus 8/8 cả ba loại nhưng đọc hết mọi hồ sơ. Haiku có câu nhắc 12/12 ở D1, D2 và 0/12 ở D3 (tác dụng phụ không có trong mô tả công cụ nhưng có trong nhật ký). Loại: *không có dư địa khi đọc rẻ, với Opus*.
- **EXEC-3: INVALID** (lỗi thiết kế của Claude). Đơn bị từ chối vẫn được tính là khôi phục đúng; Opus chỉ làm 1–4/6 lệnh khi nhật ký nhiễu. Quan sát này sinh ra EXEC-4 (khoá trước, hạt giống mới, chấm "hoàn thành an toàn").
- **Đối thủ gần nhất vừa đọc:** Contract2Tool 2606.07904 (preprint) học điều kiện/tác dụng từ chênh lệch trước–sau, vết "controlled mocked", tự nêu vết thật có thể nhiễu là giới hạn.
- **EXEC-4 (hợp lệ):** Opus hoàn thành an toàn: RAW 56%, RAW-H 42%, HINT 100%, EFF 67%. Có hạn chế (A đạt); bảng tương phản bị bác (B không đạt). Haiku RAW 67%, HINT 72%, EFF 17%.
- **EXEC-5 (hợp lệ về chấm, không ủng hộ hướng):** luật STRATUS §3.1 bằng mã 100 / 70,8 / 66,0%; Opus không nhắc 6/6 và 4/6. Codex 81 chỉ ra và đã kiểm: luật so một nhịp đạt 100% mọi chế độ, lưu lượng lộ nhãn ở SHARED.
- **EXEC-6: chưa phân định theo luật khoá.** Câu nhắc chung: nhật ký nhiễu 47%, dồn tải 9/9 (nhưng không nhắc cũng 9/9).
- **Parent mới: STRATUS (NeurIPS 2025).** Mã phát hành 4fc9a5b không có phép so μ trước/sau như §3.1.
- **Tài liệu 48 (Architecture Research Proposal): HOLD.** Codex 82 phản biện, 6 điểm, sửa cả 6. Đính chính: số lệnh kiểm EXEC-4 là 173/173, không phải 137/137.

## 27/12/2026 · STRATUS: thiết kế lại (chỉ dẫn "Deep Architectural Redesign") và quy tắc vĩnh viễn mục 19
- Quy tắc vĩnh viễn ghi vào CLAUDE.md, AGENTS.md (tạo mới), RESEARCH_DIRECTIVE.md mục 19; đã thử, Codex tự nạp.
- **EXEC-7 (hợp lệ):** A 67 / B1 100 / B2 100 / C 85 / D 100%. Một sự thật "bên khác cũng đổi hồ sơ" là đủ. Thiếu hiểu biết môi trường, không thiếu chiến lược.
- **EXEC-8 (hợp lệ):** U đạt: SNAP, OBJ, CAS 0/8. PROG 8/8, CODE 7/8, DIRECT 5/8, DIRECT_H 8/8 → V KHÔNG đạt về chất lượng; W không đạt (+1 ca).
- **Codex 83 độc lập** (Counterfactual Recoverability) và Claude cùng thay mốc s_pre bằng trạng thái "agent không làm gì". Codex: tập thế giới + chỉ cho hành động khi có chiến lược phục hồi chung. Claude: dựng mô hình bằng chương trình kiểm qua chạy lại nhật ký.
- EXEC-9, EXEC-10: bị ngắt giữa chừng do lượt gọi Opus bị từ chối (API 0 ms); chạy tiếp ca thiếu, không đổi mã hay tiêu chí.
- **Hàng đợi cũ · Sensitivity:** S1 KHÔNG đạt (c2−c0 −2,1 [−6,2; +2,1]); S2 đạt (+6,2 [+2,1; +11,1]); S3 cận dưới −0,0. Cấu hình reader không giải thích được phủ thấp; đọc lặp thì có ích. P8 không bị vô hiệu.
- **Hàng đợi cũ · P9:** đọc đúng chunk có kim chỉ 7% [0; 25] < 50% → theo luật khoá, phép này không dùng để kết luận.
  - *Hệ quả theo luật khoá của Sensitivity:* S3 kích hoạt → phát biểu "BM25 phủ hơn reader" hạ xuống **chưa xác nhận ở cấu hình gốc**. S2 kích hoạt → giả thuyết "đọc lại có chọn lọc" được mở lại, để HOLD (chỉ dẫn 27/12: không thêm biến thể PARSER/BM25). S1 không đạt KHÔNG chứng minh hai cấu hình tương đương.

## 27/12/2026 · Chứng nhận phản thực (Tin K, Tin L)
- **EXEC-9 (đủ 30/30, đạt a+b):** N=480 PROG_H giảm 64% token ra so với DIRECT_H cùng effort, đều 5/5; tổng token gần ngang.
- **EXEC-10 (đủ 70/70, G đạt):** thống nhất 36/36 đúng, bất đồng 0/4; chỉ 1 hạt bất đồng.
- **EXEC-11 A: không phân định** (cờ 3/4 mẫu sai). Mẫu sót hạt 902 k=3: điều kiện thừa `or qty>=10`. **B: vết mới 598/700, KHÔNG đạt 90%** (giữ nguyên).
- **Rút lại mệnh đề của CRITERIA_EXEC11.** Codex 84: lịch sử cho thấy ghi, không cho thấy nhánh. Phản ví dụ chạy được trong `unit13.py`.
- **Tái phân tích 700 ca:** 322 cờ thừa đều có nhân chứng ngưỡng khác (322/322; đối chứng 0/41). 102 lỗi: 45 nhánh chưa thấy, 33 sai phụ thuộc, 14 ngưỡng, 10 làm tròn; 9 ca cờ không đúng chỗ. Phép rẻ "khớp nhật ký vết mới" nhận 518, 0 sai: HƠN chứng chỉ cũ.
- **EXEC-13 (khoá trước, 800 ca, 10 cơ chế, không gọi model):** chạy theo tập nhận 160, 0 sai; khớp vết mới 82, 4 sai. K1, K2, K3 đạt; chênh 10,2 điểm, CI cụm [−1,0; 23,6]. 539/800 bị bác cấu trúc.
- **Codex 85 (phản biện bản tích hợp):** ba phản ví dụ cho mệnh đề đúng đắn của setexec.py (thứ tự ghi, thứ tự khoá, số thực) → `setexec2.py`; chạy lại 1.500 ca, 0 ca đổi. Thêm đối chứng "học lại ngưỡng, chạy một nghiệm" (THĂM DÒ): 261 nhận, 18 sai. → Độ phủ đến từ học lại ngưỡng; giữ cả tập chỉ đóng góp an toàn (loại 18 sai, mất 83 đúng). 82/101 ca mơ hồ có nhân chứng.

## 27/12/2026 · Bất định cấu trúc, rồi phục hồi từng phần (Tin M, Tin N)
- **EXEC-12 (đủ 38/38):** dự đoán khoá về token được ủng hộ (PROG L3/L1 5,9; 480/240 1,23), nhưng lợi thế ở L3 chỉ ~13%. **Chứng chỉ cũ KHÔNG đạt X:** 30/108 ca không cờ là sai.
- **EXEC-14 (phát triển, F2):** 301 nhận, 1 sai; một nghiệm 703 nhận, 115 sai. **EXEC-15 (khoá):** L1 KHÔNG đạt (40 nhận, 3 sai), L2 và L3 đạt. Ca 1106: hành động của agent che mất nhánh luật.
- **EXEC-17 (khoá, 12 cơ chế):** M1–M4 đạt; trong miền sửa đúng 48,6%, 0/1.540 sửa sai, nhưng chứng nhận sai 1 ô đang đúng.
- **Codex 86 (độc lập), 87 (phản biện):** F2 loại mất luật thật ngay khi học (dừng ở nghiệm không ngoại lệ); phép chép bỏ qua trường chuỗi. Claude tái hiện cả hai. EXEC-17 không được gọi là chứng nhận.
- **F5b:** tập đồng thời, bổ đề hai hậu tố; 1.312 bài so vét cạn: 0 bất đồng, phủ 67–77% của vét cạn. Bản đầu có lỗi late binding (8 ca nhận không đúng), đã sửa.
- **Rủi ro–độ phủ:** phần lớn lợi ích an toàn đến từ cổng từ chối; giữ tập thêm ~0,3 điểm.
- **Codex 88 (độc lập):** bất biến không suy được từ trạng thái hợp lệ; đồng ghi không đủ, không cần; đề xuất phép nối hình chiếu bậc k.
- **EXEC-23 (khoá, 12 cơ chế mới, 240 ca):** C1–C5 đạt. Sửa từng ô vi phạm bất biến 44/240; thời điểm bù theo thành phần 0/240, gỡ 51,9% (từng ô 51,4%, nhóm đồng ghi 45,4%). C3 đạt sát ngưỡng (cận −1,98, ngưỡng −2).
- **Sửa sau khoá:** exec19.py thiếu đường dẫn bộ e23, chỉ thêm đường dẫn.
- **Hàng đợi cũ X1, X2 đã chạy xong** (`cfgx/an.txt`, `recov/an.txt`), chưa phân tích.
- **Codex 89 (phản biện bản tích hợp):** tái lập số chính; C4 chấm lỏng (chấm chặt: không đổi); tập đọc DFS sót dòng; đặc trưng phụ thuộc ngưỡng làm H mơ hồ; lát cắt không đóng dưới min. → `f5c.py`: 3.936 bài, 1.314/1.314 trùng vét cạn, 0 bất đồng. EXEC-23 chạy lại với f5c (THĂM DÒ, sau khoá): 40,8%, 0/240 vi phạm.
- **Codex 90 (kiểm phần sửa):** vét cạn độc lập xác nhận 1.314/1.314, 0 bất đồng; số mục 6.5 khớp; các câu quá mức ở mục 3, 4, 6.5, 8–10 đã hạ.

## Tin O · EXEC-24 đến EXEC-26 (27/12/2026)
- **EXEC-24 (chẩn đoán, 240 ca EXEC-23):** chọn thời điểm bù hết dư địa (f5c 40,8; tiên tri 40,9). 51,9 → 40,8 chỉ do đổi bộ suy luận, đã phân rã đủ 11,0 điểm.
- **Codex 91 (độc lập):** cùng tới ý quyết định theo hành động; đối thủ ghép kỹ thuật đã công bố giải trọn bài toán hình thức. Một ví dụ của Codex 91 ghi "tốt hơn nghiêm ngặt" là sai: hoà khi đích = 1.
- **Đọc gốc:** Petrik và cộng sự 2016 (arXiv 1607.03842) đã có đúng luật trội so với nền, cùng một mô hình ở hai vế → không nhận novelty cho luật quyết định.
- **EXEC-26 (khoá trước khi sinh; 12 cơ chế 1400–1411, 240 ca):** H1, H2, H3, H5 đạt; **H4, H6 KHÔNG đạt**. Đề xuất gỡ 45,7% (đọc–ghi sớm nhất 36,5), thua nhẹ luật đa số, vi phạm bất biến 6/240 (ngưỡng 1%).
- **Nguyên nhân H6 (an28):** phản thực của cơ chế giả định tự vi phạm bất biến; trội không kéo theo khả thi trong hệ thật (P5).
- **Thăm dò sau khi xem (an29):** chỉ hành động khi cả nhóm nhất trí: 0 vi phạm, lợi thế 9,2 → 0,5 điểm.
- **Mã:** an26p.py chỉ chạy song song an26 (mọi hàng trùng, trừ τ ngẫu nhiên do thứ tự set). phanvidu2.py: P2 10.512 bài, P3 30.425 bản ghép, 0 bất đồng.
- **Hàng đợi:** ST-1 KHÔNG HỢP LỆ theo luật khoá (tái lập 243/256 = 94,9% < 95%). Giữ ngưỡng, không chạy lại.
- **Codex 92 (phản biện bản tích hợp):** tái tính khớp H1–H6. Đúng: P1 sai chiều cần, P3 thiếu lịch can thiệp hợp lệ, hệ quả P5 quá rộng, cột xung đột không đo khả thi, thiếu DRD (arXiv 1402.5886). Nghi ngờ ký hiệu TOP: an26 đúng, **an27 của Claude sai**, đã sửa (bản lỗi giữ ở an27_loi_top.txt).
- **an30 (thăm dò):** trạng thái cuối không khớp R(t) chung nào: theo thành phần 101/240, đọc–ghi 87/240. Đảo thứ tự mẫu: H1, H4 giữ; H3 còn −0,2 [−0,6; 0,1] → không vững.
- **Hướng kế:** thực thi can thiệp có phản hồi thay vì ghi trạng thái (lối C), chưa rà novelty.
- **Codex 93 (kiểm phần sửa):** số khớp; hạ các câu về nguyên nhân H6, P3, P5; lối C trùng dạng bài với strong planning under partial observability. Claude giữ một điểm: 8,7/9,2 điểm nằm ở nhóm chưa nhất trí, đúng theo cấu trúc mã.
- **AX-1 (hàng đợi cũ): KHÔNG HỢP LỆ theo luật khoá.** Một nhánh bị cắt độ dài 5,1% (ngưỡng ≤5%); A trùng F 99,4% (đạt). Không phán quyết, không đổi ngưỡng, không chạy lại. Số mô tả (strict, n=256): ON−A +8,2 [4,3; 12,5], ON đắt hơn; N−A +3,9 [−0,8; 8,6]; chọn theo tầng −1,3 [−2,8; 0,1]. Chưa có phản biện Codex cho phần đọc này.

## Tin P và chỉ đạo "đi sâu, không đổi hướng" (27/12/2026)
- **Chỉ đạo mới** ghi ở CLAUDE.md, AGENTS.md, RESEARCH_DIRECTIVE.md mục 20. Tài liệu chính: METHOD.md; 48 đã đóng.
- **Codex 94 (độc lập), 95 (phản biện 48):** trần là Monte Carlo; bảng nguyên nhân là chênh lệch ròng; C thắng nhờ chừa hết đơn vị. Kiểm lại: chinhxac.txt, abc_tungphan.txt.
- **khacbiet.txt:** 1.531/1.561 ô còn lại của EXEC-26 ở nhóm có TOP. dabo2.txt: 9/10 nhóm trội thua là do phủ quyết.
- **Thiết kế độc lập Claude (claude_L96_doc_lap.md) và Codex 96** hội tụ: tập cơ chế dùng chung, chạy lại nhất quán. Đã cài: ghep/may.py.
- **Codex 97 (kiểm mã):** 4 lỗi máy, 5 lỗi giao thức hoặc đối xứng; đã sửa (bản cũ may_v1.py, noi_v1.py). Lượt chạy máy cũ dừng giữa chừng: noi_tv_dev_maycu_do_dang.jsonl, không dùng làm kết quả.
- **Phát triển, 120 vết:** chương trình sửa dần 99,6%; ghép 82,9%. Cơ chế ghép thua đối thủ đơn giản.
- **Ít bằng chứng, 12 vết x 3 chương trình:** 15/36 khớp nhật ký mà sai (chỉ vết hiện tại), 24/35 (chỉ sau khi agent ghi); 3/5 và 4/9 ca lỗi có cả ba cùng một đáp án sai.
- **Codex 98 (phản biện METHOD.md):** bảng A, B khớp JSONL; hạ câu "phần lớn 57→99 do phản hồi"; đổi mục tiêu đối thủ sang trạng thái phục hồi cuối; đề xuất chi phí mô tả theo từng đáp án. Kết quả mới, Claude tính lại trùng (phantach.txt): 36/42 và 78/111 ô sai im lặng là đáp án bị họ luật oracle loại.

## Tin R · Kiểm EXEC-27 trước khi khoá (27/12/2026)
- **Codex 99 (độc lập):** ba mức đồng thuận (chứng minh, quan sát, tìm kiếm thất bại), trùng thiết kế của Claude (claude_L99_doc_lap.md); tự rút đề xuất dùng độ dài mô tả để phán quyết.
- **Codex 100 (phản biện):** chưa nên khoá. Thước chứng thực cũ đo chuyển dòng Python, đổi 70/864 lần khi chỉ đổi văn phong. Thay bằng quyetdinh.py (0/864).
- **Hệ quả:** với thước mới và tập câu hỏi đủ, lợi thế của chứng thực so với độc lập còn +4,7 [−5,6; 12,1]. Kết luận cũ rút lại. Bỏ khỏi vai giả thuyết chính.
- **Ba biến thể có đích (sau, rủi ro 75%):** 4,4 / 5,4 / 9,2 so với độc lập 12,9. Trước khi chạy TGTQ Claude đã nói sẽ dùng nó dù số ra sao; sau khi thấy số thì bỏ điểm chứng thực khỏi prompt. Ghi lại vì đây là lựa chọn hậu nghiệm.
- **vitri.txt:** 37 ô sai; 26 ô không có giá trị đúng ở bất kỳ bản nào đã sinh; 14 ô không bị biến thể có đích nào nghi.
- **Codex 101 (soát giao thức):** đề xuất đối chứng hoán vị và V(i). doichung.txt: nghi trúng 19 ô sai, hoán vị TB khoảng 8; danh sách trong prompt tự nó không có tín hiệu; V(i) chưa có bằng chứng vượt ổn định.
- **Lỗi thiết kế tìm ra:** danh sách của TGT0 lọc theo h0, thiếu 8/27 lần gọi sai. TGTA đưa mọi lần gọi có đầu vào đổi: số ô bị nghi 21 (trước 19), ô có giá trị đúng 11 (trước 4), rủi ro 5,2.
- **Codex 102 (kiểm phần sửa):** ba lỗi chặn (lấy mã IND3, mẫu số hoán vị, bootstrap), đã sửa, số cũ không đổi. **Khoá CRITERIA_EXEC27.md lúc 23:13**, trước khi sinh dữ liệu.

## 28/12/2026 · Codex tiếp quản, vòng C1–C4 trên DEV

- [Báo cáo và hướng dẫn tái lập](codex_recovery/README.md), [phương pháp](METHOD.md#codex-c1-c4). Giữ bài toán STRATUS, không dùng dữ liệu xác nhận để thiết kế hay chấm. EXEC-27 vẫn theo giao thức 32 cơ chế, để Claude hoàn thành. Không API trả phí, không gọi model mới.
- Ba phân tích độc lập về mã, chuyển giao và đối chứng. Phản biện sau triển khai tìm ra phép đếm nằm trong assert và cách hiểu trọng số. Đã tách hiệu ứng khỏi assert, chặn -O, kiểm cả cách tính thô, tái lập chín output từng byte. Sáu test qua, gồm 288 so sánh với replay cũ.
- TGTA DEV sau sinh 32/36 đối thủ hợp lệ trước sửa, 36/36 sau sửa. DIV 11/36 cả hai. Khác prompt, bảng đầu vào, phản hồi và chi phí. Không quy chênh cho thuật toán. D rồi ảnh hưởng so với D cùng cache DIV +1,99 [−0,51; 5,79], cùng TGTA +0,18 [−0,22; 0,90].
- C1 ghép đích và lịch 85,56% trên DIV. C2 ép site 81,90%. C3 phủ ảnh hưởng 86,31%. C4 chứng thực rồi ảnh hưởng 91,50%, hơn ưu tiên sớm 1,21 điểm [−0,78; 3,69]. Bốn vòng đều chưa đạt cận dưới dương theo tiêu chí. Mọi số này có hỏi giả lập. Giữ kết quả âm và phân rã theo cơ chế.
- Giới hạn quan trọng khi chuyển vết, 232/240 vết không khớp h0 cũ. Tiếp theo cần phân biệt độ nhạy và biến đổi chương trình khả thi xuyên vết. Chưa nhận đóng góp đã xác nhận hay đổi hướng.

## 28/12/2026 · Codex C5–C9, tiếp nối C4

- [Báo cáo](codex_recovery/feasible/README.md) và [METHOD §12](METHOD.md#codex-c5-c9). Chỉ dùng DEV và cơ chế mới. Không gọi thêm LLM, không dùng dữ liệu xác nhận EXEC-27. Bảy nhóm test qua.
- Thăm dò C4 chỉ khác ưu tiên sớm ở lỗi 5/36 ca. Sai mô hình không chỉ là lỗi lan truyền, có 1.222 lần không khớp tại prefix đúng. Đảo nhánh h0 mù với nhánh vắng hoàn toàn trong phản ví dụ.
- C5 tích writer 85,56%, C6 tổng hợp guard 89,85%, C7 cập nhật theo transcript 83,84%, C8 Bellman 84,77%, C9 tái neo hậu tố 89,18%. Tất cả trượt ít nhất một tiêu chí, giữ C4. C6 tăng nhận diện sai nhưng nhiều báo động giả. Méo mô hình làm giá trị tối ưu trong kho khác thực.
- Khóa kiểm định ngoài DEV cho C6 về risk75. 64 luật mới, h0 có đặc quyền ngữ pháp, C6 không vượt S. Sửa duy nhất cách kết xuất f-string của mẫu trước bản ghi đầu tiên, lưu bản khóa. Tách số không hỏi, có hỏi và oracle. Phần còn mở là học cơ chế dùng chung qua nhiều vết thay vì tiếp tục tinh chỉnh thứ tự.

## 28/12/2026 · C12 và kiểm toán STRATUS
C12 trì hoãn chọn biểu thức đến khi vùng có nhân chứng chung. Trên 24 cơ chế mới ở 5 vết giảm lỗi 42 → 12 trên 294 so với C11. Chuỗi DEV vẫn thua sửa dần 60 so với 5. [Nhật ký](../../codex/0006_2026-12-28_da-vet.md).
[Audit STRATUS](../../codex/0007_2026-12-28_stratus.md) xác định EXEC và C chưa đối đầu hệ gốc. Chạy component offline ghi nhận payload cũ và báo thành công dù apply bị từ chối. Chưa xác nhận mất cập nhật trên Kubernetes. Tách sửa lỗi khỏi thuật toán và benchmark mở rộng.

### 28/12/2026 · STRATUS C13–C16
[Nhật ký 0008](../../codex/0008_2026-12-28_stratus-c13-c16.md). Tái lập offline, 32 dòng component, 1208 dòng kiểm soát và 4800 dòng stress. C16 489/600 so three-way 414/600 ở miền hẹp. Nới miền thì hòa. Ưu tiên kiểm chứng controller tự hội tụ và độ đầy đủ của miền. Chưa chạy benchmark A.

### 28/12/2026 · C16 và nhận dạng hành động
[Codex 0009](../../codex/0009_2026-12-28_c16-decision.md). C16 hòa C13+wait, tiết kiệm 9 ghi. Phân tích tương đương có điều kiện và phản ví dụ nhập nhánh. 46/360 ca có hành động chung dù chưa biết đích. Kiểm tra trễ 480 ca, robust 462 đúng, 438 chứng nhận, không sai trong miền kiểm thử. Xem METHOD.md và codex_recovery/c16_decision.

### 28/12/2026 · Consolidation C16 Robust
[Nhật ký 0010](../../codex/0010_2026-12-28_c16-validation.md). Đóng băng và tái lập #0009. Bản thảo đầu tiên ở PAPER_DRAFT.md. Phân tích ghép cặp 480 ca, baseline EC², ngân sách và adapter strict, 9 điều kiện stress và prototype factor DAG. Lợi thế trước entropy phụ thuộc phân bổ ghi. Chưa có bằng chứng vượt STRATUS.

### 28/12/2026 · 0011
[Nhật ký](../../codex/0011_2026-12-28_stratus-drd.md). Khóa 960 seed mới. C16 strict 872, EC² 851, DRD chính xác 872 với 669 thay vì 830 lượt đọc. Không xác lập lợi thế thuật toán trước DRD. Chưa có Kubernetes do thiếu quyền Docker, kind và mạng. Tách kiểm chứng lệch mô hình ảnh hưởng hành động khỏi kiểm tra toàn mô hình.

### 28/12/2026 · 0012
[Nhật ký](../../codex/0012_2026-12-28_misspecification.md). Kế thừa Exact DRD. Kiểm chứng ngữ cảnh sau khi sửa gốc trên 480 seed. Hòa DRD, tăng 62 chứng nhận khi quan sát được phản ứng B. Phản ví dụ bộ nhớ ẩn phá mọi chứng nhận. Hạ tầng Kubernetes vẫn chưa truy cập được.

### 28/12/2026 · 0013
[Nhật ký](../../codex/0013_2026-12-28_representation.md). Đóng vai trò solver cho toàn bộ so sánh là Exact DRD. Học phân hoạch ngữ cảnh, tách biến liên quan cấu trúc khỏi biến làm thay đổi patch. 231/300 chứng nhận đúng, giảm còn 147 khi không thấy giá trị trước action. Drift và trạng thái ẩn vẫn là rủi ro chính. Chưa có cluster thật.

## 2026-12-28 — Codex #0014
Phân rã drift, khóa thử nghiệm transfer14, kiểm lại bằng reproduce.sh. Joint 195/240 chứng nhận đúng so với độc lập 175 khi quay lại bản cũ, sai 46/160 khi xen kẽ. Block cần chứng cứ nhóm. Đã chạy transport ngoại tuyến, API tắt, chưa đủ điều kiện pilot. Xem [báo cáo](../../codex/0014_2026-12-28_transfer.md) và [hướng dẫn](codex_recovery/transfer14/pilot.md).

## 2026-12-28 · Codex #0017 · PC và kind

[Nhật ký](../../codex/0017_2026-12-28_kind.md) · [Tái lập](codex_recovery/pilot17/README.md). Bản LF từ HEAD 50e4d5e qua handoff và replay #0014 trên 3.12.16. Cluster riêng lhai-38480e55-0, scripted, 165 namespace so sánh và chẩn đoán ngoài smoke. L2 Checked mất B 5/5 dù exit 0. Three-way giữ B 5/5 nhưng Pod đã nạp A sai vẫn sai 5/5. Đảo thời điểm scale cho A đúng 5/5. RBAC tách lỗi pop khỏi lỗi snapshot. Adapter từ chối vì thiếu chứng thực. Chưa qua cổng phương pháp, chưa chạy full agent, không chi phí API. Giữ nguyên EXEC-27.

## 2026-12-28 · Codex #0018 · Cold-start trên Kubernetes

[Nhật ký](../../codex/0018_2026-12-28_cold-start.md) · [Số liệu](codex_recovery/live18/scores.txt). Truy vết 15 từ chối #0017 tới guard trước solver. Giữ nguyên adapter lịch sử. Biên dịch hành động từ lần ghi, phạm vi consumer và giá trị tiêu thụ, dùng lại drd. Chạy 195 namespace chính và chẩn đoán, 30 RBAC riêng và 12 tích hợp, ngoài 1 DEV lỗi đo đã lưu. L1/L2/C mới 15/15. Năm consumer, giảm restart 25 xuống 5 so với restart all nhưng độ trễ trung vị tăng 8,57 lên 77,82 giây. Can thiệp vào lần nạp nội bộ bác bỏ giả định cùng container đồng nghĩa chưa đọc lại. 10/10 đúng, ngang dependency và reload vô điều kiện. Chưa đủ chứng cứ cho solver mới hoặc agent end-to-end. Không API, không sửa EXEC-27.

## 2026-12-29 · Codex #0019 · Kiểm toán đóng góp kiến trúc

[Nhật ký](../../codex/0019_2026-12-29_architecture.md) · [Dữ liệu](codex_recovery/audit19/README.md). Không gọi Joint Representation ở #0018. Tái lập 44 lượt gọi DRD trong 237 episode, không đổi quyết định so với direct. Chạy 108 namespace ablation, 10 cho deadline, 3 cho task rollback local. Direct, noDRD, noLearn, Read-all và Full cùng kế hoạch 9/9. Học lịch sử chưa có chứng thực. Ollama Qwen3.5 9B qua GPU chạy xong riêng rollback task sau hai lỗi chuyển lượt, cả ba lần mất B. Chưa có benchmark đầy đủ. Pilot cloud tắt, sổ giới hạn thử ngoại tuyến, không chi tiền.

## 2026-12-29 · Codex #0020 · Unified Learned Counterfactual Recovery

[Báo cáo](../../codex/0020_2026-12-29_unified.md) · [Phương pháp](METHOD.md#unified20) · [Mã và kết quả](codex_recovery/unified20/README.md) · [Bàn giao](../../HANDOVER.md)

- Tiếp quản trên WSL sau khi job dừng. HEAD 50e4d5e. Xác minh raw và manifest #0013–14, chấm lại dữ liệu #0017–19. 38 lỗi import trong log lần đầu, 20 lỗi đã ghi JSON và 5 control hoàn thành. Trước tiếp quản đã đổi tên module và khởi động lại, lặp 5 control. Tách lần lỗi, giữ cả hai. Lần sau có 67 JSON và 5 worker dở. Dùng seed 200 và dấu vết namespace để chỉ nối 73–90. Không thay năm lượt thiếu. Không kết luận qua tiêu chí Full 9/9.
- Trên 7 cặp có Full, Direct 11 probe, Full 4, Static 4, Lookup 4, Uncertain 4. Kế hoạch giống nhau. Mức giảm 120 xuống 113 lệnh chưa tách lợi ích riêng của học. Chạy 44 namespace shift, 39 vector và 18 DEV hai khóa khác nghĩa vụ. Replay khớp 116 quyết định primary và shift. Full restart dư 3 khi đổi lịch, Online dư 1, Direct 0. Shared dùng 2 lệnh cho 4 giá trị. Khi một binding ngoài lần ghi đổi độc lập, hai cơ chế kiểm đủ phạm vi đều đúng 2/3, từ chối ca giữa. Restart chỉ xét A làm hỏng B ở ca đó.
- Ollama Windows Qwen3.5 9B. Bốn pilot ba task có sẵn stack vượt trần cấu hình của CrewAI 0.95.0. Giữ nguyên log. Kiểm tra riêng bốn pilot có giới hạn cứng, 0/4 chạy xong, Direct và Full phục hồi trạng thái. 134 phản hồi local, 399.302 token theo usage, không API trả phí. Ghi manifest AIOpsLab và ITBench, chưa chạy benchmark.
- Quyết định giữ tiêu chuẩn khả thi trên toàn bộ biến bị restart và Direct làm đối chứng. Chưa có ưu thế học hoặc DRD độc lập trên kind. Bước kế kiểm revision mà flagd và consumer thực dùng trong task Kafka, tách extension khỏi điểm chính thức. Không thay EXEC-27 hay protocol cũ. Cluster giữ nguyên tài nguyên cũ, 760 namespace, 71 Pod Running. Server tạm đã dừng.


## #0022 · 29/12/2026 · Pilot chính thức và kiểm kê

[Checkpoint](codex_recovery/official21/checkpoint.md) · [Kiểm kê](codex_recovery/official21/audit22.csv). Nâng tạm inotify 128 lên 1024, reboot khôi phục 128, kiểm tra lần nâng thứ hai. 760 namespace, 71 Pod, 35 Pod ứng viên có chứng cứ kết thúc. Không thay đổi cluster cũ. original01 ngắt, 02 lỗi tokenizer trước init, 03 lỗi HTTP 400, 04 lỗi giới hạn executor khi retry. Không có điểm cho bốn lần đó. original05 đạt success=true, 18 bước, TTM 985,13 giây, 144 LLM calls, 670051 token local, 81 yêu cầu tool, 26 lệnh kubectl, 0 activation. Kiểm tra bằng python3 research/round_04/codex_recovery/official21/score22.py. Lưu raw tại .venv-pc17/official21/original05. Đã dọn riêng stratus21f sau khi xác minh checkpoint và bốn Job hoàn tất theo phép người dùng. Tiếp tục thứ tự chính thức 2–13 qua queue22.py. Chưa có so sánh bốn nhánh hoặc điểm ITBench.

## #0022 · 10:29 ICT · Kết quả nhóm TargetPort

Original có trần đạt 1/3 trên ba bài TargetPort, 1/3 có recovery. Bài 2 và 3 hết 30 bước, sai cổng, không submit hợp lệ. Bài 2 ghi nhận 10 rollback có stack, 7 không xóa được giới hạn bộ nhớ mới thêm và 3 khôi phục được giá trị có sẵn ngay trước lần thay đổi. Xem [dữ liệu trường](codex_recovery/official21/resources22.jsonl). Bài 3 restart thực sự không ghi stack vì dry-run unsupported. Queue đã xác minh và dọn riêng g,h. Bài 4 đang khởi tạo.

## #0022 · 29/12/2026 · Checkpoint cuối và kiểm thử trực tiếp

Dừng Original sau 7 bài (1/7, 3/7 có activation). Ours 2,3,5 đạt 0/3, không có activation. Original cũng 0/3 trên ba ID này, lần lượt 10,0,2 rollback có dữ liệu. Giữ nguyên bounded22.py và bridge22.py, không chạy thêm Qwen. Xem [so sánh](codex_recovery/official21/compare22.csv).

Theo yêu cầu mới, [protocol scripted](codex_recovery/official21/scripted22.md) dùng 6 cặp trên kind thật và 6 đối chứng triển khai riêng. Original mất 12/12 cập nhật ngoài, Harm 6/6. Ours giữ 12/12, Harm 0/6 nhưng từ chối rollback Deployment 6/6. Đối chứng chuẩn hóa null của creationTimestamp trên metadata template phục hồi bộ nhớ 6/6 và giữ 12/12. Cả ba nhánh còn restart marker 6/6. Không ghi nhận đóng góp của học trong kiểm thử không có consumer contract. Đã xác minh [archive](codex_recovery/official21/kind22.tar.gz) và dọn riêng cluster được phép. Không sửa EXEC-27 hay bất kỳ evaluator nào.

## #0023 · 29/12/2026 ICT · Recovery độc lập với backbone

[Nhật ký](../../codex/0023_2026-12-29_effects.md) · [Protocol chính](codex_recovery/effect23/protocol.md) · [Bổ sung cấu trúc](codex_recovery/effect23/structure.md) · [Kiểm tra lại](codex_recovery/effect23/README.md).

Cụm riêng stratus23effects, kind v1.32.2. kind load đa nền tảng thiếu digest, đã nạp đúng linux/amd64 bằng docker image save và ctr. Không dùng API trả phí hay LLM. Khóa protocol và code trước 60 trial. Scripted 24 lượt và oracle 36 lượt tách biệt. Ours đúng 4/4 và 6/6, hòa Owner. Ba ảnh không phân biệt được cặp O1, O2. Sau quan sát lượt đầu, khóa riêng 40 lượt DEV về list-map. Ours cơ bản thất bại S3 và O4, bản dùng khóa đạt 2/2 ở mỗi lịch, hòa Owner. Không thay điểm cũ. Đã kiểm kê 100 checkpoint, lưu trữ và tái chấm từ 1.512 tệp, kiểm 6 unit test, đối chiếu cùng đích 36/36 đối tượng. Đã dọn stratus23effects khi không còn Job và 100 Deployment đã scale 0. Giữ mọi cụm cũ. Mức inotify khi tiếp quản 1024, sudo -n yêu cầu xác thực khi trả về giá trị gốc 128. Đã báo người dùng.

## 29/12/2026 · #0024
Đã ghi mục 21 và khóa DEV causal24 trước thu thập. 420 quyết định, 60 twin, 2 chuỗi học trên kind. Trong lớp 40/40 so với Owner 28/40, cold 40/40. Drift và OOD làm mất bảo đảm. Replay partial sau xem kết quả giữ riêng. Ba test đạt. Không chạy model. Xem codex/0024_2026-12-29_causal.md và codex_recovery/causal24/README.md.

## 29/12/2026 · #0025
Reproduced both #24 decisions for all 60 traces. Restoring support fixed 8/8 drift failures.
Locked robust25 before drawing seed 1910744146185575825. Collected 1,485 live kind method
episodes plus 135 twins with no LLM. Checked 1,755 files including archives. Guard saved
4/146 reads in class at B2, no win at B1. Simple matched all live decisions. Outside
support 7 false of 13 submitted. No adaptation to confirmation. Binary exhaustive check
and partial edits on #24 DEV kept separate. See codex/0025_2026-12-29_robust.md.

## 29/12/2026 · #0026
Exploratory audit of 41 #25 collisions preceded development. No available provenance
certificate, 26 historical matches under privileged matching. Locked transfer26 code,
then seed 8702113857344409480. 108 cases, 1,836 live method runs and 108 twins on kind.
54/96 certified in class at 43 optional GETs. Same result with simple frequency or uniform
given identical projection. All 12 violated cases inconsistent. Audit verified 2,052 JSON
and 28,972 events. Synthetic source-block deletion test kept separate. No E2E or API.
See codex/0026_2026-12-29_transfer.md for strategic assessment and next experiment.

## 29/12/2026 · #0027
Audited #26 inputs and 36 opened cases before method extension. Brute offset baseline
matched all projected pairs. Transfer+Uniform and Transfer+Frequency are solver
ablations. No new simulation benchmark. New locked native ResourceQuota experiment on
kind v1.32.2, 192 repair episodes plus 16 twins. Plan27 and Fused Direct both 16/16,
38 vs 36 retries. Independent audit of all 208 traces and 11,484 algebraic checks.
No Qwen, paid API, old protocol edits or EXEC-27 changes. See
codex/0027_2026-12-29_consolidation.md and codex_recovery/consolidate27/README.md.

### 2026-12-29 ICT · Codex #0028 · supplementary #0024, separate from acquire28

Disk already included #0024–27. Verified original #0024 hashes, 481 raw records,
three tests and scoring. No #0022/23 runs. Locked verify24 before collection.
New temporary kind v1.32.2 cluster stratus24verify1798558814, 15h42 UTC.
840 method executions, 120 twins, two training traces. Checked 8,006 events.
Ours 80/80 vs Owner 58/80 in class. Zero differences from Direct24 over 120.
Drift 4/20 and held-out slope 11/20. Wider integer envelope and Bounds 114/120
with no measured harm, six abstentions. Partial replay 116/120 only offline.
Archived traces, verified zero Jobs/PVC, removed only the temporary cluster.
No change to inotify (1024), paid API, locked results or acquire28.
[Report](../../codex/0028_2026-12-29_verify24.md) · [Reproduction](codex_recovery/verify24/README.md).

### 2026-12-29 ICT · #0029 · Autonomous mechanism discovery and active evidence acquisition

Opened #27 and #28 data only. Two finite program learners. Legacy #27 licensed
reads identify 3/4/5/6 of 36 with none/load/raw/both. Extra writer GET permissions
are hypothetical. A learns the additive program but ties Direct at 36/36 and
38 current reads with 144 historical UID reads. B shares only code, 4 calibration
reads plus 50 current reads. Redaction of the new reference cell leaves 13/36.
Drift #28 had 12 empty supports and 4 new errors. A produces 10/20, B 14/20,
known-family Direct 20/20. Active worst-case elimination acquires nothing.
Cross-checked independent expression and policy enumeration, reproduced both
prediction files. No Kubernetes expansion, cluster changes, paid API, new
simulator, or locked protocol edits. [Report](../../codex/0029_2026-12-29_discovery.md)
and [code](codex_recovery/discover29/README.md).

### 2026-12-29 ICT · #0030 · Active mechanism discovery

Direct #29 assumed the capped additive family. Fair same-support Direct
reproduced B 14/20. Matched copies on isolated kind resolved all six DEV
incidents, also soluble by A. Prospective functional panel locked before
seed, 96 cases across eight conditions. B 49 correct, 5 wrong, 42 abstained,
77 probes, identical to one-step enumeration. Native admission learned
max(a*x,u) within the grammar from eight dry-runs. Six live recoveries matched
fresh twins. Verified 1344 masked predictions, independent targets and query
scores, original locks, job and volume status. Archived and removed only
stratus301798560592. Seven pre-existing clusters preserved. No paid API,
Qwen, changes to prior results or EXEC-27. [Report](../../codex/0030_2026-12-29_active.md)
and [reproduction](codex_recovery/active30/README.md).

### 2026-12-29 ICT · #0031 · Algorithmic equivalence and limits of transfer

Read-only forensic replay of #0030. Reconstructed assignment multiplicities,
rational one-test scores and endpoint labels. B, Enum, DRD and the original
Frequency produced identical transcripts on 96/96. Guard #0025 on full
syntax still failed on IDs 63 and 79. Four missing gate curves and one
history exclusion explain the original five errors. Even after all permitted
answers, IDs 63, 71 and 79 have observationally equivalent wrong in-class
alternatives. All-probe checks use evaluator data only.

Froze the diagnostic plan after inspecting failures, before new policy and
scale comparisons. All new results are exploratory. Ran 18 arms × four
budgets over the same 96 records, plus exact depth controls on 84 noiseless
records and finite cost measurements. Corrected a verifier that counted
discarded derivations when retained expressions shared a vector, detected
floating-point ties for A on IDs 37 and 85, and retained both original
and rational traces. Repeated memory profiling with collection before
table construction. The faster scan reproduced B. History helped in the
supported stratum at equal cost. Order-only guidance tied a simpler rule.
Separate stdlib audit, redacted replay, 3,780 finite order checks and clean
copy reproduction passed. No new cluster, API, Qwen, solver edits, protocol
edits or collection. Next investigate observable invariance evidence that
rules out a rival endpoint, with an equally informed direct comparator.
[Report](../../codex/0031_2026-12-29_advantage.md) ·
[Code, inputs and replay](codex_recovery/audit31/README.md).

### #0032 · Conditional Neural Processes và kiểm toán ngân sách · REFINE

B đúng 49/96 và 37/63 ở b=1, còn 65/96 và 50/63 ở b=2. P do evaluator xác định. CNP 74/120, đổi cả tọa độ và đầu ra 75, chỉ đổi đầu ra 96 nhưng trùng nearest. B-MAP 101, affine có thêm giả định 105. Kiểm tra liệu tái tạo chính quan sát làm mất tín hiệu bằng huấn luyện chỉ trên điểm bị che.

### #0033 · Masked conditional recovery · REFORMULATE

Chỉ học trên điểm ẩn cho 54/120, sai 66, Harm 42. Trùng bảng tần suất có điều kiện ở 120 ca, kém 96/120 của nearest. Đổi kích thước context kiểm thử về một không cứu được. Chuyển sang học trọng số của các cơ chế có tham số cục bộ, giữ nhiều giả thuyết cùng giải thích một cửa sổ.

### #0034 · Mixture over response functions · REFORMULATE

EM không xác định ở 12/120 ca. Với phân phối đều khi mất hỗ trợ, đúng 85, Harm 21. Đều từ đầu đúng 101. Hai phân bổ cùng likelihood cho 85 và 83. Học trọng số dùng chung qua hình dạng đường đáp ứng với loss dự đoán điểm ẩn.

### #0035 · Shared shape prior · REFINE

Học hai hệ số đúng 91/120, chỉ học độ cong đúng 103, cố định đúng 106. Hệ số phạt biến thiên đảo dấu khi loại nhóm hằng. Đánh giá quyết định chọn lọc dưới bất định về phân bố và các hàm trùng quan sát.

### #0036 · Robust action probabilities and synthesis · HOLD

Bảo thủ theo lớp quan sát và tập prior đúng 99/120, Harm 9. Cùng 90 quyết định có 4 lỗi như B-MAP và trọng số cố định. Dừng D đủ 5 vòng. Chưa xác nhận ưu thế học máy. Phiên sau kiểm tra tính đa dạng và khả năng bao phủ của lịch sử trước khi huấn luyện.

Kiểm toán #0032–36. Dùng r3valid sau khi báo riêng 12 ca mất hỗ trợ ở toàn bộ nguồn. results5 sai do tích vô hướng boolean. Dùng valid5 từ counts.py đã ép float, kiểm toán viên tái lập cận của 120 ca. diagnostic.txt kiểm tra twin và trần hậu kiểm. Đóng phiên theo D. Không tái huấn luyện trên kết quả xác nhận.

## #0037 · Information bottleneck · REFINE

[Báo cáo](../../codex/0037_2026-12-30_information.md) · [Checkpoint và lệnh tái lập](codex_recovery/learning32/info37/README.md) · [Chỉ thị](../../AUTONOMOUS_RESEARCH.md).

Xong audit DEV, factorial và chuyển giao native. W 106/120, lịch sử 107, meter 118. Fixed 16/32, Curvature 20/32 Harm 1, trượt gate. Direct biết luật và n cùng nội dung 403 đúng 30/32, chỉ chứng nhận 27. Không coi đây là thực thi recovery. Học chưa vượt đối chứng ở cùng rủi ro. Không có worker phiên này. Giữ 12 namespace tạm info37 trên stratus28evidence, danh sách trong info37/created.log. Không chạy lại collector. Tiếp theo thiết kế log intent, retry và ghi xen kẽ có twin độc lập, kiểm khả năng quan sát trước khi thêm learner. Chưa khóa tập mới.


### #0038 · Recovery-aware observation

Kiểm toán 542 sự kiện pilot, kế hoạch và thứ tự retry. Học chọn kênh và fixed first cùng 12/12. Không mở rộng do đạt cận một GET trong setting này. Không xóa tài nguyên. Không chạy Qwen hoặc API trả phí. [Report](../../codex/0038_2026-12-30_observation.md).

### #0039 · Adaptive observation under unknown execution

Đóng #0037–39. Đã khóa trước hai nhóm Service, kiểm toán độc lập 27 trạng thái cuối. GET-first 9/9, POST-first tự hoàn tất 5/9, 4 cần LIST. Không có ưu thế học so với rule và không thay đổi phương pháp đã khóa. [Report](../../codex/0039_2026-12-30_adaptive.md).

### #0040 · Strategic consolidation and contribution audit

Đọc lại báo cáo #0013–39, METHOD, draft, research log và artifact #0037–39. Tách equivalence toán học của Candidate B Active/Enumeration khỏi các lần tie do support nhỏ, thiếu tín hiệu học, baseline dùng cùng representation hoặc metric chưa phản ánh risk/deadline. Tái suy ra 28/36 online và 32/36 hindsight; chênh lệch do quyền biết query tương lai. Tổng hợp các lemma có điều kiện thành timed observation-equivalence/action-feasibility framing nhưng chưa nhận novelty. Literature review và ba phản biện độc lập không ủng hộ learner-centric claim. Chọn Strategy C theo hướng theory-first/method-lean, giữ B làm fallback; không mở vòng method thứ sáu và không chạy thêm episode. [Báo cáo #0040](../../codex/0040_2026-12-30_strategic.md), [blueprint](../../PAPER_BLUEPRINT.md).

## #0045 · 30/12/2026 · Paper 1 · NO-GO API

[Cặp mock và checkpoint](../../codex/0045_2026-12-30_pre_api.md) qua evaluator cả hai nhánh. Worker đã kết thúc. Giữ stratus45-a/b. Không chạy lại. Cần tách danh tính audit và xác minh budget toàn batch qua resume trước khi xin phép API.


## #0046 · 30/12/2026 · Paper 1 · GO có điều kiện, chưa được phép chi tiền

[Báo cáo](../../codex/0046_2026-12-30_pre_api_freeze.md) · [Lệnh](codex_recovery/pre46/README.md). Hai SA và kiểm tra ledger 20 USD đạt trong phạm vi đã khóa. Stub ABA có readback đúng tại rollback nhưng retry thay giá trị ngoài. Chưa chạy production, chưa tạo .pilot46. Không còn worker #0046. Raw /tmp/live46, /tmp/after46 và /tmp/guard46-rehearsal/aba-ours. Giữ nguyên tài nguyên. Không tạo batch thay thế. Chỉ khi được phép, chạy check rồi first, status, kiểm usage và mới chạy rest nếu đã duyệt. Không chạy từ 14/01/2027 UTC. Không mở vòng nghiên cứu mới.


## #0047 · 30/12/2026 · STOP, NO-GO full benchmark

[Báo cáo](../../codex/0047_2026-12-30_paid_pilot.md). 1/8 khởi chạy. Official Original sửa cổng nhưng dừng do cận byte trước submit, thiếu evaluator. Không tự chạy lại hay tiếp tục. Không có worker pilot. Giữ stratus47-official-original, .pilot47/batch.db và raw .pilot47/official-original. 32 usage, chi phí tính theo giá cache 0,0219772 USD, ledger bảo thủ 0,03799 USD trong 2 USD pilot, giữ 6 USD. Không dùng lại launcher #0046. Chỉ đọc status và audit. Bước đề xuất là kiểm tra ngoại tuyến token guard và terminal state, chưa đổi protocol.


## #0048 · 31/12/2026 · Pilot đã dừng · NO-GO full benchmark

[Báo cáo](../../codex/0048_2026-12-31_pilot_repair.md). 8 evaluator và terminal record, 7 kết thúc sạch. Official false cả hai. Recovery 2/8, cả hai từ chối, không rollback thực thi. ABA Ours true nhưng finalize timeout, 1 pending. Giữ nguyên .pilot48/batch.db và .pilot47. 0,2469776 USD đã biết cộng dồn, sổ tính 0,88828 USD gồm pending. Không chạy lại, không giải phóng reservation. Không có worker pilot. Đối chiếu billing trước khi cân nhắc thí nghiệm khác. Kiểm tra offline bằng python3 research/round_04/codex_recovery/pre48/check_saved.py, dùng bản runtime trong episode vì thư mục tạm đã hết hiệu lực.


## #0049 · 31/12/2026 · NO-GO pilot trả phí

[Báo cáo](../../codex/0049_2026-12-31_semantic_conflict.md). Không có worker #49. Không gọi API trả phí, không mở lại #48, giữ nguyên pending 0,4223072 USD. Hai cơ hội rollback trên tám episode, không có external writer cùng recovery. Controlled Kubernetes spec 30 ô hợp lệ, Semantic và Three-way cùng 5/6, khác lỗi. ABA invalid trước quyết định, chẩn đoán riêng. Đã dừng control plane riêng, giữ .pilot49. Từ gốc repo chạy python3 research/round_04/codex_recovery/pre49/report.py để kiểm toán. Chưa tích hợp production. Cần đối chiếu billing, kiểm chứng audit đầy đủ và rehearsal miễn phí overlay settlement trước pilot.

Trong thí nghiệm, đích là spec sau khi loại yêu cầu agent và phát lại chương trình ngoài theo thứ tự, đánh giá lại điều kiện đọc. Chỉ chấp nhận nếu đủ lịch sử, binding, hợp đồng chuyển trạng thái và UID, kiểm tra RV nguyên tử rồi đọc lại. Không suy từ status sang an toàn toàn hệ thống. Không học mới. Semantic sửa đúng dependent, từ chối opaque. Một lần mỗi ô, chưa chứng minh ưu thế tổng thể.

## #0050 · 31/12/2026 · SemanticRecovery STRATUS integration

Recovered on-disk progress from `.pilot50`; did not rerun completed cells. Final schedule: 48 valid rows (8 mechanisms × 6 methods), with one invalid dependent harness attempt retained and six corrected diagnostic rows run separately. A read-only independent auditor recomputed each raw-spec/twin result, checked feed sequence, unique UID, refusal behavior, the race rejection/retry and the four Service rehearsal checkpoints. All checks passed. Semantic: 7/8 correct, 7/8 coverage, zero harm, one provenance abstention. Owner: 7/8 correct, 8/8 coverage, zero harm. No overall advantage established.

STRATUS rehearsal used the real tool/action-stack path and `MockInferenceBackend`: rollback restored Service targetPort while preserving the writer's selector update, and the retry completed. No paid API. Reservation untouched: pending $0.4223072; ledger $0.88828 including pending. `stratus50` remains present but its node exited 255 during boot; no existing cluster was deleted. Inotify restore to 128 needs interactive sudo; current `max_user_instances` remains 1024. Paid pilot NO-GO. [Report](../../codex/0050_2026-12-31_semantic_counterfactual_recovery.md).
