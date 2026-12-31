# LongHorizonAI — Báo cáo kiểm toán tiến độ nghiên cứu

**Ảnh chụp trạng thái ngày 28/12/2026, khoảng 06:55–06:58, giờ Việt Nam.** Bản tổng hợp kiểm toán chỉ đọc của Codex. Số liệu dưới đây thuộc lần kiểm tra đã báo cáo, không tự cập nhật theo dữ liệu về sau.

## Tóm tắt bàn giao

**EXEC-26 là vòng xác nhận gần nhất đã hoàn tất. EXEC-27 mới có 7/32 cơ chế đủ nhánh.** Thiếu 25 cơ chế TGTA sau 50 lỗi gọi model. Dữ liệu còn trên đĩa. Ba tệp chấm xác nhận đều ghi lỗi từ trước lần cập nhật dữ liệu cuối.

| Hạng mục | Trạng thái |
|---|---|
| Parent method | STRATUS |
| Phương pháp | v5b, tìm chương trình đối thủ có đích |
| EXEC-26 | Đạt H1, H2, H3, H5. Trượt H4, H6 |
| PROG ban đầu | 96/96, trong đó 32 h0 |
| IND3 và DIV | Mỗi nhánh 32/32 |
| TGTA | 7/32, còn thiếu 25 |
| Chương trình đã sinh | 245/320, gồm cả ứng viên không khớp |
| Phân tích xác nhận EXEC-27 | Chưa có kết quả hợp lệ |
| Tác vụ sinh dữ liệu đã biết | Kết thúc 04:33:46 ngày 28/12 |
| Giới hạn kiểm tra | Không truy cập được danh sách tiến trình toàn máy |

## 1. Bài toán và hạn chế của phương pháp hiện tại

**Counterfactual Recovery for Long-Horizon AI Agents under Uncertain Environment Dynamics.**

Agent cần đưa hệ thống về trạng thái đáng lẽ sẽ tồn tại nếu bỏ các ghi của agent và để những bên khác tiếp tục vận hành theo cơ chế thật. Ví dụ, khi agent nhập sai tồn kho, hoàn tác số lượng chưa chắc khắc phục được các quyết định giá và nhập hàng phát sinh sau đó. Quay về ảnh chụp ban đầu còn có thể xóa giao dịch hợp lệ.

STRATUS sử dụng lịch sử hành động và rollback theo stack. Khi nhiều bên cùng ghi, trạng thái quá khứ có thể khác trạng thái phản thực cần đạt. Baseline snapshot trong dự án là một mô phỏng của cơ chế này. Kết quả trên simulator không đại diện cho toàn bộ hệ thống STRATUS triển khai thực tế.

```mermaid
flowchart TD
 A[Agent thực hiện hành động] --> B[Lưu thông tin rollback]
 B --> C[Môi trường tiếp tục vận hành]
 C --> D{Phát hiện lỗi?}
 D -->|Không| A
 D -->|Có| E[Truy xuất lịch sử]
 E --> F[Rollback theo stack]
 F --> G[Khôi phục trạng thái liên quan]
```

## 2. Phân tích nguyên nhân gốc

- **Không gian giả thuyết thiếu luật thật.** Nhiều chương trình có thể cùng giải thích nhật ký và cùng sai khi bỏ hành động agent.
- **Biểu diễn bất định quá thô.** 1.531/1.561 ô còn sai của EXEC-26 thuộc nhóm có ký hiệu chưa biết ⊤. Một giả thuyết có thể phủ quyết cả nhóm.
- **Luật trội thua đa số.** Trong 10 nhóm đa số đúng và luật trội sai, 9 nhóm liên quan tới phủ quyết. Trên 153 nhóm chưa nhất trí và không chứa ⊤, đáp án phổ biến nhất chiếm trung bình 90% phiếu. Đa số trùng chương trình gốc ở 88% nhóm. Tần suất này chưa được hiệu chuẩn thành xác suất.
- **Khả thi toàn cục.** Phân tích sau xác nhận tìm thấy 101/240 trạng thái theo thành phần và 87/240 theo nhóm đọc–ghi không khớp một R(τ) chung trong phép kiểm đó. Sáu ca vi phạm bất biến còn liên quan đến cơ chế giả định tự sinh trạng thái không hợp lệ.
- **Vòng phản hồi thiếu bằng chứng hiện tại.** Trên sáu cơ chế phát triển, chỉ dùng lịch sử đạt 59,5%. Sau khi sửa ở vết đầu rồi chấm vết sau đạt 88,1%. Tích lũy qua nhiều vết đạt 99,6%. Chưa tách riêng hiệu ứng trên EXEC-26.

