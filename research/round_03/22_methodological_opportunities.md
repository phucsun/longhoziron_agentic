# 22 · Các cơ hội phương pháp đã xét

Năm vòng phát triển và phản biện. Tiêu chí loại của vòng 3, 4 và 5 được ghi ra file trước khi có số liệu so sánh.

| Vòng | Cơ chế | Insight | Kết quả | Phân loại |
|---|---|---|---|---|
| 1 | Bật/tắt ngẫu nhiên từng chỉnh sửa skill trong mỗi rollout | Factorial tách được hiệu ứng từng edit | RBC 2610.18427 đã làm đúng vậy | B → REJECT |
| 2 | Chấm skill mới trên log cũ: likelihood ratio, hoặc ghép cặp bằng maximal coupling | Hai skill giống nhau thì rollout dùng chung được | Skill-Pro có ratio; 2611.10809 có maximal coupling và first-switch cho hành động LLM; SPEC-RL tái dùng rollout | B/C → REJECT làm đóng góp chính |
| 3 | Phân xử từng bước tại điểm có và không có skill bất đồng | Skill chỉ có tác dụng nơi nó đổi hành động | TAG 2604.18206 và SelSkill 2606.00510 đã phủ phần lớn; pilot cho headroom 0,0036 < 0,03 | E → REJECT |
| 4 | Chia sẻ kết quả giữa rollout bằng likelihood chuyển memory (stochastic mesh) | Policy chính là transition kernel, nên mật độ chuyển tính được chính xác | Chưa thấy prior làm vậy, nhưng ESS trung vị 1,15/6 ≤ 1,2 | A về novelty, **hỏng về cơ chế** → REJECT |
| 5 | Chấm memory cùng toàn bộ phần tài liệu còn lại ở dạng gốc | Mất mát do nén chỉ thấy được khi biết tương lai | MGPO 2609.37930 đã có phần lõi; phần còn lại xem file 23–24 | xem file 24 |

## Vòng 3 · số đo
Môi trường tìm cốc–rửa–đặt, 3 vật chứa, 165 trạng thái, policy của qwen3.5:4b lập bảng rồi tính giá trị chính xác bằng quy hoạch động (H = 14).
- Skill có ích thật: `wash` 0,030 → 0,416; `openhere` 0,030 → 0,052.
- Phân xử từng bước hơn "chọn tốt nhất theo từng instance" trung bình **0,0036** trên hai skill có ích.
- Chỉnh sửa vô nghĩa vẫn đổi hành vi: câu "giữ thái độ lịch sự" chỉ để lại 35,7% episode không đổi hành động nào (dưới maximal coupling) và hạ giá trị từ 0,030 xuống 0,007.
- Giới hạn: một môi trường, một model, giá trị nền gần sàn. Nó không chứng minh phân xử từng bước vô ích nói chung.

## Vòng 4 · số đo
- 4 câu hỏi × 6 rollout, memory dạng slot, qwen3.5:4b. ESS trung vị 1,15, trung bình 1,42 trên tối đa 6.
- Log-likelihood của memory dưới "cha" thật cao hơn dưới "cha" khác 14,1 nat (trung vị). Cách viết khác nhau (`born` và `born_in`) đủ làm ratio sụp dù nội dung như nhau.
- Dạng văn bản tự do **chưa đo được** (Ollama lỗi giữa chừng). Tiêu chí loại áp dụng trên dạng slot, vốn là dạng thuận lợi hơn.
- Ở 4/24 memory, điểm chấm lại lệch điểm lúc sinh hơn 2 nat, do token hoá lại. Phần này làm số đo kém chính xác hơn nhưng không giải thích được khoảng cách 14 nat.
