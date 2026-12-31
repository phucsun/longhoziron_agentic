# SUP-1 · năng lực model hay thiết kế? (khoá 26/12/2026 trước khi gọi model)
Phép bổ sung, tách khỏi mọi phép đã khoá. Không dùng tập 397 câu. **Thăm dò**, không dùng để tuyên bố hiệu quả.
**Bộ C (chính), 40 mẫu = 20 cặp tối thiểu, thực thể hư cấu.** Trong cặp chỉ khác MỘT câu; cùng câu hỏi, 4 mảnh, thứ tự, đáp án dự kiến. Kiểu hỏng: E thực thể khác (7), R quan hệ khác (7), M không nói dữ kiện (6). Nhãn đúng theo cấu tạo, không do model gán. Hạn chế: câu mẫu, 5 khuôn, dễ đọc hơn dữ liệu thật.
(Bộ B lấy từ MuSiQue bị bỏ TRƯỚC khi gọi model nào: nhiều bản "đủ" thật ra thiếu câu nêu dữ kiện, câu thay thế lạc đề.)
**Bộ A (phụ), 40 lượt nhận đáp án thật của E2.** Không độc lập với phát triển. Báo riêng.
**Model:** Claude (claude-opus-5-5, effort low), Codex (mặc định codex-cli 0.180.0, effort low), qwen3.5:4b, gemma3:4b, gemma3:12b. Chỉ gemma 4B–12B nói về cỡ model.
**Điều kiện:** ans, evi, dec, code (mã đối chiếu trên đầu ra của dec).
**Chỉ số chính:** độ chính xác cân bằng (BA) khi phán "đủ/thiếu". Kèm precision, recall, F1 với lớp dương = THIẾU, TPR, FPR, AUROC từ p_sufficient, tỉ lệ xếp đúng trong cặp. Riêng ở ans: phán "đáp án được hỗ trợ"; sai→đúng và đúng→sai của trường answer.
**code** (mã trên đầu ra dec, không gọi model): đủ khi mọi bước có giá trị, giá trị nằm nguyên trong mảnh được dẫn, và mảnh đó chứa giá trị của các bước mà bước này tham chiếu (#k).
**Mốc:** luôn nhận, luôn bác, số mảnh, độ dài, điểm BM25, luật "đáp án có trong mảnh".
**Đọc kết quả** (BA, bootstrap theo cặp):
1. Claude và Codex đều ≥ 80 ở một điều kiện mà qwen4b < 65 → **năng lực** là nút thắt với cách hỏi đó.
2. Cả model mạnh < 70 ở mọi điều kiện → bài toán hoặc biểu diễn thiếu thông tin; không đổ cho model nhỏ.
3. Trong cùng một model, dec hoặc code hơn ans ≥ 10 và cận dưới > 0 → **thiết kế** có tác dụng với model đó. So mức tăng giữa model nhỏ và mạnh là tương tác.
4. gemma 12B − 4B ≥ 10 và cận dưới > 0 → cỡ model có tác dụng trong cùng họ.
Đầu ra hỏng: tính là phán sai, báo số lượng. Lượt Codex gọi công cụ: loại, báo số lượng. Chạm hạn mức: dừng, báo phần đã có.