## 3. Kiến trúc đã đề xuất và phần đã triển khai

```mermaid
flowchart LR
 A[STRATUS] --> B[EXEC-9 đến 12<br/>Sinh chương trình]
 B --> C[EXEC-13 đến 17<br/>Tập giả thuyết và sửa từng ô]
 C --> D[EXEC-18 đến 23<br/>Phụ thuộc và thời điểm bù]
 D --> E[EXEC-24 đến 26<br/>Quyết định dưới bất định]
 E --> F[v5a<br/>Chương trình có lỗ]
 F --> G[v5b và EXEC-27<br/>Đối thủ có đích]
```

```mermaid
flowchart TD
 A[Nhật ký D] --> B[LLM sinh h0]
 B --> C{Khớp nhật ký?}
 C -->|Không| D[Phản hồi mâu thuẫn]
 D --> B
 C -->|Có| E[Chạy lại khi bỏ ghi của agent]
 E --> F[Trạng thái phục hồi của h0]
 E --> G[Lần gọi có đầu vào đổi]
 F --> H1[IND3 độc lập]
 F --> H2[DIV đa dạng]
 F --> H3[TGTA đối thủ có đích]
 G --> H3
 H1 --> I[Kiểm tra ứng viên từng nhánh]
 H2 --> I
 H3 --> I
 I --> J[Kho giả thuyết riêng từng nhánh]
 J --> K[Đo bất đồng theo ô và lần gọi]
 K --> L[Xếp hạng rủi ro]
 K --> M[Chọn lần gọi cần hỏi]
 L --> N[Sửa hoặc từ chối]
 M --> O[Hỏi môi trường giả lập]
 O --> P[Chạy lại]
 P --> Q[Đánh giá]
 N --> Q
 T[Luật thật] -.-> O
 T -.-> Q
```

IND3, DIV và TGTA là ba nhánh so sánh. Mỗi nhánh dùng chung h0 và có kho ứng viên riêng.

| Thành phần | Chức năng và trạng thái | Mã liên quan |
|---|---|---|
| Simulator và replay | Sinh sự kiện, tính trạng thái phản thực, đã dùng qua nhiều EXEC | exec*.py, cham.py |
| Sinh chương trình | Suy luận quy luật bên ghi, sửa h0 tối đa ba vòng | it_ct.py, goi.py, exec9.py |
| Kiểm tra nhất quán | Đối chiếu ghi dự đoán với nhật ký, phản hồi sai lệch | doi.py |
| Suy luận ký hiệu v5a | Biểu diễn miền giá trị cho lỗ chương trình, đã thử DEV | may.py, noi.py |
| Phụ thuộc | Tìm lần gọi có đầu vào đổi khi bỏ agent | quyetdinh.py |
| Sinh đối thủ | IND3 và DIV đủ dữ liệu, TGTA xác nhận một phần | doi.py |
| Rủi ro và độ phủ | Chấm bất đồng, đa số, nhất trí và xếp hạng | chamdoi.py, hoi.py |
| Hỏi bổ sung | Chọn trước lần gọi rồi dùng ghi thật trong mô phỏng | hoi.py |
| Hoán vị | Kiểm tra định vị lỗi so với ngẫu nhiên | doichung.py |

Các cơ chế sửa từng ô, nhóm đọc–ghi, thời điểm bù và luật trội đã có mã và thực nghiệm. Tìm đối thủ tối ưu theo độ dài mô tả, tìm đầy đủ không gian chương trình tổng quát, bảo đảm khả thi toàn cục và hỏi môi trường thật chưa được chứng minh hoặc triển khai đầy đủ.

## 4. Vì sao cơ chế đối thủ có thể có ích

Nếu không chương trình nào khớp D, mâu thuẫn quan sát được có thể trả về cho bộ sinh. Nếu chương trình khớp D nhưng sai phản thực, nhiều mẫu độc lập vẫn có thể lặp lại cùng lỗi. TGTA cho model thấy mọi lần gọi có đầu vào đổi, kể cả khi h0 dự đoán đầu ra giữ nguyên. Các danh sách trước bỏ sót 8/27 lần gọi sai của h0 trên DEV.

