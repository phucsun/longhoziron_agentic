# #0058 · 31/12/2026 · Phân loại theo họ hàm và phục hồi phản thực từ log factual thiếu

Chỉ offline. Không API trả phí, không chạm cluster, kernel, ledger, EXEC-27, runtime hay protocol đã khóa. Không commit.
Lý thuyết: [THEORY58.md](../research/round_04/codex_recovery/async58/THEORY58.md). Mã: `research/round_04/codex_recovery/async58/` (`dich58.py`, `hid58.py`, `adv58.py`).

**Cập nhật sau:** Codex lượt 1 được chạy lại thành công trong #0059 (`async58/codex/turn1.md`). Codex độc lập tìm ra dichotomy M/L và Karr, đồng thời bổ sung điều kiện chữ nhật, DP-đầy đủ và tham số h+w. Phản biện được xử lý trong #0059.

**Lúc viết bản này: chưa có phản biện Codex.** Lượt 1 đã khởi chạy nhưng thoát rc 1: tài khoản Codex hết hạn mức tới 30/01/2027 (stderr: "You've hit your usage limit"). Không có câu trả lời nào để đối chiếu. Mọi kết luận dưới đây chỉ dựa trên chứng minh của Claude và kiểm bằng máy với oracle vét cạn do Claude viết. Oracle này độc lập với thuật toán nhưng không độc lập với cách Claude hiểu mô hình.

## 1. Current method and remaining limitations

Phương pháp hiện hành là #0057:
- L1 (log đầy đủ ⇒ thế giới là tích các lựa chọn đọc);
- lan truyền cộng khử biến hoặc SAT trên vùng còn bất định;
- T4 (hàm đơn điệu ⇒ lo/hi chính xác).

Hai hạn chế còn mở:
- (a) chưa biết lớp hàm nào ngoài hàm đơn điệu là tractable;
- (b) toàn bộ #0057 giả định log factual đầy đủ.

## 2. Root-cause analysis

- **(a):** lan truyền tập giá trị là trừu tượng phi quan hệ. Nó mất tương quan giữa các nút, nên sai ở XOR(q1,q2) có hai latch độc lập.
- **(b):** L1 đúng chỉ vì mỗi giá trị factual cố định cắt các lựa chọn đọc *cục bộ*. Khi một giá trị factual bị ẩn, ràng buộc từ quan sát lan ngược qua nút ẩn và ghép các lựa chọn với nhau.

Nguyên nhân gốc của tính dễ giải là *tính đầy đủ của log*, không phải họ hàm (Định lý H).

## 3. Proposed architectural improvement

Tách bộ giải thành hai tầng:
1. **Tầng ngoài, theo cấu trúc ẩn.** Liệt kê phép gán cho các latch ẩn *bị ràng buộc và chưa xác định* (Hc, k nút). Mỗi phép gán khôi phục cấu trúc tích của L1.
2. **Tầng trong, theo clone của cơ chế.** Bao affine Karr nếu F ⊆ L. Hai lượt lo/hi nếu F ⊆ M. ve57 cho trường hợp còn lại.

## 4. Why the improvement should work

- **Tầng ngoài:** khi đã gán giá trị Hc, mọi nút quan sát và nút trong Hc có cha đã biết, nên cắt cục bộ được. Nút ngoài O ∪ Hc không ảnh hưởng tới quan sát nào.
- **Tầng trong:** tọa độ là hàm affine nên hằng trên S khi và chỉ khi hằng trên aff(S). Ảnh affine giao hoán với phép lấy bao affine.

## 5. Mathematical formulation and algorithm

Xem A1, Định lý D, H, S trong THEORY58.

```text
IDENTIFY_INCOMPLETE(C, C', obs):
  Hc ← tổ tiên ẩn của nút quan sát;  Fwd ← lan truyền factual
  for σ ∈ ∏_{h∈Hc} Fwd(h):                       # 2^k với k = #{h: |Fwd(h)|>1}
     cắt phương án: nút j ∈ O∪Hc giữ a với f_a(cha) = y_j
     nếu nút nào rỗng: bỏ σ
     out ∪= CC_SOLVE(C' cắt)                      # KARR | LOHI | ve57 theo clone
  return out
```

Các kết quả:
- **Định lý D.** Với log đầy đủ, θ biết: F ⊆ M hoặc F ⊆ L ⇒ P; các trường hợp còn lại ⇒ coNP-đầy đủ.
- **Định lý H.** Với log thiếu: coNP-đầy đủ ngay với F = {id} (truy vấn hai latch) hoặc F = {id, NOT} (truy vấn một latch), fan-in 1, δ=1.
- **Định lý S.** Phân rã chính xác, chi phí O(2^k·T_CC).
- **Cận dưới (phác thảo, chưa viết chặt).** Gadget H dùng k = số biến SAT + O(1), nên không có 2^{o(k)}·poly dưới ETH.

