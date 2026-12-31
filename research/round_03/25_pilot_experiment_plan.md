# 25 · Pilot vòng 5: kết quả và phép thử tiếp theo

**Kết luận: joint-suffix credit không đạt tiêu chí ghi trước, nên loại.** Phần khác biệt duy nhất so với MGPO (chấm chung cả phần tương lai thay vì từng chunk) không cho lợi thế đo được.

## Thiết lập
- gemma3:4b, memory tối đa 3 fact, K = 3 chunk, G = 4 rollout. Không train.
- Giá trị thật của `m_t`: trung bình `p(y*)` qua N = 6 lần chạy tiếp độc lập của chính policy.
- Chỉ số chính: Pearson giữa credit và `V(m_t) − V(m_{t−1})` ở t = 1, 2, sau khi trừ trung bình từng nhóm (câu hỏi, bước). CI95 bootstrap theo câu hỏi.
- `himpo` là bản rút gọn, không có retrospective filter. `mgpo` là bản chuyển thể của chúng tôi cho bài chỉ có nhãn cuối, không phải code gốc.
- **Đạt** khi ở 3-hop r(joint) − r(mgpo) ≥ 0,10 và CI loại 0. Ghi trước khi có số liệu so sánh.

## Kết quả
| Credit | 3-hop (20 câu) | 2-hop, đối chứng (14 câu) |
|---|---:|---:|
| Phát đều (broadcast) | **0,65** | **0,61** |
| Chỉ memory (myopic) | 0,20 | 0,38 |
| HiMPO rút gọn | −0,08 | −0,44 |
| MGPO chuyển thể | 0,11 | 0,38 |
| Joint-suffix | 0,14 | 0,40 |
| **Joint − MGPO** | **+0,02 [−0,28; +0,34]** | +0,01 [−0,07; +0,15] |
| Joint − phát đều | −0,52 [−0,78; −0,12] | −0,22 [−0,66; +0,31] |

Split-half của giá trị thật: 0,70 ở 3-hop, 0,40 ở 2-hop.

## Đọc kết quả
- **H1 không được ủng hộ.** H2 khớp dự đoán nhưng không có ý nghĩa riêng khi H1 không đạt.
- **Phát đều tốt hơn ở 3-hop.** Trong pilot này các rollout phân hoá sớm và ít đổi về sau, nên kết quả cuối đã phản ánh gần đúng giá trị từng bước.
- **Chế độ hỏng số 2 ở file 23 xuất hiện thật.** Ở t = 1, 55 memory được chấm "vẫn đủ thông tin" (Φ ≥ 0,5), nhưng 26 trong số đó có giá trị thật dưới 0,5 (thuộc 9 câu). Policy làm mất thông tin ở bước ghi sau; Φ không thấy điều đó.

## Độ mạnh của bằng chứng
- Mẫu hiệu dụng nhỏ: ở mỗi bước chỉ 6/20 câu 3-hop có rollout khác nhau rõ (độ lệch chuẩn > 0,1). CI rộng, nên kết quả nói "chưa thấy lợi thế", **không** nói "hai cách bằng nhau".
- 6/20 câu 3-hop có Φ_0 < 0,5, tức reader sai cả khi được đọc nguyên tài liệu.
- Dữ liệu tổng hợp, một model 4B, không suy ra được hiệu quả khi train RL.
- Máy ngủ nhiều lần khi chạy. Việc này kéo dài thời gian nhưng không gây lỗi ghi nhận nào; 34/34 câu có đủ số liệu.

## Muốn xét lại hướng này thì cần gì
Không khuyến nghị. Nếu làm:
| Mục | Yêu cầu |
|---|---|
| Mẫu | Khoảng 190 câu để nửa độ rộng CI từ 0,31 xuống 0,10 (theo 1/√n); 2–3 giờ mỗi điều kiện trên M4 Pro khi máy không ngủ |
| Baseline | Phát đều, chỉ memory, HiMPO có filter, MGPO code gốc |
| Ablation | Chung và từng cặp; thứ tự chunk; λ ∈ {0; 0,5; 1} |
| Confound | Reader mạnh hơn policy, reader đã biết đáp án, thêm compute, dữ liệu XOR thiên vị |
| Điều kiện dừng | Joint − MGPO < 0,10, hoặc không hơn phát đều |

Script và số liệu: `supporting/pilot_joint_suffix/`.
