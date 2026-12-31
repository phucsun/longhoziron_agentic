# E1 · Oracle 2×2 trên PARSER · tiêu chí viết TRƯỚC khi chạy tập chính (26/12/2026)
**Câu hỏi:** PARSER không RL mất điểm ở khâu đọc (agent đọc bỏ sót) hay khâu gom (agent chính dùng sai cái đã có)?
**Loại:** thăm dò, tái lập một phần. Lệch bài: Q4, 16K token (4–5 chunk 4096), agent đọc temperature 0, MuSiQue thay HotpotQA/2Wiki.
**Dữ liệu:** `musique16k_diag.json`, câu 0–39 (3–4 bước, chuỗi thẳng, ngoài 273 câu đã dùng). Dev: 10 câu khác. `*_test.json` không đụng tới.
**Nhánh, cùng câu:** A gốc. B: thêm bằng chứng vàng của mắt xích kế tiếp còn thiếu (câu trích, không kèm đáp án). D: bỏ mọi finding không lấy từ đoạn vàng. E1: chỉ bằng chứng vàng, mỗi lượt một mắt xích (câu). E2: E1 + tiêu đề đoạn. E3: cả đoạn + tiêu đề.
**Chỉ số chính:** khớp chặt (đáp án vàng là chuỗi từ nằm trong câu trả lời; bỏ đáp án phụ ≤ 2 ký tự). Phụ: Sub_EM hai chiều của bài.
**Đọc kết quả:**
- Cổng năng lực: E3 ≥ 0,60. Không đạt → sàn do model chính, không kết luận về kiến trúc.
- Đọc: B − A. Gom: D − A. Danh tính: E2 − E1.
- ≥ +8 điểm và số câu thắng > thua ở kiểm định dấu p < 0,10 → theo nhánh đó. ≤ +3 → bỏ nhánh đó. Ở giữa → chạy thêm câu 40–99.
- n = 40 chỉ đủ thấy hiệu ứng khoảng ≥ 15 điểm. Không gọi là bằng chứng xác nhận.

---
# E1 ở trên: HUỶ trước khi chạy tập chính (Codex lượt 12). Thay bằng E2.
# E2 · Mổ lỗi PARSER trên tập gốc eval_100 (14K token) · viết khi mới có 2/256 câu
**Dữ liệu:** 128 câu HotpotQA + 128 câu 2Wiki của chính bài. **Đây là tập test của bài**: chỉ dùng để chẩn đoán; phương pháp mới phải đánh giá trên câu khác.
**Cổng tái lập:** Sub_EM của A trong ±8 điểm so với T7 (HQA 76,04; 2Wiki 84,38). Lệch: Q4, agent đọc temperature 0, Ollama.
**Phân loại câu A sai** (Sub_EM, theo thứ tự):
1. G sai → trần model hoặc nhãn, không tính cho kiến trúc.
2. G đúng, F đúng → agent chính có đủ nhưng dừng/trả lời sai (điều khiển).
3. G đúng, F sai, GF đúng → thiếu bằng chứng (đọc hoặc hỏi sai).
4. G đúng, F sai, GF sai → nhiễu từ finding lấn át (gom).
**Đi tiếp với khâu nào:** khâu đó ≥ 5% TỔNG số câu và lớn nhất trong 2–4. Mọi khâu < 5% → PARSER ở setting này không còn đủ chỗ để cải tiến; đổi baseline hoặc đổi độ khó.
**Thêm:** tỉ lệ finding bị loại vì chuỗi "unknown" nằm giữa một JSON hợp lệ; tỉ lệ hỏi lặp nguyên văn; tỉ lệ hết lượt; mọi kết quả theo cả thước đo chặt.

**Sửa đổi sau Codex lượt 13 (mới có 9/256 câu, chưa câu nào sai theo Sub_EM):**
- Bảng A/F/G/GF chỉ mô tả hành vi. Nguyên nhân lấy từ kiểm tay mọi câu A sai (`e2_audit.md`), cho phép "chưa rõ". Loại 1 tách thành 1a (F đúng, G sai) và 1b.
- Thước đo chặt chấm từ đáp án gốc, bỏ quy tắc phụ `**` có nhìn nhãn. Báo khoảng Wilson. Ngưỡng 5% chỉ để sàng lọc.
- **Nhánh S** (chạy sau E2): chỉ loại phản hồi khi cả phản hồi là "Unknown", giữ JSON có câu trích. So ghép cặp S − A trên 256 câu. Đáng gọi là cải tiến khi tăng ròng ≥ 3 điểm và kiểm định dấu p < 0,05; ngược lại chỉ ghi là lỗi code nhỏ.
- Sửa Codex: script thật của bài dùng 16 vòng, không phải 128; lệch còn lại là temperature đọc 0 so với 0,7, Q4, thiếu json_repair, context 16K.
