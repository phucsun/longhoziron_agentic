# #0055 · Tiền lệ có dùng được với controller Kubernetes thật không?

**Kết luận.** Trên audit log của #0053, #0054 sai ở một giả định cụ thể: nó cho rằng mỗi lần ghi đọc trạng thái *ngay trước* nó. Controller thật thường đọc trễ. Với `Deployment.status`, trạng thái ngay trước lần ghi chỉ giải thích 56,35% lần ghi; cho phép trễ tối đa hai phiên bản thì khớp cả 12.622 lần.

Hệ quả là luật "một đầu vào cho hai đầu ra thì loại cả cơ chế" của #0054 chỉ còn dùng được tiền lệ cho 6,8% lần ghi `spec.replicas` và 0,0% lần ghi `Deployment.status`. Vì vậy ý "định giá niềm tin vào hợp đồng" **tạm hoãn**: phải sửa cách biểu diễn phép đọc trước, nếu không sẽ phạt nhầm hàm đúng.

Đây là phân tích thăm dò trên một panel do chính ta tạo, không có protocol khóa trước. API $0; không đụng cluster. Thư mục: `H = research/round_04/codex_recovery/native55/`.

## 1. Current method and remaining limitations
#0054 chứng nhận bằng tiền lệ, mới thử trên mô phỏng nơi mọi lần ghi đọc trạng thái mới nhất. Câu hỏi còn mở: đầu vào có lặp lại ở hệ thống thật không, và lặp lại thì có cho cùng đầu ra không.

## 2. Root-cause analysis

Chỉ tính lần ghi làm đổi trường được đo; đầu vào khai báo gồm Deployment và mọi ReplicaSet của nó.

| Controller ghi | Số lần ghi | Cùng đầu vào nhưng lệch đầu ra đa số | Lặp trong cùng đối tượng | Đầu vào đã gặp ở nhóm workload khác |
|---|---:|---:|---:|---:|
| `ReplicaSet.spec.replicas` | 10.724 | 12 (0,11%) | 0,00% | 93,5% |
| `Deployment.status` | 21.091 | 1.866 (8,85%) | 0,71% | 95,5% |
| `ReplicaSet.status` | 25.897 | 403 (1,56%) | 1,10% | 94,1% |

- **Trong cùng một đối tượng, đầu vào gần như không lặp lại.** Tiền lệ phải đến từ đối tượng khác do cùng controller quản lý.
- **Tỷ lệ 93–96% không suy ra production:** panel chỉ có 0–4 replica và nhiều ca gần giống nhau.
- **Nguyên nhân lệch:** công thức công khai của deployment-controller, không khớp tham số nào, áp lên các trạng thái cũ hơn trong log:

| Trạng thái được phép đọc (`Deployment.status`, 12.622 lần ghi đổi năm bộ đếm) | Khớp |
|---|---:|
| Ngay trước lần ghi | 56,35% |
| Trễ tối đa 1 phiên bản | 99,89% |
| Trễ tối đa 2 phiên bản | 100,00% |
| *Đối chứng:* hiện tại hoặc 2 phiên bản **sau** đó | 58,33% |
| *Đối chứng:* hiện tại hoặc phiên bản thứ 3–4 trước đó | 56,36% |
| *Đối chứng:* thêm cùng số đầu ra lấy từ lần ghi khác | 68,14% |

Hai đối chứng đầu dùng chính đối tượng đó, nên việc nới cửa sổ không tự tạo ra mức khớp. Với `spec.replicas`, công thức trên trạng thái hiện tại đúng 10.712/10.724, và trễ một phiên bản giải thích nốt 12 ca. 12 ca là quá ít để kết luận riêng.

## 3. Proposed architectural improvement
Coi **vị trí đọc** `p_j ≤ j` trong log là ẩn riêng của từng lần ghi: `y_j = f_m(θ_m, s[p_j], u_j)`. Hợp đồng về hàm giữ nguyên; cái được nới là *thời điểm đọc*.

## 4. Why the improvement should work
- Ẩn này được log xác định gần như hoàn toàn: 12.615/12.622 lần ghi chỉ khớp đúng một độ trễ trong cửa sổ.
- Nó riêng từng lần ghi nên khử cục bộ được như `u_j` ở T0.
- Hàm đúng không còn bị coi là vi phạm hợp đồng.

## 5. Mathematical formulation and algorithm
Với cửa sổ `h`: `P_j(θ) = {p : j−h ≤ p ≤ j, ∃u f_m(θ,s[p],u)=y_j}`. Phản thực: `y'_j ∈ {f_m(θ,s'[p],u) : p∈P_j(θ), u khớp}`.

**Phải dùng vị trí, không dùng số phiên bản** (phản ví dụ của Codex): `x=0` ở v1; agent ghi `x=1` thành v2; controller đọc v2, ghi `y=1`. Bỏ write của agent thì v2 không tồn tại. Vị trí trong log thì vẫn có nghĩa: tại đó trạng thái phản thực là `x=0`, nên `y'=0`.

