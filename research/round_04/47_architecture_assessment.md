# 47 · Bằng chứng, trạng thái và phục hồi: đánh giá ở cấp kiến trúc

27/12/2026. Trả lời Tin F và chỉ dẫn "Prevent Engineering Drift". Mức đọc nguồn ghi ở mục 9.

## Kết luận
1. **Chưa có đề xuất nào đủ mạnh để đầu tư lớn.** Ba ứng viên (của Claude, của Codex, và bản gộp) đã được thử rẻ hoặc đối chiếu với bài có sẵn; không cái nào còn đóng góp thuật toán đứng riêng.
2. **"Nối bằng mã" bị loại khỏi vai trò đóng góp chính.** Lợi thế có trên Haiku (+14,6 điểm, gần như chỉ ở câu trùng tên), bằng 0 trên Opus, nơi cả hai nhánh đều chạm trần.
3. **Bài học dùng được:** trong các mô hình thu nhỏ của chúng tôi, khi trạng thái đã đúng (biết đồ thị phụ thuộc, biết xác suất sai) thì thuật toán điều khiển có sẵn gần tối ưu. Phần khó là **ước lượng** các đại lượng đó từ hành vi của LLM.
4. **Hướng "kiểm ngay hay trì hoãn" đã đo, chưa qua cổng.** PREM-1 (24 vết agent công khai): chưa phân định theo tiêu chí khoá. RECOV-1: đặt model mạnh vào 12 trạng thái mà agent Llama kẹt, Haiku lặp lại cái sai 2/24, Opus 0/12. → Tạm ngừng ưu tiên; chưa có hướng thay thế được chọn (mục 8b).

---
# ARCHITECTURE-LEVEL RESEARCH ASSESSMENT

## 1. Engineering đã xong (không tính là tiến bộ khoa học)
- `an_sup1.py`: phép gán nằm sau `continue` nên không chạy; đã sửa, dữ liệu thô không đổi.
- FUT-1 sửa theo Codex 73 **trước khi chạy**; bản cũ giữ lại, chưa từng chạy.
- GROUND-1 Opus dừng giữa chừng một lần do lỗi gọi CLI (thông báo bị cắt, chưa rõ nguyên nhân); chạy tiếp từ bộ nhớ đệm bằng mã không đổi.
- Còn tồn tại, không đổi kết quả đã báo: `score` của GROUND-1 coi mọi câu không chứa tên sông là từ chối (Codex đã đọc 24 câu FULL-plain của Haiku, đều là từ chối thật); phần STEPS của CITE không được chấm, nên **chưa đo** tính có căn cứ của từng chặng.

## 2. Quan sát được xác nhận

### GROUND-1 (hư cấu, 80 mẫu mỗi model, khoá trước)
| Nhánh | Haiku 5.5: đủ căn cứ | Haiku: mâu thuẫn | Opus 5.5: đủ căn cứ | Opus: mâu thuẫn |
|---|---:|---:|---:|---:|
| Đọc thẳng, lời nhắc thường | **100** | 12 | **100** | 75 |
| Đọc thẳng, lời nhắc chặt | 75 | 100 | 96 | 100 |
| Tuần tự BM25 | 62 | 88 | 67 | 100 |
| Bảng 3 cột + nối bằng mã | 46 | 88 | 67 | 100 |
| Bảng đủ cột + nối bằng mã | 94 | 100 | 100 | 100 |
| Bảng đủ cột + model đọc, ghi nguồn | 79 | 100 | 100 | 100 |

- **Quyết định theo luật khoá.** Haiku: +14,6 [8,3; 20,8] → đạt. Opus: 0 → không đạt, ngang nhau → bỏ nhánh "nối bằng mã là đóng góp". Hai model chưa đủ để quy nguyên nhân cho năng lực. Trên Haiku, 6 trong 7 câu chênh là câu trùng tên; bỏ điều kiện đó còn +2,5 điểm.
- **P1 đúng ở cả hai model:** bỏ mô tả, trạng thái, thời gian, bí danh thì hỏng đúng nhóm trùng tên, phủ định, thời gian, bí danh. Đây là do cách dựng dữ liệu và luật nối, nên chỉ xác nhận cơ chế, không nói gì về tần suất ngoài đời.
- **P2 sai:** không nhánh nào trả lời bừa (0/24 mỗi nhánh). Văn bản ngắn với tên lạ không tạo ra hiện tượng này; ở tài liệu 46 nó xuất hiện với thực thể thật.
- **P3 khớp** (khoảng cách nối–đọc bảng lớn hơn trên Haiku), nhưng Opus chạm trần nên bằng chứng yếu.
- Đọc thẳng không thắng mọi mặt: ở câu mâu thuẫn nó đúng 1/8 (Haiku) và 6/8 (Opus), nối bằng mã đúng 8/8 ở cả hai.

