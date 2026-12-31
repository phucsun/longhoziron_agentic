# Phiên bản đã chạy và sắp chạy (dự án không dùng git, nên dùng bản chụp + SHA-256)
| Thí nghiệm | Mã | Lệnh |
|---|---|---|
| E2 (bắt đầu 26/12 15:17:05) | `snapshot_20261226/parser_pilot/` (e2.py sửa lần cuối 15:22:58, SAU khi E2 khởi động: thêm cờ KEEP, mặc định tắt) | `python3 e2.py e2.jsonl 0 256` |
| B1 | cùng e2.py | `KEEP=1 python3 e2.py e2s.jsonl 0 256` |
| P4, micro, P7, P7 bổ sung, P8 | `snapshot_20261226_v2/arch_pilot/` | hàng đợi tự động, đúng thứ tự này |
- Mô hình: Ollama `qwen3.5:4b`, ID 7f3251fa6878, server 0.40.21, temperature 0, seed 0, num_ctx 16384. Máy: Mac M4 Pro 24GB, Python 3.14.7.
- Dữ liệu: SHA-256 ở `snapshot_20261226/DATA_SHA256.txt`. Mã gốc PARSER: `upstream_parser/`, commit ở COMMIT.txt.
- E2 đã nạp bản mã trước 15:22:58 và bản đó không còn. Bằng chứng tương đương: `replay_e2.py` tái tạo giống hệt mọi câu đã ghi bằng mã hiện tại (nhánh A 166/166 câu; F/G/GF 504/504 kết quả, `replay_fg.py`).
- **Đính chính:** lượng tử là `nvfp4` (4 bit, runner MLX), không phải GGUF Q4. Ollama tự đặt presence_penalty 1,5, top_k 20, top_p 0,95, min_p 0 cho mọi lời gọi không ghi đè.
- Độ nhạy: `snapshot_20261226_v2/sensitivity/`, lệnh `python3 sens.py A`, `B`, `an`, xếp sau P8.
- **Đổi mã thì chạy lại test nào:** run.py/e2.py → test_correctness, replay_e2, replay_fg, trace_check. common.py/p8_closed.py → test_correctness, test_p8_an. p7_*.py, norag.py, gain_read.py → test_correctness (cả chế độ p7). sens.py → sensitivity/test_an.py. Sau đó cập nhật SHA256 và gửi Codex phần thay đổi.