Giả thuyết đang kiểm tra là buộc ứng viên đổi kết quả phục hồi cuối giúp định vị lỗi. Khác biệt trung gian có thể bị ghi đè. Một đối thủ khác h0 cũng có thể tự sai, nên số đối thủ sinh được chưa chứng minh hiệu quả phục hồi.

## 5. Công thức và thuật toán

Gọi s₀ là trạng thái ban đầu, E là chuỗi sự kiện, D là nhật ký và h* là cơ chế thật. R_h(0) là trạng thái cuối khi chạy lại E với cơ chế h và bỏ mọi ghi của agent. Đích là **R_h*(0)**.

- V(D) = {h thuộc H và khớp mọi quan sát trong D}.
- Ô k được xác định trong H nếu mọi h thuộc V(D) cho cùng R_h(0)[k]. Bảo đảm đúng cần h* thuộc H và tập nghiệm không rỗng.
- Đối thủ h' thuộc V(D) phải cho R_h'(0) khác R_h0(0).
- Proposal định nghĩa C_k(a) = min L(h) trên các h thuộc V(D) có R_h(0)[k] = a. Khoảng cách giữa hai chi phí thấp nhất dùng để xếp hạng độ tin cậy.
- EXEC-27 thực tế sinh hữu hạn ứng viên bằng LLM rồi đo bất đồng. Chưa thực hiện tối ưu đầy đủ C_k(a). Hết ngân sách tìm kiếm không chứng minh đáp án duy nhất.

## 6. Bằng chứng thực nghiệm từ EXEC-9 đến EXEC-27

XN là thí nghiệm có tiêu chí khóa trước. DEV là phát triển hoặc phân tích trên dữ liệu đã xem. Oracle dùng thông tin đặc quyền. Kết quả âm hợp lệ khác với đầu ra lỗi. Không so ngang tỷ lệ giữa các tập và metric khác nhau.

| EXEC | Baseline | Phương pháp | Số liệu và quyết định |
|---|---|---|---|
| 9 | DIRECT_H | PROG_H | N=480 cùng đúng 5/5, giảm 64% token ra, tổng gần ngang. XN đạt a+b |
| 10 | Một chương trình | Đồng thuận | Đồng thuận đúng 36/36, bất đồng đúng 0/4, chỉ một seed bất đồng. XN đạt G |
| 11 | Khớp lịch sử | Cảnh báo và tổng quát | A phát hiện 3/4 lỗi, chưa phân định. B2 đạt 598/700 = 85,4%, trượt 90% |
| 12 | DIRECT | PROG và chứng chỉ | Token L3/L1 = 5,9. Sai 30/108 ca không cờ. XN ủng hộ dự đoán token, trượt X |
| 13 | Own replay | Tập F1 | Nhận 160/800, sai 0 so với 82 nhận, sai 4. XN đạt K1–K3 |
| 14 | F1 và một nghiệm | F2 tập | DEV nhận 301, sai 1 so với một nghiệm nhận 703, sai 115 |
| 15 | F1 và F2 một nghiệm | F2 tập | Nhận 40/240, sai 3 so với 110 nhận, sai 24. XN trượt L1, đạt L2–L3 |
| 16 | F3 một nghiệm | F3 tập và miền | DEV số nhận/sai lần lượt 703/115, 326/3 và 81/1. Còn đánh đổi độ phủ |
| 17 | Không suy luận, một nghiệm, tập | F4 từng ô trong miền | Đúng 1.540/3.169 = 48,6%, sửa sai 0/1.540 nhưng chứng nhận sai một ô. XN đạt M1–M4 |
| 18 | Không mở rộng | Mở rộng tập và miền | DEV 18b trên E15 tăng 18,0% lên 26,4%, sửa sai 2/813 |
| 19 | Một nghiệm có cổng | Giữ tập | DEV E15+E17 tham chiếu phủ 47,28%, sai 0,169%. Một nghiệm gan=0,3 phủ 58%, sai 1,95%. Cổng từ chối quan trọng |
| 20 | Không suy luận, một nghiệm | Chọn thời điểm bù | DEV E17 120 ca, gỡ 16,7% không suy luận, miền 39,8%, tập 57,4%, một nghiệm 71,1% với 6 vi phạm |
| 21 | Từng ô | Theo thời điểm | DEV E15 miền 45,0% và 23 vi phạm so với 34,7% và 0. Đổi độ phủ lấy an toàn |
| 22 | Từng ô và đồng ghi | Theo thành phần | DEV miền 46,0% và 29 vi phạm so với 46,2% và 0. Cơ sở cho EXEC-23 |
| 23 | Từng ô, đồng ghi | Theo thành phần | 240 ca, từng ô 51,4% và 44 vi phạm, đồng ghi 45,4%, thành phần 51,9% và 0. XN đạt C1–C5 |
| 24 | f5c sớm nhất | Oracle thời điểm | 40,8% so với 40,9%. Dư địa 0,1 điểm trong họ này |
| 25 | f5c, một nghiệm, đa số | Luật trội | DEV3 120 ca, trội 46,9% so với 33,0%, 46,7%, 48,4%. Chưa thắng đa số |
| 26 | Đọc–ghi sớm nhất, đa số, một chương trình | Trội nhóm đọc–ghi | 45,7% so với 36,5%, 46,3%, 57,0%. XN đạt H1, H2, H3, H5. Trượt H4, H6 |
| 27 | IND3, DIV, chứng thực | TGTA | DEV risk@75% 5,2% so với 12,9%, 10,7%, 8,8%. XN chưa xong, đủ 7/32 |

