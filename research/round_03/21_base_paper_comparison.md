# 21 · So sánh base paper (Phase C)

Tiêu chí: đã qua peer review ở main track, bài toán có ý nghĩa, cơ chế đủ rõ để viết lại bằng công thức, có baseline, và có thể thử nhỏ trên RTX 5060 Ti 16 GB hoặc MacBook M4 Pro 24 GB.

| Base paper | Luồng thông tin | Mục tiêu | Giả định lộ ra khi viết công thức | Tín hiệu bị bỏ | Hợp phần cứng |
|---|---|---|---|---|---|
| **MemAgent** 2507.02259, ICLR 2026 oral | `m_t ~ π(·∣q, m_{t−1}, c_t)`, trả lời chỉ từ `m_K` | Multi-Conv DAPO: `Â_{i,j,t} = R_i − mean(R)` (Eq. 1), dùng chung cho mọi lần ghi | Mọi lần ghi trong một rollout đáng nhận cùng credit | Trainer giữ toàn bộ `c_{t+1:K}` nhưng không dùng để chấm `m_t` | Tốt: mô phỏng được bằng model 4B |
| **MEM1** 2506.15841, ICLR 2026 | Như trên, có thêm hành động tìm kiếm | PPO, reward kết quả cuối | Critic học được mất mát do nén | Quan sát đã xoá vẫn còn trong trainer | Trung bình: cần môi trường search |
| **SkillOpt** 2605.23904, NeurIPS 2026 spotlight | Trajectory → LLM đề xuất edit → gate trên held-out | Tăng ngặt điểm trung bình | Chênh lệch một lần chạy là tín hiệu thật | Vector repair/regression theo task | Tốt, nhưng không gian đã chật |
| **Skill-Pro** 2602.01869, ICML 2026 spotlight | Log cũ → importance ratio → chấp nhận skill mới | `J(ω*) > 0` với `Â_t = G_t − R̄` | Hành động của skill mới đã có trong log | Hành động chưa từng xuất hiện trong log | Tốt |
| **GiGPO** 2505.10978, NeurIPS 2025 | Gộp rollout tại anchor state trùng nhau | `A = A^E + ω·A^S` | State lặp lại nguyên văn | Giá trị giữa các anchor kề nhau | Cần train RL thật |

## Hai lỗ hổng của Skill-Pro (Claude suy ra từ Eq. 6, chưa đối chiếu code)
1. **Mốc so sánh lệch.** Skill giữ nguyên có ratio bằng 1, nên `J` bằng trung bình `Â`, không nhất thiết bằng 0. `J > 0` vì vậy không đồng nghĩa "tốt hơn skill cũ".
2. **Mù với hành động mới.** Log không chứa hành động đó thì ratio không ghi nhận được lợi ích của nó.

Đây là lỗi sửa được bằng thay đổi nhỏ (đổi mốc), nên không đủ làm đóng góp chính.

## Chọn: MemAgent
**Lý do.** Là oral ở ICLR 2026 và có dòng bài kế tiếp đang dùng làm baseline. Bài toán có một cấu trúc hiếm trong agent RL: **dòng chunk không phụ thuộc hành động**, nên có thể thay phần tương lai bằng bản gốc mà không phải mô phỏng môi trường.

**Nút thắt.** Với K lần ghi và một bit kết quả, credit phát đều không phân biệt được lần ghi làm mất bằng chứng với các lần ghi vô can. GiGPO, RTMC, CRBC cần state trùng nhau; memory viết bằng văn bản gần như không trùng.

**Tính chất cấu trúc dùng được**
1. *Exogenous*: `c_{t+1:K}` cố định khi biết đề bài, nên đưa vào baseline không gây chệch.
2. *Mất là mất hẳn*: cho trước các chunk, `m_{t+1}` chỉ phụ thuộc quá khứ qua `m_t`, nên thông tin đã rơi khỏi memory không quay lại, trừ khi xuất hiện lại trong chunk sau.
3. *Có trần tính được*: cho đọc bản gốc phần còn lại thì biết `m_t` còn đủ để trả lời hay không.
