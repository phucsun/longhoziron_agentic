# 00 · Trạng thái nghiên cứu (cập nhật 26/12/2026)
Chỉ dẫn hiện hành: `../RESEARCH_DIRECTIVE.md`. Nhật ký chi tiết: `round_04/research_log.md`.

- **Hướng hiện tại:** cải tiến cách agent chính và agent đọc trao đổi bằng chứng trong hệ đọc song song.
- **Baseline:** PARSER 2609.06702 (preprint, code và checkpoint 4B công khai). Claude và Codex (lượt 11, độc lập) cùng chọn. Đối chiếu peer-reviewed: MHM-LRU (NeurIPS 2026), MemAgent và ReMemR1 (ICLR 2026).
- **Nhánh kiến trúc (song song):** `round_04/31_architecture_candidates.md`. Lựa chọn sơ bộ để thăm dò: APR (agent đọc báo mọi đối tượng khớp, không tự chọn). Chưa có thực nghiệm. Phép thử P4, P1, P2 viết sẵn ở `round_04/supporting/arch_pilot/`, chạy sau E2 và nhánh S.
- **Đào sâu sau APR (REVISE):** `round_04/32_beyond_apr.md`. APR nhắm lỗi có thật nhưng hiếm. Ứng viên S (đổi cách đọc khi không còn bằng chứng mới) chỉ là giả thuyết; cổng P5a đã khoá, chạy trên nhánh B1. Codex lượt 17 và 18 xong: REVISE, chưa ưu tiên S làm phương pháp chính.
- **Chọn chiến lược đọc thích nghi: HOLD.** `round_04/33_strategy_selection.md`. Chưa có bằng chứng các cách đọc bổ trợ nhau; chờ P4 rồi mới đo ma trận một bước. P-1 (sổ giả thuyết có nguồn): REVISE.
- **Phân rã lỗi:** `round_04/34_failure_decomposition.md`. 6/100 câu là lỗi hệ thống có nhãn được xác nhận.
- **Chọn parent method:** `round_04/35_parent_method_review.md`. Giữ PARSER làm nơi thí nghiệm, chưa cam kết. Quyết định sau E2 → B1 → P4 → micro → P7 (hàng đợi tự động).
- **Giá trị biên của lượt đọc (C→D): REVISE.** `round_04/36_marginal_reading_value.md`. Đối thủ thật trên HQA/2Wiki là BM25 đoạn không reader; câu hỏi mới: khi nào đọc cho thứ tra cứu không cho được. P8 (khép kín nhỏ) xếp sau P7. Cổng: tập mới phải có top-5 bỏ sót ≥20%.
- **Hàng đợi:** E2 → B1 → P4 → micro → P7 → P8 → độ nhạy (temperature, presence_penalty) → P9 (NoLiMa). Strategic review sau P8, kèm độ nhạy và P9.
- **Phục hồi khi tra cứu hụt: REVISE.** `round_04/37_failure_aware_recovery.md`. Chẩn đoán lỗi đã đông người làm và bằng chứng còn yếu; chờ X2. Sau P9 hàng đợi chạy X2 (cách tra bổ trợ nhau không, có dense) rồi X1 (phương pháp × cấu hình).
- **Thuật toán tìm theo xác suất: REVISE.** `round_04/38_belief_search_algorithm.md`. Bản nháp trùng thuật toán cổ điển; belief qua truy vấn chưa thấy lợi ở 14K. Đã xác nhận: không giúp thứ tự đọc ở 14K. `round_04/39_belief_failure_analysis.md`: **REFORMULATE** sang "đã đủ bằng chứng chưa" (oracle −20 đến −23% chunk, bản rẻ chưa đạt); belief vị trí **HOLD** chờ log 112K của P7.
- **Dừng và giá trị đọc thêm: REFINE.** `round_04/40_stopping_reformulation.md`. Ba tín hiệu rẻ bớt ~18–20% số chunk so với chỉ BM25 trên log (thăm dò; lợi ích là dồn đọc về vòng đầu). Ép trả lời khi hết lượt +3,5 điểm: mốc bắt buộc. ST-1 xếp sau X1; ST-2 khép kín chờ P8.
- **Mổ CLOSE:** `round_04/42_close_dissection.md`. Bỏ như luật dừng; giữ "xem nguồn trước khi nhận đáp án", thử ở DEV-1 (MuSiQue phát triển).
- **Hành động và kết thúc: REFINE.** `round_04/41_actions_and_termination.md`. Một nửa số câu sai strict là lỗi chấm. CLOSE (đóng truy vấn khi đã xem hết đoạn điểm cao) có mã chạy được, chưa có kết quả. AX-1 xếp sau ST-1. Tập xác nhận: 397 câu MuSiQue.
- **B1 xong:** không đạt tiêu chí cải tiến (p=0,13); B1F (sửa lỗi + ép trả lời) 76,6 strict là mốc phải vượt. P5a 1,2% → bỏ S; P6 1,6% → hạ P-1. P4 đang chạy.
- **Cấu hình thực tế:** `supporting/runtime_manifests/`, IMPLEMENTATION_AUDIT mục 9. num_ctx và stop không có hiệu lực trên MLX; so sánh nội bộ chỉ đúng tại cấu hình này.
- **Sai lệch cấu hình đã biết:** presence_penalty 1,5 của Ollama; các số về reader là PENDING tới khi có độ nhạy.
- **Kiểm toán mã (bắt buộc từ 26/12):** `round_04/IMPLEMENTATION_AUDIT.md`. Trước mọi thí nghiệm: test ở `supporting/audit/` phải qua và Codex đọc mã. Vòng 1–3 chưa kiểm lại.
- **Bất đồng đang phân xử:** lợi ích nằm ở danh sách ứng viên (Claude) hay mở nguồn câu trích (Codex). Thiết kế 2×2.
- **Đang chạy:** P4 (E2 và B1 đã xong 256/256). E2: mổ lỗi PARSER trên tập gốc 14K token, `round_04/supporting/parser_pilot/` (`e2.py`, `e2_an.py`, tiêu chí trong CRITERIA.md). Chạy tiếp được: `python e2.py e2.jsonl 0 256`. E1 đã huỷ trước tập chính.