### EXEC-26 — đối chiếu trực tiếp ep26.jsonl

12 cơ chế 1400–1411, 240 ca, 2.874 ô hư hại. Gỡ (%) = 100 × (1 − tổng con / tổng can). Cộng trực tiếp các trường can, con, inv và pha.

| Phương pháp | Gỡ % ↑ | Còn sai ↓ | Phá ô đúng ↓ | Ca vi phạm ↓ |
|---|---:|---:|---:|---:|
| Snapshot kiểu STRATUS | −569,3 | 19.236 | 17.504 | 204 |
| Không sửa | 0 | 2.874 | 0 | 0 |
| Một thời điểm chung | 21,1 | 2.269 | 0 | 0 |
| Đồng ghi hai thời điểm | 32,6 | 1.936 | 0 | 0 |
| Đọc–ghi sớm nhất | 36,5 | 1.825 | 4 | 0 |
| f5c sớm nhất | 39,1 | 1.750 | 6 | 0 |
| Từng ô | 41,3 | 1.686 | 1 | 65 |
| Một nghiệm nhóm đọc–ghi | 45,2 | 1.575 | 34 | 4 |
| **Trội nhóm đọc–ghi** | **45,7** | **1.561** | **7** | **6** |
| Đa số nhóm đọc–ghi | 46,3 | 1.544 | 9 | 2 |
| Sớm nhất EXEC-23 | 46,8 | 1.529 | 0 | 0 |
| Trội nhóm khác | 46,8 | 1.528 | 8 | 4 |
| Minimax regret | 46,9 | 1.527 | 25 | 10 |
| Một nghiệm cùng cổng | 47,0 | 1.523 | 40 | 5 |
| Đa số nhóm khác | 48,3 | 1.485 | 11 | 2 |
| Một chương trình phản thực | 57,0 | 1.237 | 11 | 33 |
| Oracle biết đích | 100 | 0 | 0 | 0 |

| Tiêu chí | Mã khóa, khoảng 95% | Kiểm lại đúng 120 mẫu | Kết luận |
|---|---|---|---|
| H1 gỡ so với đọc–ghi sớm nhất | +9,2 [3,8; 14,9] | +10,2 | Đạt |
| H2 phá ô đúng | +0,10 [0,00; 0,26] | +0,10 | Đạt |
| H3 phá ô so với một nghiệm | −0,9 [−1,9; −0,1] | −0,6 | Đạt nhưng nhạy thứ tự |
| H4 gỡ so với đa số | −0,6 [−1,0; −0,2] | −0,6 | Trượt |
| H5 oracle thời điểm | +0,10 [0,00; 0,27] | Như cũ | Đạt |
| H6 khả thi | 6/240 = 2,5% | 5/240 | Trượt ngưỡng 1% |