**Giả định chưa kiểm chứng:** lịch đọc và danh sách lần ghi không đổi khi bỏ write của agent. Controller có thể không ghi, hoặc ghi thêm, trong phản thực. Chưa có chứng minh hay cài đặt.

## 6. Experimental evidence
Các luật dùng tiền lệ, chạy theo thứ tự thời gian, chỉ lấy tiền lệ từ nhóm workload khác. Mỗi ô: % lần ghi dùng được / % sai trong số đó.

| Luật | `spec.replicas` | `Deployment.status` | `ReplicaSet.status` |
|---|---:|---:|---:|
| #0054: một mâu thuẫn thì loại cả cơ chế | 6,8 / 0,14 | 0,0 / 14,29 | 2,1 / 0,19 |
| Chỉ loại đầu vào có mâu thuẫn | 83,6 / 0,09 | 18,0 / 12,90 | 70,0 / 0,74 |
| Ít nhất 20 bản ghi, 95% đồng ý | 67,8 / 0,00 | 31,6 / 2,92 | 67,0 / 0,51 |

Ô 14,29% là 1/7 lần ghi. Với `spec.replicas`, công thức một dòng "bằng số replica mong muốn" cũng đúng 99,89%, nên tiền lệ ở đó không hơn quy tắc đơn giản.

**Không phân xử được:** liệu bất đồng có mất khi controller đã lắng hay không. Chỉ 10 đoạn có hơn 1 giây yên lặng, và `readyReplicas` luôn bằng 0 trong panel.

**Lỗi đo đã bỏ:** lần đo đầu cho "sai 801/801" vì tính cả lần ghi không đổi trường được đo. Các số "unchanged" và "same object" trong `measure.txt` không dùng.

**Giới hạn của "100%"**
- Chỉ áp cho năm bộ đếm; 8.469 lần ghi khác chỉ đổi `observedGeneration` nên không nằm trong phép thử.
- `observedGeneration` của chính đầu ra được dùng để chọn phiên bản Deployment.
- Log không cho thấy cache thật của controller. "Đọc trễ" là lời giải thích khớp dữ liệu, chưa phải quan sát trực tiếp.

## 7. Comparison with previous versions
#0054 đặt lỗi vào hàm (`⊥`, giá 1). #0055 cho thấy, ở hai loại lần ghi kiểm được, lỗi nằm ở thời điểm đọc.

## 8. What has been retained, modified and removed
- **Giữ:** T0–T5, T7 trong mô hình của chúng; khoá #0053, #0054 không đổi.
- **Thu hẹp:** T1 cần thêm giả định đọc trạng thái mới nhất. Controller đọc trễ là một dạng "đọc ẩn" mà #0054 không bao phủ.
- **Hoãn:** định giá niềm tin theo bằng chứng. Codex cũng chỉ ra ý này gần Bayes factor và không bảo vệ được đầu vào ngoài miền đã thấy.

## 9. Remaining scientific challenges
1. Lịch ghi phản thực có thể khác lịch thật.
2. `h` lớn làm tăng số đầu ra khả dĩ (trung bình 2,00 ở `h=1`; 2,85 ở `h=2`, trước khi lọc theo `y_j`).
3. `ReplicaSet.status` phụ thuộc pod, mà log không ghi nội dung pod.
4. Cache trễ là hiện tượng đã biết trong Kubernetes. Chưa tìm công trình trùng ý trong phục hồi phản thực, nên chưa nhận tính mới.

## 10. Next concrete method-development iteration
Cài vị trí đọc vào solver, so với #0054 và quy tắc "bằng giá trị mong muốn", khóa trước.
- **Dự đoán:** trên mô phỏng có đọc trễ, #0054 ghi sai ở `b=0`, bản mới không ghi sai khi độ trễ ≤ `h`.
- **Bác bỏ nếu:** coverage không hơn cách đơn giản là đợi hệ thống lắng rồi áp công thức.
- **Cần người dùng cho phép:** phép thử "đã lắng" phải tạo workload mới trên một cluster.

## Core Methodological Contribution
- **Học được gì:** ở controller được đo, thứ phá tính tất định là thời điểm đọc, không phải hàm.
- **Cơ chế:** vị trí đọc là ẩn riêng từng lần ghi; mới ở mức đề xuất có dữ liệu ủng hộ.
- **Tiến bộ khoa học hay engineering:** khoa học về chẩn đoán; chưa có phương pháp mới được kiểm chứng.

## Phản biện Codex
Hai lượt. Lượt 1 tự thiết kế phép đo và cảnh báo pod là biến ẩn. Lượt 2 chạy lại các script, số khớp; xếp lại log theo `resourceVersion` vẫn khớp 12.622/12.622. Điểm quan trọng nhất là phản ví dụ về phiên bản không tồn tại; đã đổi sang vị trí đọc. Phần sửa này **chưa** được Codex kiểm lại.

## Kiểm lại
```bash
H=research/round_04/codex_recovery/native55; A=.pilot53/audit_raw/audit.log.gz
python3 $H/extract.py $A .pilot55/native.jsonl && python3 $H/rules.py .pilot55/native.jsonl
python3 $H/stale.py $A; python3 $H/placebo.py $A; python3 $H/settle.py $A
```
