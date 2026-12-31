# 23 · Phương pháp đã phát triển (Phase D–E)

**Trạng thái: không phương pháp nào ở đây đạt chuẩn "core methodological novelty".** File này ghi đặc tả của phương pháp đi xa nhất (vòng 5) để kiểm chứng được và tái dùng được, kèm phần nào là của người khác.

## 1. Bài toán
Câu hỏi `q`, đáp án `y*`, tài liệu chia thành `c_1..c_K`. Agent ghi `m_t ~ π_θ(·∣q, m_{t−1}, c_t)`, rồi trả lời chỉ từ `m_K`. Reward `R` là đúng hay sai. MemAgent (ICLR 2026) phát cùng một advantage cho cả K lần ghi (Eq. 1).

**Câu hỏi:** lần ghi nào làm mất thông tin quyết định?

## 2. Phương pháp: joint-suffix credit
Với reader **đóng băng** ψ:

    Φ_t(m) = p_ψ(y* ∣ q, m, c_{t+1}, …, c_K ở dạng gốc)
    δ_t    = Φ_t(m_t) − Φ_{t−1}(m_{t−1})
    A_t^λ  = Σ_{l≥0} λ^l δ_{t+l}

`Φ_K` là xác suất trả lời đúng từ memory cuối; `Φ_0` là đọc nguyên tài liệu.

**Thuật toán (mỗi câu hỏi)**
1. Lấy G rollout, lưu mọi `m_t^i`.
2. Xếp phần tương lai theo thứ tự muộn trước: `[q, c_K, …, c_{t+1}]` là tiền tố của `[q, c_K, …, c_t]`. Một lượt đọc có KV cache phục vụ mọi `t` và mọi rollout.
3. Với mỗi `(i, t)`: nối `m_t^i`, lấy xác suất `y*`.
4. Tính `A_t^λ`, trừ trung bình nhóm, cập nhật policy bằng loss sẵn có của MemAgent.

Khi suy luận không đổi gì so với MemAgent.

## 3. Tính chất
| Tuyên bố | Điều kiện | Nguồn gốc |
|---|---|---|
| `Σ δ_t = Φ_K − Φ_0`, `Φ_0` không phụ thuộc policy | Reader đóng băng | **Theorem 3.2 của PAIR** 2609.36526, áp vào document stream |
| `λ = 1` không gây chệch | Chunk tương lai không phụ thuộc hành động; hỏng nếu agent tự tìm kiếm hoặc dừng sớm | Input-driven baseline (Mao et al. 1807.02264); MGPO Eq. 8–11 có dạng tương tự |
| `E[−δ_t] = I(Y; m_{t−1}, c_t ∣ m_t, c_{>t}, q) ≥ 0` | Reader Bayes, log score, chỉ đúng theo kỳ vọng | Data processing; suy ra trực tiếp |
| Điểm từng cặp `F(m, c_j)` có thể bằng nhau dù `m` khác nhau, còn điểm chung thì không | Đáp án cần `m` cùng ≥ 2 chunk tương lai | Ví dụ XOR `Y = a⊕b⊕d` |

**Chứng minh dòng 3.** `m_t` sinh từ `(m_{t−1}, c_t)` nên `H(Y∣m_{t−1}, c_{≥t}) = H(Y∣m_{t−1}, c_t, m_t, c_{>t})`. Vậy `H(Y∣m_t, c_{>t}) − H(Y∣m_{t−1}, c_{≥t}) = I(Y; m_{t−1}, c_t ∣ m_t, c_{>t})`.

**Giới hạn của dòng 4.** Đây là điểm mù của `MG_t`, không phải của mục tiêu MGPO. MGPO tối ưu `G_t = G_fact − Φ_t`, trong đó `G_fact` đã chứa kết quả của các bước sau. Khác biệt vì vậy là *phương sai của ước lượng*, không phải mục tiêu.

## 4. Chi phí
- Đọc: một lượt tài liệu cho mỗi câu hỏi, cộng `G·K` lượt đọc ngắn.
- MGPO bản dense cần `K(K+1)/2` ô mỗi trajectory, nhưng họ dùng `G = 1` và chỉ chấm chunk có nhãn. Lợi thế `O(K)` so với `O(K²)` chỉ đúng **trên mỗi trajectory**.

## 5. Chế độ hỏng
1. Ở `t = 1`, mọi rollout chung `Φ_0`; với `λ = 1`, sau khi trừ trung bình nhóm, credit **trùng hẳn** với cách phát đều.
2. `λ < 1` bị chệch vì `Φ` là giá trị "không nén nữa", không phải `V^π`. Hai memory cùng thông tin nhưng khác độ dài có `Φ` bằng nhau, trong khi bản dài dễ gây tràn ở bước sau.
3. Reader yếu trên tài liệu dài làm `Φ` ở các bước đầu nhiễu.
4. Reader đã biết đáp án từ weight thì `Φ` cao dù memory rỗng.

## 6. Giả thuyết kiểm được
- **H1.** Khi cần từ hai chunk tương lai, credit chấm chung khớp giá trị thật hơn credit từng cặp.
- **H2.** Khi chỉ cần một chunk tương lai, hai cách xấp xỉ nhau.
- **H3.** Credit chính xác hơn giúp train nhanh hơn ở cùng tổng compute.

H1 và H2 được thử ở file 25. H3 cần train RL, chưa làm.