## Đã có kết quả
| Hướng | Kết quả | Quyết định |
|---|---|---|
| A · ghép mắt xích trước khi xoá | 100 câu MuSiQue: ghép 0,25, giữ 0,35, chênh −0,10 [−0,20; −0,01] | Không đạt; bộ giải tất định cũng ngang nhau (59 và 60/100) → loại cơ chế, không loại bài toán |
| B · ghi câu trích, gán chủ thể muộn | Nhận nhầm nhiễu +0,33 | Bỏ cơ chế này |
| C · bỏ sót vì chưa biết quan trọng | Opus 5.5: 0/9 | Bỏ ở setting 20 đoạn |
| Vòng 1–3 | xem 08, round_02/18, round_03/26 | Không hướng nào đạt |

## Chưa chắc
- Lỗi nào chi phối PARSER không RL; số của model Q4 trên Mac có đại diện cho bản gốc không.

## Vướng
- Không truy cập được máy RTX 5060 Ti. Điểm PARSER không RL gần như phẳng theo độ dài (T7), nên chẩn đoán ở 14K trên Mac là hợp lý.
- Ollama có lúc kẹt khi đổi `num_ctx` của cùng model: giữ một giá trị cho mọi lời gọi.

## Bước kế tiếp đáng giá nhất
1) Đọc E2 và nhánh S. 2) Chạy `p4_setreader.py`. 3) Đạt thì chạy 2×2 tới điểm cuối, so với B1f (sửa "unknown" + bắt trả lời khi hết lượt). 4) Lọc nhãn sai trước khi so điểm.
