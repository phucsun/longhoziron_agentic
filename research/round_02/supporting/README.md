# Dữ liệu và script vòng 2

| File | Nội dung |
|---|---|
| `compact_probe.py`, `c.jsonl` | Kill-test Discovery 4: 40 lịch sử × 8 summary, qwen3.5:4b qua Ollama |
| `c_an.py`, `c_an2.py` | Phân tích (`python c_an.py c.jsonl`; cần numpy) |
| `scope_probe.py`, `analyze.py`, `q.jsonl` | Probe Discovery 2, dừng ở 19 kịch bản |
| `split_sim.py`, `split_sim2.py` | Mô phỏng splitting cho Discovery 3 |
| `disc1_toy.py` | Mô phỏng nhỏ do subagent viết cho Discovery 1 |

`c.jsonl`: `wrong` = giả thuyết dẫn đầu sai; `dR/dO/dC/dF` = KL trung bình so với lịch sử đầy đủ trên chuỗi thật ngắn, probe thường, probe bác bỏ, và 8 quan sát kế tiếp; `ok`, `full_ok`, `bayes` = xác suất đặt vào đáp án đúng.