Mã khóa thêm nhân chứng trước 120 mẫu ngẫu nhiên. Kiểm lại đúng 120 mẫu không đổi quyết định. Khi đảo thứ tự mẫu, H3 còn −0,2 [−0,6; 0,1]. Giữ kết luận khóa và ghi rõ độ nhạy.

### v5 và EXEC-27 — kết quả phát triển

Trên 120 ca thuộc 6 cơ chế, chương trình sửa dần gỡ 99,6% và đúng trọn 117 ca. v5a ghép MBR đạt 82,9% và 88 ca. Ghép chỉ sửa ô nhất trí đạt 81,6% và 82 ca. Prompt và lượng bằng chứng khác nhau nên chưa tách được nguyên nhân đầy đủ.

| Bằng chứng | Khớp nhật ký | Khớp nhưng sai | Gỡ trung bình |
|---|---:|---:|---:|
| Vết hiện tại, không lịch sử | 36/36 | 15 | 90,7% |
| Sau khi agent ghi | 35/36 | 24 | 75,3% |

| Nhánh DEV | Rủi ro ở độ phủ 75% ↓ |
|---|---:|
| Độc lập | 12,9% |
| Đa dạng | 10,7% |
| Chứng thực | 8,8% |
| TGTQ | 9,2% |
| TGT0 | 5,4% |
| TGTA | 5,2% |
| TGT | 4,4% |

TGTA trừ độc lập về rủi ro là −7,6 điểm [−13,6; 1,2]. Khi hỏi thêm, mức gỡ chênh +3,2 điểm [−3,4; 8,1]. Cả hai khoảng đều chứa 0. TGTA được chọn do bao phủ mọi lần gọi có đầu vào đổi.

### EXEC-27 — giao thức và tiến độ thực tế

Giao thức chính thức CRITERIA_EXEC27.md được ưu tiên hơn kế hoạch 12 cơ chế trong METHOD.md và bản nháp 16 cơ chế. DEV 1300–1311. Xác nhận 1500–1531, vết 12000–12031, chỉ quan sát từ lúc agent ghi. Model claude-opus-5-5, effort low, Claude CLI thuê bao. Bootstrap ghép cặp 1.000 lần theo cơ chế, seed 1, khoảng 95%.

| Nguồn | Bản ghi | Chương trình | Khớp nhật ký | Khớp và khác h0 |
|---|---:|---:|---:|---:|
| it_ct_xn.jsonl, h0 và hai mẫu độc lập | 96/96 | 96/96 | 96 | — |
| IND3 bổ sung | 32/32 | 32/32 | 31 | — |
| DIV | 32/32 | 96/96 | 96 | 27 |
| TGTA | 7/32 | 21/96 | 21 | 21 |

- doi_xn.jsonl có 71/96 bản ghi, 71 khóa seed–nhánh duy nhất. Tổng chương trình hai file là 245/320 = 76,6%. Chỉ 7/32 = 21,9% cơ chế đủ so ghép.
- IND3 seed 1514 không khớp. Loại ứng viên này khỏi kho theo giao thức, không tự động loại cả cơ chế.
- doi_xn_luot1.jsonl.bak có 25 dòng trùng 25 bản ghi đầu file chính, không cộng thêm.
- **Đã đủ TGTA** gồm 1500, 1501, 1502, 1503, 1505, 1507, 1508.
- **Còn thiếu** gồm 1504, 1506 và toàn bộ 1509–1531, tổng 25 cơ chế hay 75 chương trình dự kiến.

| Thời gian Việt Nam | Dấu vết |
|---|---|
| 27/12 23:13 | Khóa tiêu chí |
| 27/12 23:24 | Đủ 96 PROG |
| 27/12 23:27 | Lượt sinh ứng viên đầu kết thúc với lỗi |
| 28/12 04:09 | Ba tệp chấm lỗi khi chưa có cơ chế đủ nhánh |
| 28/12 04:10 | Bản sao lưu 25 IND3 |
| 28/12 04:17 | Cập nhật cuối doi_xn.jsonl |
| 28/12 04:33:46 | Tác vụ sinh kết thúc với IND3 32, DIV 32, TGTA 7 |
| 28/12 05:38–06:18 | Nhánh verify cập nhật dev2, gate và size, không phải EXEC-27 |