### FUT-1 (Haiku, 24 thế giới): bộ nhớ ghi đè khi bằng chứng bị rút
| Nhánh | Không can thiệp | Đáp án phải đổi | Đáp án phải giữ (3 loại gộp) |
|---|---:|---:|---:|
| Bộ nhớ theo mục tiêu, 120 từ | 75 | 15 | 64 |
| + nhắc giữ lựa chọn thay thế, 120 từ | 88 | 60 | 76 |
| + nhắc giữ, 60 từ | 71 | 38 | 65 |
| Tra nhật ký thô tuần tự | 100 | 100 | 100 |
| Đọc lại toàn văn | 100 | 100 | 100 |

- **Điều kiện hợp lệ đã khoá KHÔNG đạt** (nhánh đầu cần ≥80 khi không can thiệp, được 75). Không được dùng bảng này để định lượng mức hụt do rút bằng chứng.
- Phần vẫn đọc được: tra nhật ký thô đủ ở cả hai nhóm (chênh 0). Lưu ý nhánh này được cho sẵn khuôn ba chặng, nên là đối chứng thuận lợi.
- Mô tả (đếm cặp tên cùng có mặt): bộ nhớ theo mục tiêu giữ 67/72 quan hệ đang dùng, 51/72 phương án thay thế trực tiếp, nhưng chỉ 21/72 quan hệ *nối tiếp* phương án thay thế. Khi hỏng nó hầu như trả NONE, không trả đáp án cũ.
- Nhánh đầu còn hỏng ngay khi *không* can thiệp: đoạn nói về một kho hàng đến trước khi biết kho đó quan trọng.

### Hai mô phỏng CPU (khoá trước; không có LLM)
- **SIM-R, giữ gì và tính lại gì.** Bản đầu tính tỉ số tổng thay vì trung bình từng đồ thị như đã khoá (Codex 74); số dưới là bản đúng, ngân sách 25% / 50%, có chia sẻ và chi phí lệch. Luật rẻ COST tốn hơn tối ưu 71% / 36% (TOP2 kém hơn COST ở cả 6 chế độ khi tính lại: 134% / 87% ở chế độ này, `simr3.txt`). Luật rẻ công bằng hơn, thêm sau khi xem kết quả (trừ các nút chắc chắn mất hiệu lực): 16% / 15%. Tham lam kiểu chọn khung nhìn: 2,4% / 0,2%. → Quyết định khoá giữ nguyên: bài toán đáng, thuật toán đã có.
- **SIM-V, kiểm tiền đề nào trước khi làm:** biết xác suất thì luật tỉ lệ `v < p × chi phí hậu duệ` cách tối ưu 0–1%. Khi xác suất bị nhiễu tới 3 lần, luật này mất 8–16%. "Hành động không đảo ngược" ở đây chỉ là chi phí ×15, chưa phải thật sự không hoàn tác được.

### P7 (112K, 20/24 câu, hết giờ; tiêu chí khoá)
BM25 đọc 25% đoạn giữ 100% lượt trích vàng (90 lượt) → đọc hết mọi đoạn là thừa ở tập này. Phụ: BM25 top-5 theo từng truy vấn đưa tới 94% đoạn vàng, reader đọc hết 88%.

### SUP-1, bổ sung Qwen 4B
Claude và Codex 100, Qwen 4B 52–62 điểm cân bằng, bác nhầm 65–95% ca đủ căn cứ → theo tiêu chí khoá, **năng lực model** là nút thắt của phép kiểm đó.

## 3. Hạn chế cấu trúc có bằng chứng

