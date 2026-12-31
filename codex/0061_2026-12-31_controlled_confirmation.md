# #0061 · 31/12/2026 · Xác nhận có kiểm soát: chọn log (E1), nhiều truy vấn (E2), Track C

Chỉ offline. Không dùng API trả phí, không chạm cluster, kernel, ledger hay runtime. Không commit.
- Protocol khóa trước: [PROTOCOL61.md](../research/round_04/codex_recovery/async61/PROTOCOL61.md), khóa ở `lock61.sha256` (kiểm lại: ok).
- Mã: `exp61.py`. Chấm điểm: `analyze61.py` (viết sau khóa, không đổi tiêu chí).
- Track C: [TRACKC61.md](../research/round_04/codex_recovery/async61/TRACKC61.md), `kc_proxy61.py`.

## 1. Current method and remaining limitations
Mang sang từ #0060: SAT trực tiếp cho COMMON-SAFE; IHS cho MINLOG; SCR đã bị bác trên một truy vấn. Còn ba câu hỏi:
- IHS có giữ được tính chính xác và quy mô hay không;
- SCR có thắng SAT trong chế độ nhiều truy vấn hay không (Codex đề xuất);
- workload thật nằm ở vùng nào.

## 2. Root-cause analysis
Xem #0060. Vòng này chỉ kiểm, không đổi cơ chế.

## 3. Proposed architectural improvement
Không có cơ chế mới. Đây là vòng xác nhận.

## 4. Why the improvement should work
Không áp dụng.

## 5. Mathematical formulation and algorithm
Như THEORY60. E2 dùng IDENTIFY cho mọi latch: SAT gia tăng (2n lệnh gọi có assumption) so với SCR dùng chung nới lỏng gốc.

## 6. Experimental evidence (theo tiêu chí đã khóa)

**E1 · MINLOG.** n=20 và n=40, mỗi cỡ 160 instance (4 seed). Seed d của n=40 được chạy lại đủ 40 instance sau khi lần đầu bị timeout bên ngoài giết; timeout ngoài không phải tham số của protocol và seed là tất định.

| Tiêu chí | n=20 | n=40 | Phán quyết |
|---|---|---|---|
| P1: \|S_IHS\| = \|S_ENUM\| khi cả hai xong | 160/160 | 87/87 | **đạt** |
| P2: tỷ lệ xong IHS ≥ ENUM | 160 so với 160 | 160 so với 87 | **đạt** |
| P3: trung vị thời gian IHS < ENUM, trên instance có \|S*\| ≥ 2 | 1 instance | 0 instance | **không đánh giá được**: bộ sinh hầu như không tạo \|S*\| ≥ 2 |
| Không quyết định được (S* không tồn tại) | 92/160 | 107/160 | báo cáo |
| GREEDY dư so với tối ưu | 2/68 | 1/53 | báo cáo |

Hai quan sát:
- Cả 73 instance ENUM hết giờ đều là loại không quyết định được: ENUM phải duyệt hết mọi tập con, còn IHS dừng ngay khi gặp D = ∅.
- Thiết kế bộ sinh (quan sát 40%, hai latch bắt buộc lấy ngẫu nhiên) cho tập tối ưu rất nhỏ. Đây là điểm yếu của protocol đã khóa; tiêu chí giữ nguyên.

**E2 · nhiều truy vấn.** 200 instance.

| Tiêu chí | n=30 | n=60 | Phán quyết |
|---|---|---|---|
| Q1: kết quả trùng | 100/100 | 99/99 (SCR hết giờ 1) | **đạt** |
| Q2 (giả thuyết Codex): trung vị SCR < SAT ở n=60 | SCR 0,021 s, SAT 0,0004 s; SAT nhanh hơn 100/100 cặp | SCR 0,318 s [0,121; 0,974], SAT 0,0009 s [0,0008; 0,0010] | **bác**: SAT nhanh hơn 99/99 cặp, kiểm dấu p ≈ 3·10⁻³⁰ |

**Track C.**
- Trên trace DeathStarBench có sẵn: 0/135 lần đọc store là mơ hồ khi δ ≤ 1 s; khi δ = 10 s là 63/135 (cận trên theo store).
- Chưa có bằng chứng workload thật nằm trong vùng khó.

**Hạn chế cài đặt.** SIGALRM không ngắt được lời gọi SAT đang chạy trong mã C. Trên toàn bộ 320 instance E1, thời gian tối đa của một phương pháp là 20,0 s, nên CAP được tôn trọng. Lần chạy đầu của seed d bị timeout ngoài 3000 s giết mà không có output. Lần chạy lại tốn 486 s thời gian phương pháp, không instance nào vượt CAP. **Nguyên nhân của lần chạy đầu chưa xác định**: có thể do tranh CPU với các tiến trình khác lúc đó. Kết quả hai lần không so được, vì lần đầu không in gì. Kết quả ở `results61.sha256`.

## 7. Comparison with previous versions
- Kết quả #0060 được xác nhận độc lập bằng seed mới: IHS chính xác; SAT thắng SCR.
- Thêm: SAT thắng cả trong chế độ nhiều truy vấn.

## 8. What has been retained, modified and removed
- **Giữ:** IHS và SAT.
- **Bỏ hẳn:** SCR như một bộ giải hiệu năng.

## 9. Remaining scientific challenges
- P3 chưa đánh giá được.
- Chưa có workload khó.

## 10. Next concrete method-development iteration
Chuyển sang #0062: hợp nhất, phản biện đối kháng và strategic review. Không mở thực nghiệm mới.

## Core Methodological Contribution
Không có cơ chế mới. Bằng chứng xác nhận lại rằng giá trị thuật toán nằm ở bài toán Σ₂ (chọn log), không nằm ở việc giải nhanh từng truy vấn chứng nhận.