Log bnfqu8ef5.output ghi 50 lỗi TGTA trên 25 seed, mỗi seed hai lỗi. Worker bỏ qua công việc sau hai lỗi nên tiến trình vẫn thoát với mã 0. Phần lỗi bị cắt ngắn. Việc hết hạn mức tuần do người dùng thông báo phù hợp với diễn biến, nhưng log không đủ xác nhận nguyên nhân cụ thể. Tác vụ trên đã thoát. Sandbox chặn ps và pgrep không lấy được danh sách tiến trình, nên chưa xác minh toàn máy.

### Oracle và đầu ra không dùng để kết luận

Oracle biết họ luật xác định được 92,3% hư hại EXEC-15, 90,0% EXEC-23 và 97,2% EXEC-26. Oracle biết đích đạt 100%. Hỏi ghi thật trong EXEC-27 là mô phỏng truy vấn đặc quyền.

| Artifact | Vấn đề |
|---|---|
| chamdoi_xn.txt | StopIteration, báo 0/32 trước khi dữ liệu cập nhật |
| hoi_xn.txt | ZeroDivisionError |
| doichung_xn.txt | IndexError |
| an27_loi_top.txt và an27_dev_loi_top.txt | Bản phân tích EXEC-26 có lỗi TOP |
| ST-1 | Tái lập 243/256 = 94,9%, dưới 95% |
| AX-1 | Cắt độ dài 5,1%, vượt 5% |

Bảy cơ chế hoàn chỉnh có dữ liệu mới hơn các tệp chấm. Chưa thấy báo cáo xác nhận hợp lệ. an27.py đến an30.py ở thư mục stratus là các phân tích sau EXEC-26, không phải bằng chứng hoàn thành EXEC-27 đến EXEC-30.

## 7. So sánh với phiên bản trước

Trên cùng tập EXEC-26, đề xuất vượt đọc–ghi sớm nhất 9,2 điểm, f5c 6,6 điểm, từng ô 4,4 điểm và một nghiệm cùng nhóm 0,5 điểm. Thua đa số cùng nhóm 0,6 điểm, phiên bản EXEC-23 1,1 điểm, minimax regret 1,2 điểm, đa số nhóm khác 2,6 điểm và một chương trình 11,3 điểm. Đây là chênh lệch điểm ước lượng, chỉ diễn giải kiểm định theo tiêu chí đã khóa.

Một chương trình gỡ nhiều hơn nhưng vi phạm 33 ca so với 6 và phá 11 ô đúng so với 7. Đa số cùng nhóm vừa gỡ nhiều hơn vừa ít ca vi phạm hơn, dù phá 9 ô đúng so với 7. EXEC-27 chưa xác nhận vượt đối chứng nào.

## 8. Thành phần giữ, sửa và bỏ

Giữ đích R(0), replay, nhiều giả thuyết và khả năng từ chối. Mở phản hồi sang vết hiện tại, phân biệt thiếu luật với khớp mà sai. Luật trội, tối ưu thời điểm bù, ngoại lệ từng trường và yêu cầu khai toàn bộ không gian luật từ đầu không còn là cơ chế trung tâm của v5b.

## Core Methodological Contribution

Dự án đã chỉ ra giới hạn của rollback theo trạng thái trong simulator, sự khác biệt giữa khớp nhật ký và dự đoán phản thực, đánh đổi độ phủ–an toàn và dư địa rất nhỏ của lựa chọn thời điểm bù. Ứng viên đóng góp kiến trúc là tìm đối thủ theo hậu quả lên trạng thái phục hồi cuối.

Program synthesis, sketching, CEGIS, version space, minimum Bayes risk, luật cải thiện an toàn và đầu vào phân biệt đều có nền tảng trước đó. Tài liệu dự án nhắc Petrik và cộng sự cùng Jha và cộng sự. Chưa xác lập tính mới hoặc lợi ích xác nhận của v5b. Audit không thực hiện rà soát literature bên ngoài.

## 9. Thách thức khoa học còn mở

Khả năng nhận dạng khi nhiều luật khớp D, thiên lệch chung của các chương trình, báo động giả, khả thi toàn cục, ngoại lệ hiếm chưa lộ, giá trị thực của truy vấn, khả năng tổng quát ngoài họ luật tự sinh và tính mới so với prior work đều còn mở.

