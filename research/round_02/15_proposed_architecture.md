# 15 · Kiến trúc đã xét cho Discovery 4 (không khuyến nghị)

> **Trạng thái: REJECT.** Kill-test cho kết quả ngược với cơ chế trung tâm ([16](16_main_track_readiness_assessment.md)). Giữ lại để ghi nhận thiết kế và lý do bỏ. Chưa triển khai.

## 1. Base paper
- **Đổi từ SkillForge sang RECAP (2611.31258).** SkillForge tối ưu nội dung skill, còn câu hỏi ở đây là summary có giữ đủ thông tin để đổi ý hay không. RECAP có mục tiêu rõ, model 4B và công bố repo.
- **Nhược điểm:** RECAP là preprint. Base peer-reviewed chưa được chọn vì chưa xác minh venue của các ứng viên khác. Đây là điểm trừ so với yêu cầu ban đầu.

## 2. Bài toán
Lịch sử H, summary m, policy cố định π. Với chuỗi quan sát o (và hành động chung), đặt

D(m; o) = KL( π(·|H, o) ‖ π(·|m, o) ).

- **RECAP** (diễn giải): lấy trung bình D trên đoạn tiếp diễn sinh bởi policy đã nén.
- **Đề xuất:** lấy trung bình D trên phân phối probe q(o|H) đặt nhiều khối lượng hơn vào các quan sát *phân biệt được* giả thuyết đang giữ với giả thuyết khác.

## 3. Điều nói được bằng toán
**(a) Phủ mẫu.** Nếu một lớp quan sát xuất hiện với xác suất p mỗi đoạn, cần n ≥ ln 0,05 / ln(1−p) đoạn để thấy nó ít nhất một lần với xác suất 95%.

| p | 0,2 | 0,1 | 0,05 | 0,02 |
|---|---:|---:|---:|---:|
| n | 14 | 29 | 59 | 149 |

**(b) Ví dụ tách biệt.** Hai nguyên nhân A/B, prior q cho A, rồi n quan sát độc lập với likelihood ratio 3. Summary giữ số đếm đạt giá trị Bayes; summary chỉ ghi "nguyên nhân là A" luôn chọn A. Trước khi các quan sát này đến, cả hai đều chọn A nên không phân biệt được bằng hành động.

| q | n | P(đúng), giữ số đếm | P(đúng), chỉ kết luận | Mất mát |
|---|---:|---:|---:|---:|
| 0,6 | 3 | 0,844 | 0,600 | 0,244 |
| 0,75 | 3 | 0,844 | 0,750 | 0,094 |
| 0,9 | 3 | 0,928 | 0,900 | 0,028 |

Mất mát giảm nhanh khi q tăng: càng hiếm khi sai thì càng ít thiệt hại. Đây chính là phản biện về trọng số p ở file 14. Ví dụ này là hệ quả trực tiếp của lý thuyết POMDP, không phải định lý mới.

**(c) Chưa có.** Cận value-loss với số probe hữu hạn cho policy LLM, và tính đóng khi nén lặp lại.

## 4. Thành phần và luồng thông tin
1. **Compactor** sinh N summary ứng viên từ H.
2. **Probe generator** đọc H, liệt kê giả thuyết đang giữ và các giả thuyết khác, rồi sinh K quan sát đúng định dạng công cụ.
3. **Bộ lọc hợp lý** loại probe có xác suất quá thấp theo model sinh. Nếu không có bước này, probe sai phân phối sẽ chi phối điểm số.
4. **Scorer** chạy forward pass của π sau (H, o) và (m, o), tính D có trọng số w(o)=p̂(o)/q(o), cắt ngưỡng.
5. **Selector** lấy summary có điểm thấp nhất, hoặc dùng −D làm reward để huấn luyện.

```
for o in probes(H): t[o] = π(·|H,o)
for m in candidates(H): score[m] = Σ_o w(o)·KL(t[o] ‖ π(·|m,o)) + λ·len(m)
return argmin score
```

## 5. Chi phí và failure modes
- **Chi phí:** K lượt chấm với H đầy đủ và N·K lượt với summary, mỗi lần nén. Prefix cache của H dùng chung được cho K probe.
- **Teacher kém (đã quan sát):** khớp theo H gây hại khi policy với H cũng đổi ý kém.
- **Probe lệch phân phối:** tốn ngân sách summary cho tình huống không xảy ra.
- **Cắt trọng số quá mạnh:** cắt ngưỡng w đưa bias trở lại.
- **Bằng chứng vẫn truy cập được:** cơ chế thừa.

## 6. Khác biệt với bài gần nhất
| | RECAP | SuffiCE | ConMem | KEEPER | Đề xuất |
|---|---|---|---|---|---|
| Đo bằng policy divergence | có | có | không | không | có |
| Probe do ta tạo ra | không | không | có | không | có |
| Nhắm quan sát bác bỏ | không | không | một phần | không | có |
| Dùng cho nén | có | có | không, lưu trữ | có | có |

Điểm mới nằm ở *tổ hợp* cột cuối, và như vậy là mỏng.