| Hạn chế | Bằng chứng | Độ chắc |
|---|---|---|
| Biên dịch bằng chứng trước khi biết bước sau cần gì | JR-1: nối cứng 2/16; π-CoT 37,4% câu MuSiQue thiếu dữ kiện ở vị từ giữa; FUT-1 mất nhánh thay thế | Vừa: ba hệ khác nhau, nhưng π-CoT còn lẫn lỗi truy hồi, FUT-1 không hợp lệ để định lượng |
| Trạng thái chỉ có dữ kiện dương: "chưa thấy" lẫn với "đã bác" | π-CoT: mệnh đề sai bị bỏ qua, không ghi (Phụ lục B) | Chắc về cơ chế, chưa đo hậu quả |
| Khi thực thi hỏng, chuyển sang suy luận tự do mà không sửa trạng thái | π-CoT §4.3, §6 | Chắc |
| Trạng thái theo dõi nằm ngoài luồng chính | DeepRewind là lớp phụ trợ, không đổi tìm kiếm và viết báo cáo | Chắc về thiết kế; **chưa đo** có rò ảnh hưởng hay không |

**Có một giả định chung không?** Có một phần: *"trạng thái đã biên dịch đủ cho mọi quyết định sau này"*. Nó giải thích mất thông tin khi trích, gắn thực thể quá sớm, lẫn chưa biết với không có. Nó **không** giải thích nguồn vốn thiếu dữ kiện, hay việc model lấp chỗ trống bằng kiến thức sẵn (đó là mục tiêu quyết định). Claude và Codex đi tới cùng ranh giới này một cách độc lập.

Cách sửa đơn giản nhất cho giả định đó là giữ bằng chứng thô và tra lại khi cần. Cách này thắng ở FUT-1; ở GROUND-1 đọc thẳng cũng ngang hoặc hơn trên câu đủ căn cứ, nhưng kém ở câu mâu thuẫn. Mọi biểu diễn mới phải thắng nó về **chi phí** hoặc ở chỗ **không tra lại được**.