## 10. Vòng đang dở và khả năng tiếp quản

```mermaid
flowchart TD
 A[Đã khóa EXEC-27] --> B[PROG 96/96]
 B --> C[IND3 32/32]
 B --> D[DIV 32/32]
 B --> E[TGTA 7/32]
 E --> F[Thiếu 25 cơ chế]
 C --> G[Chưa có phân tích xác nhận đầy đủ]
 D --> G
 F --> G
 G --> H[Chưa có quyết định khoa học]
```

Claude đã hoàn tất phân rã EXEC-26, thiết kế v5b, thử DEV, khóa tiêu chí và sinh các nhánh đối chứng. Phần còn dở gồm TGTA, chấm H1–H6, hoán vị, phân tích nguyên nhân và cập nhật METHOD.md cùng research_log.md.

| Tiêu chí EXEC-27 | Nội dung đang chờ |
|---|---|
| H1 | Rủi ro tại độ phủ 75% TGTA trừ độc lập, cận trên < 0 |
| H2 | Gỡ khi hỏi 1–3 lần TGTA trừ độc lập, cận dưới > 0 |
| H3a, H3b | So phát hiện và gỡ với DIV |
| H4 | TGTA cộng chứng thực so với chứng thực |
| H5 | Nhất trí và đa số khi không hỏi, chỉ báo |
| H6 | Token vào và ra gồm h0, chỉ báo |
| Hoán vị | Tốt hơn ít nhất 95% hoán vị để diễn giải định vị lỗi |

Cần cả H1 và H2 để tuyên bố giúp phát hiện và sửa. Giao thức quy định thử lại trong lượt và thêm một lượt chạy lại trước khi loại cơ chế còn lỗi gọi model. Không suy ra quyết định loại chỉ từ 7/32 hiện có.

| Công việc | Khả năng tiếp quản |
|---|---|
| Đọc mã, kiểm toán, thống kê, bootstrap, phân tích nguyên nhân | Codex và Python có thể làm độc lập |
| Replay, oracle, suy luận ký hiệu từ dữ liệu đã lưu | Python, tùy dữ liệu trung gian |
| Thiết kế thuật toán, kiểm tra phản ví dụ, tài liệu | Codex có thể đảm nhiệm |
| Sinh ứng viên mới bằng Ollama hoặc Codex | Có thể làm nhánh riêng nếu có giao diện phù hợp |
| Hoàn tất 25 TGTA theo giao thức đã khóa | Cần đúng model Claude và cấu hình đã khóa |
| Phản biện độc lập hai bên | Bị hạn chế khi thiếu cộng tác viên thứ hai |

Thay riêng 25 TGTA bằng model khác sẽ trộn ảnh hưởng của model với cơ chế. Thư mục verify có cache qwen3.5:4b, gemma3:4b và gemma3:12b. Chưa kiểm tra dịch vụ Ollama hiện hoạt động hay chất lượng các model trên bài toán này.

## Phạm vi và giới hạn kiểm toán

Kiểm kê 2.033 file trước khi lưu báo cáo, gồm 655 Python, 398 Markdown, 372 TXT, 187 JSONL, 169 JSON, 134 PYC, 46 log, 36 shell, 6 YAML, 6 ERR, 2 CSV, 2 BAK và 2 PART cùng các loại khác. Hai CSV thuộc related work và SkillsBench. Không thấy checkpoint trọng số riêng của EXEC-27. Trạng thái tiếp tục nằm chủ yếu trong JSONL.

Đã đối chiếu trực tiếp số liệu chính EXEC-20, 21, 22, 23, 26 và đếm bản ghi EXEC-27. Các EXEC khác dùng kết hợp báo cáo, bảng phân tích và kiểm tra cấu trúc dữ liệu. Chưa tái tính mọi bootstrap, ablation hay tiêu chí. Có 16 pickle trung gian EXEC-26 trong scratchpad, chưa giải tuần tự. Dữ liệu tạm có thể bị hệ thống dọn.

Lượt audit ban đầu gồm một lượt Codex, không gọi agent phụ, không chạy thí nghiệm, không sửa tệp hay can thiệp tiến trình. Tệp Markdown này được lưu sau đó theo yêu cầu riêng của người dùng.