## 6. Experimental evidence

Kiểm bằng máy, phát triển (không có protocol khóa trước; đây là kiểm đúng đắn, không phải xác nhận):

| Phép thử | Quy mô | Sai |
|---|---|---|
| Karr, F affine (đọc trùng, hằng, ≤3 phương án) | 245.818 nút | 0 (lan truyền: 11.920) |
| lo/hi, F đơn điệu | 242.807 nút | 0 |
| Định lý S, ba họ, lõi karr / lo-hi / vét cạn | 522.198 nút | 0 (bỏ qua quan sát: mất duy nhất 147.609) |
| Định lý S đối kháng (đọc trùng 0,6, fan-in 3, log mâu thuẫn 20%) | 65.948 nút | 0 lệch tập, 0 lệch rỗng |
| Gadget H (monotone 3SAT, lõi chuồng bồ câu) | 16.197 instance, 1.625 UNSAT | 0 |

**Chưa kiểm:**
- Gadget H và chiều khó của D *trong ngữ nghĩa bất đồng bộ đầy đủ*; mới kiểm trên mức CC.
- Hiệu năng Định lý S trên log thiếu sinh từ `gen57`.

## 7. Comparison with previous versions

- #0057 chỉ có T4 (M). #0058 thêm L, và chứng minh rằng M, L là hai vùng tractable duy nhất (mức CC).
- #0057 không xử lý log thiếu. #0058 có thuật toán chính xác cùng cận khó.

## 8. What has been retained, modified and removed

- **Giữ:** L1, T2, T4, ve57.
- **Sửa:** L1 trở thành trường hợp k = 0 của Định lý S.
- **Bỏ:** giả thuyết "tractable do họ hàm" cho log thiếu.

## 9. Remaining scientific challenges

1. Nhúng chiều khó D cho mọi F ⊄ M∪L vào mô hình bất đồng bộ.
2. Tham số mịn hơn k: treewidth của đồ thị cặp trên Hc. Viết chặt cận ETH.
3. θ chưa biết. Đây là lựa chọn toàn cục, và T4 đã sai trong trường hợp này.
4. Chính sách thích nghi với log thiếu. Nên đo giá trị thông tin theo k, nghĩa là đọc thêm log nào thì giảm k.
5. Bằng chứng workload: k thực tế bằng bao nhiêu trên trace k8s và STRATUS có sẵn.

## 10. Next concrete method-development iteration (#0059)

- Thay liệt kê 2^k bằng khử biến trên đồ thị cặp ẩn (tham số treewidth). Viết chứng minh và prototype.
- Nối Định lý S vào `gen57`, thêm chế độ ẩn log có kiểm soát. Protocol khóa trước, baseline là SAT trực tiếp trên mã hóa log thiếu, ve57 (bỏ qua ẩn) và vét cạn.
- **Phụ thuộc Codex:** vai oracle độc lập và reviewer đang bị chặn tới 30/01/2027.

## Core Methodological Contribution

- **Học được về khoa học:** tính dễ giải của recovery phản thực bất đồng bộ đến từ tính đầy đủ của log, không từ họ hàm. Với log đầy đủ, ranh giới là Post (M/L). Với log thiếu, mọi họ đều khó, ngay cả copy.
- **Hạn chế kiến trúc nhắm tới:** bộ giải #0057 bỏ qua cấu trúc ẩn.
- **Cơ chế đã phát triển:** bộ giải hai tầng (cấu trúc ẩn × clone), chính xác, FPT theo k. Kèm cận khó.
- **Khác công trình gần nhất:**
  - Định lý D là hệ quả của Post, Karr / Müller-Olm–Seidl (POPL 2004) và Müller-Olm–Rüthing (ESOP 2001, constant propagation không vòng coNP-hard). **Không nhận là mới.**
  - Định lý H, S là áp dụng chuẩn: suy luận ẩn khó, liệt kê separator. Phần riêng là xác định ranh giới đúng cho mô hình đọc bất đồng bộ.
- **Tiến bộ khoa học hay engineering:** có tiến bộ khoa học ở mức *giới hạn* (điều kiện B, cần viết chặt và kiểm trong ngữ nghĩa đầy đủ). Chưa có đóng góp thuật toán bảo vệ được trước reviewer A*. Chưa có phản biện Codex.

## Strategic review sau vòng

- Hướng còn giá trị là Track B.
- Rủi ro lớn nhất: phần dương (Định lý S) có thể bị xem là liệt kê tầm thường. Cần tham số treewidth cùng bằng chứng k nhỏ trên workload thật.
- Blocker thật: thiếu Codex cho vai oracle và phản biện, theo quy tắc bắt buộc của CLAUDE.md.
