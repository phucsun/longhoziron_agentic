# 24 · Novelty audit và reviewer simulation (vòng 5)

Không có Codex. Phản biện do một Claude subagent context riêng thực hiện, **không phải external review**. Claude chính đã đọc lại bản gốc của PAIR và MGPO để kiểm chứng hai phản biện nặng nhất. Mô phỏng reviewer không phải bằng chứng về khả năng được nhận.

## Closest prior
| Bài | Đã có gì | Phần còn khác | Đã đọc |
|---|---|---|---|
| **PAIR** 2609.36526 (preprint) | `Q_∅` = reward kỳ vọng nếu **không nén thêm**; hazard trước/sau mỗi lần nén; Theorem 3.2 phân rã tổng mất mát | Dùng rollout để sửa *prompt* nén, không train weight | §3.1–3.2, phát biểu Theorem 3.2 |
| **MGPO** 2609.37930 (preprint) | Chấm memory trước/sau khi ghi trên chunk tương lai; potential shaping; chứng minh không chệch | Chấm từng chunk riêng; cần nhãn cho từng chunk | §2, App. F.1, App. G |
| **HiMPO** 2606.16285 (preprint) | Hiệu log-likelihood của đáp án khi thay memory | Không dùng chunk tương lai | §3.2–3.3 |
| **InfoMem** 2606.03329 (preprint) | Information gain của memory cuối | Tự nêu bước trung gian là future work | Tra theo từ khoá |
| **MaxIM** 2611.12825 (NeurIPS 2026) | Critic có thông tin đặc quyền khi train; phân rã mất mát thông tin tuần tự | Critic chỉ thấy `z_t` | Tra theo từ khoá; subagent đọc §3–4 |
| **RECAP** 2611.31258 (preprint) | KL giữa hành vi khi dùng ngữ cảnh nén và gốc | Đo hành vi, không đo kết quả | Tra theo từ khoá; subagent đọc §4 |
| **Delta-KL** 2611.31621 (preprint) | Chấm memory ghép với đoạn đuôi gốc | Đuôi là quá khứ gần, không phải tương lai | Chỉ subagent đọc |

Nên đọc kỹ trước khi dùng tiếp hướng này: CompactionRL 2607.05378, ReSum 2606.13316, FIAC 2611.09417 (mới xem abstract hoặc snippet).

## Phân loại theo từng thành phần
| Thành phần | Loại | Kết luận |
|---|---|---|
| Potential "không nén nữa" và telescoping | **C** · tương đương toán học với PAIR | Không được nhận là mới |
| Dùng nó làm baseline cho RL | **B/E** · MGPO có cùng khung với potential khác | Không đủ |
| Chấm chung cả phần còn lại thay vì từng chunk | **D yếu** | Chỉ có giá trị nếu thực nghiệm cho thấy khác biệt lớn |
| Đảo thứ tự để cache tiền tố lồng nhau | **E** · kỹ thuật cài đặt | Hữu ích, không phải đóng góp chính |

## Lập luận reject mạnh nhất
> The potential is PAIR's no-further-compression value specialised to a document stream, inserted as a standard input-dependent baseline. At λ = 1 it changes only variance, and at λ < 1 it is biased.

Tôi đồng ý với lập luận này. Muốn lật lại cần **đồng thời**:
1. Phương sai gradient theo từng bước giảm rõ so với bản từng cặp, trên cùng rollout.
2. Lợi thế có ở dữ liệu cần ≥ 2 chunk tương lai và biến mất ở nhóm đối chứng.
3. Thắng ở cùng tổng compute, nhiều seed, có đủ baseline HiMPO và MGPO.
4. Một kết quả PAIR và MGPO không có, ví dụ chặn độ chệch khi `λ < 1` theo ngân sách memory.

## So với các bài đã được nhận
| Bài | Khác biệt về cơ chế so với prior của chính nó | Hướng này |
|---|---|---|
| GiGPO (NeurIPS 2025) | Nhóm so sánh mới, trước đó không ai khai thác | Kém hơn: potential đã có |
| Memory-R2 (NeurIPS 2026) | Chỉ ra so sánh nhóm không công bằng và sửa đúng chỗ đó | Kém hơn |
| MaxIM (NeurIPS 2026) | Mục tiêu information-theoretic riêng cho summary, có critic học được | Kém hơn về phạm vi |
| JitRL (ICML 2026) | Nghiệm đóng, sửa logit thay vì prompt | Kém hơn |

## Kết luận
**REJECT làm đóng góp chính của một bài main track** ở trạng thái hiện tại. Lý do là trùng cơ chế, không phải vì bài toán cũ.