## Phụ lục — đường dẫn tuyệt đối

### Chỉ dẫn và tài liệu phương pháp

- `/Users/phuc/Phúc/QACI/LongHorizonAI/AGENTS.md`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/CLAUDE.md`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/RESEARCH_DIRECTIVE.md`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/RESEARCH_DIRECTIVE_FAILURE.md`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/METHOD.md`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/research_log.md`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/IMPLEMENTATION_AUDIT.md`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/35_parent_method_review.md`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/47_architecture_assessment.md`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/48_architecture_research_proposal.md`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/paper.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/src`

### Giao thức xác nhận

- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/CRITERIA_EXEC9.md`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/CRITERIA_EXEC10.md`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/CRITERIA_EXEC11.md`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/CRITERIA_EXEC12.md`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/CRITERIA_EXEC13.md`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/CRITERIA_EXEC15.md`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/CRITERIA_EXEC17.md`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/CRITERIA_EXEC23.md`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/CRITERIA_EXEC26.md`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/CRITERIA_EXEC27.md`

### Kết quả và dữ liệu lịch sử

- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/an9.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/an10.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/an11A.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/an11B.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/an12.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/an12X.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/an13_conf.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/an14_dev2.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/an15.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/an16_dev.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/an17_conf.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/an18.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/an18b.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/an19b.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ep20_e17.jsonl`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ep21_e15.jsonl`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/an21_dev.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ep22_dev.jsonl`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/an22_dev.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ep23_c.jsonl`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ep23_strict.jsonl`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/an23.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/an23_c5.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/an24.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/an24b.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/an25b_dev3.txt`

### EXEC-26 và phân tích sau xác nhận

- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/run26.sh`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/exec24.py`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/exec25.py`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/exec26p.py`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ep26p.jsonl`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ep26.jsonl`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ep26_dev.jsonl`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/an26.py`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/an26p.py`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/an26.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/an27.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/an28.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/an29.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/an30.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ep29.jsonl`

### Oracle và nguyên nhân

- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/arch/tran.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/arch/tran_rong.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/arch/tran_e26.jsonl`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/arch/khacbiet.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/arch/dabo2.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/arch/chinhxac.txt`

### Mã nguồn v5 và EXEC-27

- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/exec9.py`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ghep/goi.py`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ghep/cham.py`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ghep/may.py`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ghep/noi.py`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ghep/it_ct.py`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ghep/doi.py`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ghep/quyetdinh.py`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ghep/chamdoi.py`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ghep/hoi.py`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ghep/doichung.py`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ghep/vitri.py`

### Dữ liệu phát triển và xác nhận EXEC-27

- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ghep/chamnoi_dev.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ghep/noi_tv_dev2.jsonl`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ghep/it_ct_dev.jsonl`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ghep/doi_dev.jsonl`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ghep/chamdoi.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ghep/hoi.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ghep/doichung.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ghep/vitri.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ghep/it_ct_xn.jsonl`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ghep/doi_xn.jsonl`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ghep/doi_xn_luot1.jsonl.bak`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ghep/chamdoi_xn.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ghep/hoi_xn.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/stratus/ghep/doichung_xn.txt`

### Nhánh verify riêng

- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/verify/dev2_T5-src.jsonl`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/verify/dev2_T5-ent.jsonl`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/verify/dev2_T5-last.jsonl`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/verify/dev2_T5-orac.jsonl`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/verify/dev2_an.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/verify/gate_DEV.json`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/verify/gate_DEV.txt`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/verify/size_qwen3.5_4b.json`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/verify/size_gemma3_4b.json`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/verify/size_gemma3_12b.json`
- `/Users/phuc/Phúc/QACI/LongHorizonAI/research/round_04/supporting/verify/size.txt`

### Log và dữ liệu tạm ngoài dự án

- `/private/tmp/claude-501/-Users-phuc-Ph-c-QACI-LongHorizonAI/96a402d7-a32f-4fbd-b179-19027d45a53f/tasks/bcxnu9ndx.output`
- `/private/tmp/claude-501/-Users-phuc-Ph-c-QACI-LongHorizonAI/96a402d7-a32f-4fbd-b179-19027d45a53f/tasks/bnfqu8ef5.output`
- `/private/tmp/claude-501/s/857008143190/scratchpad`