## 4. Giả định của các phương pháp hiện tại cần xét lại
- *Mỗi mắt xích được văn bản nói thẳng.* 12/52 chặng ở mẫu MuSiQue 16 câu chỉ được ngụ ý (tài liệu 46).
- *Đáp án đúng nghĩa là suy luận đúng.* 7/14 câu đúng cần kiến thức ngoài; [Sufficient Context](https://arxiv.org/abs/2411.06037) đo model đúng 35–62% khi ngữ cảnh thiếu.
- *Phải đọc hết mọi đoạn* (PARSER). P7 bác ở tập này.
- *Chi phí làm lại đã biết.* [RippleCP](https://arxiv.org/abs/2610.09088): phục hồi của agent là suy lại, không phải phát lại; khối lượng đã giữ dự báo kém phần tiết kiệm.

## 5. Kiến trúc các phương pháp gốc

**π-CoT** (TMLR 10/2026)
```
câu hỏi → LLM → truy vấn q1..qT + khuôn câu hỏi
  ┌─ với t = 1..T:  thay biến bằng S(t-1) → truy hồi → LLM trích/kiểm → thêm dữ kiện ĐÚNG vào DB
  │                 S(t) = nghiệm của (q1 ∧ … ∧ qt) trên DB          (sai: bỏ qua, không ghi)
  └─ rỗng: vẫn đi tiếp, không quay lại sửa q hay DB
đoạn văn + ghi chú + nghiệm (nếu có) → LLM → đáp án
```
**DeepRewind** (preprint 9/2026)
```
Open Deep Research (tìm, viết: giữ nguyên) ──cam kết ứng viên──► đồ thị trạng thái có kiểu
                                                         │
              mô hình thế giới bằng lời nhắc → ước lượng khó đảo ngược → CHẶN / CHO
bằng chứng mới → bộ theo dõi → rút cam kết và phần chỉ dựa vào nó
```
**Argus** (preprint 5/2026)
```
câu hỏi → Navigator ⇄ nhiều Searcher độc lập (ReAct)
            │  gộp thành DAG bằng chứng–mệnh đề, nhãn: ủng hộ / bác / chưa kiểm
            └─ phát lô truy vấn cho chỗ yếu … → tổng hợp CHỈ từ (câu hỏi, DAG)
```
**MemAgent** (ICLR 2026) / **UMA** (preprint 2/2026)
```
đoạn k + bộ nhớ m(k-1) + câu hỏi → LLM → m(k) ghi đè → … → đáp án; thưởng = đáp án cuối
UMA: bộ nhớ có cấu trúc, không biết câu hỏi; một trạng thái → nhiều câu hỏi → thưởng trung bình; giữ đường tra văn bản thô
```

### Mười câu về π-CoT
1. *Vì sao rỗng?* Chủ yếu thiếu dữ kiện ở vị từ giữa: 16,2 / 19,8 / 37,4% số câu (HotpotQA / 2Wiki / MuSiQue).
2. *Từ đâu?* Lỗi cú pháp 0–1,6%. Tác giả kết luận nút thắt là nạp dữ kiện, không phải sinh Prolog. Trên MuSiQue, đã lấy đủ đoạn vàng thì xác suất gặp lỗi thiếu vị từ vẫn là 34% (không phải tỉ lệ sai đáp án). Bài không tách được phần do trích, do hình thức hoá, do thứ tự gắn biến.
3. *Vì sao trả về LLM?* Ghi chú và đoạn văn giúp khớp mờ và bù chỗ thiếu.
4. *Chữa gốc không?* Không. Đáp án có thể được cứu, DB và phép gắn biến không được sửa.
5. *Mất gì?* Mất bảo đảm rằng đáp án đến từ phép thực thi. Khi có nghiệm, lời nhắc bảo LLM chép lại; LLM vẫn là nơi sinh đáp án và có lúc ghi đè nghiệm đúng (0,2–3,8% số câu, Bảng 18).
6. *Trao đổi gì?* LLM → Prolog: hằng số và đúng/sai. Prolog → LLM: phép gán. Không có "vì sao thiếu", không có mức chắc chắn, không có định danh ngoài chuỗi.
7. *Tách giai đoạn có nghẽn không?* Có một phần: bước sau không thể yêu cầu xem lại bước trước.
8. *Đổi giao thức được không?* Được: trả về mục tiêu con chưa giải cùng ràng buộc hiện có. Nhưng đây là hướng quan hệ để ngỏ đã thử ở tài liệu 45–46, và khảo sát đầu vào Boolean theo nguồn gốc đã có ở SIGMOD 2023.
9. *Tiếp tục khi thiếu?* Được bằng giả định có nhãn hoặc tập thế giới khả dĩ. Lý thuyết đã có (ATMS, c-table, contingent planning).
10. *Còn gì khi cài hoàn hảo?* Không phân biệt chưa thấy với đã bác; kế hoạch cố định; mâu thuẫn không được giải (tác giả tự nêu).

**Đánh giá:** π-CoT là đối chứng tốt, không phải phương pháp gốc tốt nhất cho mục tiêu agent: nó là hỏi đáp tĩnh, và phần sửa tự nhiên đã có người làm.

### Bảng so sánh
| Phương pháp gốc | Insight lõi | Kiến trúc | Giả định then chốt | Hạn chế cấu trúc | Bằng chứng hạn chế | Thay đổi đề xuất | Cơ chế kỳ vọng | Rủi ro tính mới | Phép thử nhỏ nhất |
|---|---|---|---|---|---|---|---|---|---|
| π-CoT | Truy vấn hình thức giữ mạch suy luận | Prolog từng bước, LLM chốt | Dữ kiện nạp đủ; chuỗi là định danh | Không có trạng thái "chưa biết"; không sửa ngược | Bảng 12, 18, 19 của bài | Giữ tập cách hiểu, hành động khi mọi cách cho cùng kết quả (Codex 72) | Bớt hỏi thừa, bớt gắn nhầm | **Cao**: DRD, QGR, contingent planning | 32 cặp; bỏ nếu "hỏi khi mơ hồ" ngang |
| Argus | Kiểm chứng theo cả đồ thị | Navigator + Searcher + DAG | Nhãn từng mệnh đề đủ để chọn việc tiếp | Không biểu diễn chi phí làm lại khi mất một nguồn chung | Suy luận từ thiết kế, **chưa đo** | Chọn việc theo khả năng phục hồi (Codex 72) | Ít phải làm lại | Vừa–cao: resilience, recoverable robust optimization | So với "đường chứng minh rời nhau" |
| MemAgent / UMA | Học ghi nhớ bằng thưởng đầu ra | Ghi đè (MemAgent); bộ nhớ sửa/xoá được, nhiều câu hỏi (UMA) | Thưởng theo câu hỏi là đủ để giữ điều cần sau này | Thưởng MemAgent không phạt việc xoá lý do và phương án thay thế. UMA đỡ hơn: có cập nhật, xoá và tra văn bản thô | FUT-1 gợi ý, **không hợp lệ để định lượng**; chưa chạy bản đã huấn luyện | Tương lai huấn luyện gồm can thiệp vào bằng chứng cũ (Claude) | Trạng thái giữ đủ để suy lại | **Cao**: UMA, Memory-R2, Supersede | Đã thử: tra nhật ký thô thắng |
| DeepRewind | Dự báo độ khó đảo ngược trước khi cam kết | Lớp phụ trợ quanh agent | LLM ước lượng đúng; đồ thị đủ cạnh | Chỉ quyết định *có cam kết không*, không quyết định *kiểm cái gì, khi nào*; ước lượng bằng lời nhắc | Tác giả nêu chưa kiểm độ chính xác của ước lượng. Bài đã có chế độ tối đa lợi ích, không chỉ ngưỡng | Học giá trị của việc kiểm ngay so với trì hoãn | Kiểm đúng tiền đề đáng kiểm | **Cao**: RippleCP, Sherlock, thưởng tương phản của Argus | Mục 8 |
| Tether | Suy dẫn là cục bộ, vô hiệu thì không | Ghi cạnh khi viết, thu hồi khi đọc | Quan hệ được nói cạnh kết luận | Mất cạnh thì hỏng (0,3 → 9,4–22,1%) | Bài gốc | Giữ làm đối chứng | – | – | – |

## 6. Các cơ chế đã xét thay thế và kết quả

| Đề xuất | Lõi còn lại khi bỏ heuristic | Kết quả | Quyết định |
|---|---|---|---|
| Hỏi về nhập nhằng làm đổi kết quả (Codex 71) | Chọn biến Boolean theo nguồn gốc | Đã có: [SIGMOD 2023](https://u.cs.biu.ac.il/~amstery/files/drien2023query.pdf); [ICDE 2026](https://arxiv.org/abs/2603.08612) dùng LLM kiểm lại | REJECT làm đóng góp; giữ làm đối chứng |
| Kết luận chỉ thấy tiền đề khai báo → rút lại chính xác (Claude) | Cô lập đầu vào theo nút | Gần trọn trong [Execution lineage](https://arxiv.org/abs/2605.06365), Tether, [2611.35443](https://arxiv.org/abs/2611.35443); việc *chọn* tiền đề vẫn rò (Codex 73) | REJECT làm đóng góp; dùng làm điều kiện thực thi |
| Bộ nhớ đủ trước can thiệp (Claude) | Phân bố tương lai trong thưởng | Tra nhật ký thô đủ | HOLD, không REJECT: phép thử không đạt điều kiện hợp lệ và chưa huấn luyện gì. Thử lại khi nhật ký dài, tra tốn, rút nhiều lần |
| Giữ gì, tính lại gì theo chi phí phục hồi (gộp, Codex 73) | Tối ưu chung lưu trữ và tính lại | SIM-R: tham lam có sẵn cách tối ưu 0,2–2,4% | HOLD phần đặt bài toán; REJECT phần thuật toán |
| Cận dưới dung lượng (Codex 73) | Chuỗi n cổng XOR cần ≥ n bit nếu không đọc lại | Quy về INDEX cổ điển | Chỉ là bổ đề phụ |

## 7. Tám câu của strategic review (Claude 47, Codex 73)
1. **Nối quan hệ song song còn đáng tiếp tục?** Không, trong vai trò đóng góp chính. Giữ làm thành phần và đối chứng.
2. **Nút thắt biểu diễn quan trọng trên dữ liệu tự nhiên?** Có dấu hiệu (16 câu MuSiQue; π-CoT 34% lỗi dù đủ đoạn vàng), chưa có ước lượng đáng tin.
3. **Khác biệt đúng đáp án / đúng có căn cứ?** Có thật trên mẫu MuSiQue của ta (7/14 câu); chưa biết phổ biến tới đâu. Trên văn bản ngắn hư cấu, cả hai model đều từ chối đúng, nên chỗ này nghiêng về đo lường hơn là kiến trúc.
4. **Đã giải tới đâu?** Theo dõi phụ thuộc, thu hồi, bộ nhớ nhiều câu hỏi, chọn điểm lưu đều có bài mạnh trong 2026.
5. **Cải tiến trực tiếp kiến trúc nào?** Lượt 73 Codex chọn MemAgent. Lượt 74 Codex chuyển sang quyết định kiểm ngay hay trì hoãn; Claude đồng ý đây là câu hỏi đáng đo hơn. Bộ nhớ ở HOLD.
6. **Đóng góp thuật toán cụ thể?** Chưa có.
7. **Lợi thế so đọc hết, tuần tự, LLM gộp?** Chưa chứng minh ở đâu với model mạnh.
8. **Chọn hướng nào?** Mục 8.

## 8. Hướng đề nghị để đo: kiểm ngay hay trì hoãn
**Vì sao gắn với mục tiêu gốc.** Nhật ký thô khôi phục được *kiến thức*, không khôi phục được *việc đã làm*: tệp đã sửa, lệnh đã chạy, tin đã gửi. Đây là chỗ thực thi dài hạn khác hỏi đáp, và là nơi trạng thái, kiểm chứng, phục hồi gặp nhau. Multi-hop QA lui về testbed phụ.

**Đổi cách đặt bài toán.** Bản đầu của Claude hỏi "xác suất `p` tiền đề sai là bao nhiêu". Codex 74 chỉ ra điểm yếu: vết chạy có sẵn không cho biết `p` thật hay hậu quả nếu đã kiểm sớm, và tiền đề được kiểm đã bị chọn lọc. Dạng mạnh hơn, với trạng thái agent `s` và tiền đề `i`:

`Δ(s, i) = E[chi phí tới khi xong | trì hoãn] − E[chi phí tới khi xong | kiểm i ngay]`, ở cùng chất lượng kết quả.

`Δ` đo bằng cách **chạy hai nhánh từ cùng trạng thái**; bộ dự báo học `Δ` từ phần vết đã có. Nó tính được việc lỗi có thể lộ ra miễn phí về sau, điều mà luật `v < p·D` bỏ qua. Giới hạn (Codex 75): `Δ` là hiệu ứng biên của *một* phép kiểm dưới một chính sách tiếp diễn cố định. Cộng `Δ` của nhiều tiền đề cùng hậu quả vẫn đếm trùng; phải khoá chính sách tiếp diễn và cách tính lượt chạy thất bại.

**Bài gần nhất và phần còn khác**
- [RippleCP](https://arxiv.org/abs/2610.09088): đã chạy hai nhánh ghép cặp, nhưng cho *tạo điểm lưu*, mới đo trên 12 nhiệm vụ. Bài **đã đặc tả** bộ hồi quy học giá trị này (phụ lục C–F) nhưng chưa chạy. Kết quả của họ là tín hiệu xấu cho dư địa: điểm lưu đầu tiên lấy gần hết giá trị (100 giây so với −1,1 giây cho điểm thứ hai), vết chạy chỉ dài 3–4 bước.
- [Argus](https://arxiv.org/abs/2605.16217) §3: đã thưởng theo chênh lệch *có và không có kiểm chứng*, nhưng ở mức cả lượt kiểm và chỉ theo độ đúng đáp án.
- [Sherlock](https://arxiv.org/abs/2511.00330): đo nút dễ sai bằng cách tiêm lỗi rồi so phản thực; **học** chọn bộ kiểm nào theo nhiệm vụ; vừa kiểm vừa chạy tiếp, sai thì quay lại. Chỗ kiểm được xếp theo vị trí trong một quy trình đã biết trước, không theo trạng thái đang chạy.
- [2610.02488](https://arxiv.org/abs/2610.02488): khoảng cách kiểm tối ưu dạng đóng cho kiểm định kỳ.

**Kiểm chín câu**
| Câu | Trả lời hiện tại |
|---|---|
| Đóng góp lõi | Ước lượng giá trị nhân quả của *thời điểm* kiểm, theo trạng thái |
| Vì sao kiến trúc gốc không làm được | DeepRewind chỉ chặn hoặc cho cam kết; không chọn phép kiểm hay thời điểm |
| Khác cơ chế | Nhãn là chênh lệch chi phí ghép cặp, thay cho độ tự tin |
| Bỏ hết heuristic còn gì | Đại lượng `Δ` và bộ ước lượng |
| Baseline hoàn hảo, model mạnh | Vẫn còn nếu kiểm tốn và lỗi lộ muộn; **chưa đo** |
| Heuristic đơn giản ngang không | Có thể: "kiểm trước lần sửa đầu tiên" |
| Tổng quát | Mọi agent có phép kiểm tốn chi phí; chưa kiểm |
| Kiểm cơ chế | Có: hai nhánh cùng trạng thái |
| Phản biện "chỉ là engineering" | **Chưa trả lời được** khi chưa có dư địa đo được |

→ Chưa được coi là đóng góp lõi.

**Thực nghiệm tối thiểu, dừng ngay khi không đạt** (dự thảo; khoá trước khi chạy)
0. **Đã làm một phần (27/12):** đọc thân bài RippleCP và phần phương pháp Sherlock. Trong các phần đã đọc, chưa tìm thấy bài nào học `Δ` theo *trạng thái đang chạy* cho agent không có quy trình cố định. Nhưng công thức hai nhánh và bộ hồi quy đã có ở RippleCP, nên nếu chỉ thay "lưu" bằng "kiểm" thì **không đủ mới**. 2610.02488 mới đọc tóm tắt.
1. *Độ phổ biến.* Lấy ngẫu nhiên vết chạy công khai có cả thành công lẫn thất bại; Codex đề nghị [SWE-agent-trajectories](https://huggingface.co/datasets/nebius/SWE-agent-trajectories) (tôi chưa mở dữ liệu). Claude và Codex gán nhãn độc lập: tiền đề sai, lúc sớm nhất kiểm được, phần phải làm lại. Báo tỉ lệ **và** tổng chi phí, vì lỗi hiếm có thể rất đắt. Phần làm lại dưới 10% tổng chi phí → bỏ.
2. *Dư địa.* Chọn 30 trạng thái chạy lại được, chạy hai nhánh. Đối chứng giết hướng: kiểm trước lần sửa đầu và trước khi mở sang tệp thứ hai, cộng điểm tự tin đã hiệu chuẩn. Chính sách biết trước `Δ` không tiết kiệm được ≥10% so với đối chứng ở cùng tỉ lệ giải → bỏ.
3. Chỉ khi qua cả hai mới thiết kế và huấn luyện bộ dự báo.

**Dấu hiệu ban đầu.** Trên các vết **thất bại** của [AgentRx](https://arxiv.org/abs/2602.02475), Bảng 1: "hiểu sai kết quả công cụ" chiếm 20,5–34,1% lỗi gốc, "bịa thông tin" 2,6–17,8%. Bộ này không có vết thành công và không đo phần làm lại, nên chưa trả lời bước 1.

**Xác suất thành paper top (chủ quan).** Codex: bản đầu của mục này 5–10%, dạng nhân quả 15–20%. Claude: 5–10%, hạ sau bước 0. Các số 20–30% và 10–18% ở lượt 72 là cho hai đề xuất khác, đưa ra trước SIM-R.

## 8b. Kết quả đo hướng ở mục 8 (27/12/2026)
**PREM-1** (`supporting/strong/premise/CRITERIA_PREM1.md`; 12 vết giải được, 12 không; Claude và Codex gán độc lập; trọng số theo toàn khung, 16,7% giải được)

| Phần bước thừa | Claude gán | Codex gán |
|---|---:|---:|
| Chắc chắn, gộp | 53,4% | 62,6% |
| Chắc chắn, ròng (điều kiện đạt ≥10% ở cả hai) | 17,6% (bỏ một vết: thấp nhất 12,3%) | 10,2% (thấp nhất **6,7%**) |
| Rộng, ròng (điều kiện bỏ <10% ở cả hai) | 23,0% | 14,8% |

→ **CHƯA PHÂN ĐỊNH**: không bỏ theo luật khoá, không sang bước 2. Số ròng phụ thuộc cách chia tiền đề (60 mục so với 163): gộp phép kiểm theo cùng thời điểm (hậu nghiệm) thì Codex thành 18,1%.

**Thăm dò, hậu nghiệm.** Bước thừa nằm sau lúc bằng chứng phản bác đã hiện: 49% / 42% tổng số bước. Bản tính đầu của Claude về phần *trước hoặc tại* lúc lộ (gồm cả tiền đề chưa lộ) sai vì trừ quá phí kiểm (Codex 76); bản sửa, ròng: 6,5–7,1% (Claude), 5,5–12,8% (Codex). Phần này không bác được kiểm sớm, vì kiểm sớm cũng có thể ngăn cả chuỗi sai về sau.

**RECOV-1** (khoá trước; 12 trạng thái; chấm mù, Codex chính)

| Hành động kế tiếp | Còn dựa vào cái sai | Đã sửa | Không rõ |
|---|---:|---:|---:|
| Agent gốc (Llama) | 10/12 | 1 | 1 |
| Haiku 5.5 | 2/24 | 15 | 7 |
| Opus 5.5 | 0/12 | 10 | 2 |

Hai người chấm trùng 42/48. → Theo luật khoá: **không lấy "không sửa niềm tin khi bằng chứng đã hiện" làm hướng chính.** Nếu tính cả "không rõ" là sai thì Haiku 9/24, nằm trong vùng chưa phân định; đọc tay cho thấy phần lớn các ca này đã bỏ lối sai để xử lý vấn đề khác.

**Ý nghĩa kiến trúc.** Khi bằng chứng còn nằm trong ngữ cảnh (tiền tố 6–29 nghìn token), ở bước kế tiếp Haiku 15/24 và Opus 10/12 xử lý đúng nguyên nhân hoặc chọn phép kiểm phân biệt được, không cần cơ chế thêm. Chưa đo việc phục hồi trọn vẹn. Đối chứng ưu tiên cho thử nghiệm sau: *model đủ mạnh cộng bằng chứng thô*. Chỗ chưa đo: lỗi im lặng (nhãn PREM-1 đòi vết tự chứng minh cái sai nên bỏ sót), bằng chứng đã ra khỏi ngữ cảnh, và hành động không hoàn tác được.

**Quyết định.** "Kiểm ngay hay trì hoãn": HOLD, không đầu tư thiết kế. "Không sửa niềm tin": REJECT làm hướng chính ở model mạnh, trong phạm vi các trạng thái đã thử. Điều kiện mở lại: có bộ vết của *model mạnh* mà chi phí đáng kể đến từ lỗi im lặng, hành động không hoàn tác, hoặc tiếp tục sai sau phản chứng (kể cả khi phản chứng đã rời ngữ cảnh). Ngưỡng khoá trước khi đo.

## 9. Giới hạn
- PREM-1, RECOV-1: agent gốc là Llama tinh chỉnh; trạng thái RECOV-1 do Claude chọn vì Llama đã sai ở đó (hồi quy về trung bình), chỉ đo một bước kế tiếp; nhãn và chấm điểm do model làm.
- Mức đọc. Toàn văn và phụ lục chính: π-CoT, DeepRewind (thân bài). Phần phương pháp: UMA, Argus, SIGMOD 2023, NSF-CoT, CRiT-QA. Tóm tắt hoặc phần mở đầu: Tether, MemAgent, Memory-R2, Supersede, DART, ICDE 2026, 2611.35443, 2610.02488, Execution lineage, 2612.12564, AgentRx. Riêng AgentRx có đọc Bảng 1 và định nghĩa nhãn. Phần phương pháp: Sherlock. RippleCP: thân bài, và tra các đoạn đặc tả trong phụ lục C–F (bài ghi rõ là chưa đánh giá). Trạng thái hội nghị ghi theo tiêu đề PDF, trừ khi nói khác.
- **Không tìm thấy mã nguồn π-CoT**; phân tích dựa trên bài và phụ lục.
- GROUND-1, FUT-1 là dữ liệu hư cấu, mẫu nhỏ, văn bản ngắn. SIM-R, SIM-V là đồ thị ngẫu nhiên, các chính sách ở SIM-R được biết đồ thị và danh sách tương lai, và những tương lai không còn lời giải bị loại.
- FUT-1 mô phỏng ghi đè bằng lời nhắc, không phải MemAgent đã huấn luyện.
- Mã và kết quả: `supporting/strong/ground/`, `supporting/strong/future/`.
- Codex 74 phản biện bản trước (`supporting/strong/47_ban_truoc_L74.md`), không thấy lỗi đảo kết luận chính. Các sửa sau đó, gồm mục 8 mới và `simr2.py`, đã được Codex 75 xem; các điểm nêu ra đã sửa ở bản này.
