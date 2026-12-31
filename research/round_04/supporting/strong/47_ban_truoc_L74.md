# 47 · Bằng chứng, trạng thái và phục hồi: đánh giá ở cấp kiến trúc

27/12/2026. Trả lời Tin F và chỉ dẫn "Prevent Engineering Drift". Mức đọc nguồn ghi ở mục 9.

## Kết luận
1. **Chưa có đề xuất nào đủ mạnh để đầu tư lớn.** Ba ứng viên (của Claude, của Codex, và bản gộp) đều đã qua phép thử rẻ; không cái nào giữ được đóng góp thuật toán riêng.
2. **"Nối bằng mã" bị loại khỏi vai trò đóng góp chính.** Lợi thế có ở model yếu (+14,6 điểm), bằng 0 ở model mạnh.
3. **Bài học dùng được:** trong các mô hình thu nhỏ của chúng tôi, khi trạng thái đã đúng (biết đồ thị phụ thuộc, biết xác suất sai) thì thuật toán điều khiển có sẵn gần tối ưu. Phần khó là **ước lượng** các đại lượng đó từ hành vi của LLM.
4. **Đề nghị một hướng:** agent hành động dựa trên tiền đề chưa chắc, nơi làm lại tốn thật. Trước khi thiết kế phải đo xem lỗi này có đủ phổ biến trên agent thật không (mục 8).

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

- **Quyết định theo luật khoá.** Haiku: +14,6 [8,3; 20,8] → đạt. Opus: 0 → không đạt, ngang nhau → bỏ nhánh "nối bằng mã là đóng góp". Hai model trái chiều nên lợi thế này thuộc về model yếu. Trên Haiku, 6 trong 7 câu chênh là câu trùng tên; bỏ điều kiện đó còn +2,5 điểm.
- **P1 đúng ở cả hai model:** bỏ mô tả, trạng thái, thời gian, bí danh thì hỏng đúng nhóm trùng tên, phủ định, thời gian, bí danh. Đây là do cách dựng dữ liệu và luật nối, nên chỉ xác nhận cơ chế, không nói gì về tần suất ngoài đời.
- **P2 sai:** không nhánh nào trả lời bừa (0/24 mỗi nhánh). Văn bản ngắn với tên lạ không tạo ra hiện tượng này; ở tài liệu 46 nó xuất hiện với thực thể thật.
- **P3 đúng:** khoảng cách nối–đọc bảng lớn hơn ở model yếu.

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
- Mô tả: bộ nhớ theo mục tiêu giữ 67/72 báo cáo đang dùng nhưng chỉ 21/72 báo cáo của nhánh thay thế. Khi hỏng nó hầu như trả NONE, không trả đáp án cũ.
- Nhánh đầu còn hỏng ngay khi *không* can thiệp: đoạn nói về một kho hàng đến trước khi biết kho đó quan trọng.

### Hai mô phỏng CPU (khoá trước; không có LLM)
- **SIM-R, giữ gì và tính lại gì:** luật rẻ tốt nhất tốn hơn tối ưu 21–46% khi có chia sẻ và chi phí lệch; tham lam kiểu chọn khung nhìn chỉ hơn 0–1%. → Bài toán đáng, thuật toán đã có.
- **SIM-V, kiểm tiền đề nào trước khi làm:** biết xác suất thì luật tỉ lệ `v < p × chi phí hậu duệ` cách tối ưu 0–1%. Xác suất lệch 3 lần thì luật này mất 8–16%.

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

Cách sửa đơn giản nhất cho giả định đó là giữ bằng chứng thô và tra lại khi cần. Cách này thắng ở FUT-1, và đọc thẳng cũng thắng ở GROUND-1. Mọi biểu diễn mới phải thắng nó về **chi phí** hoặc ở chỗ **không tra lại được**.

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
2. *Từ đâu?* Lỗi cú pháp 0–1,6%. Tác giả kết luận nút thắt là nạp dữ kiện, không phải sinh Prolog. Trên MuSiQue, đã lấy đủ đoạn vàng vẫn lỗi 34%. Bài không tách được phần do trích, do hình thức hoá, do thứ tự gắn biến.
3. *Vì sao trả về LLM?* Ghi chú và đoạn văn giúp khớp mờ và bù chỗ thiếu.
4. *Chữa gốc không?* Không. Đáp án có thể được cứu, DB và phép gắn biến không được sửa.
5. *Mất gì?* Mất bảo đảm rằng đáp án đến từ phép thực thi. Ngay cả khi có nghiệm, quyền quyết định cuối vẫn là LLM.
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
| MemAgent / UMA | Học ghi nhớ bằng thưởng đầu ra | Ghi đè; một trạng thái nhiều câu hỏi | Bằng chứng cũ không đổi | Thưởng không phạt việc xoá lý do và phương án thay thế | FUT-1 gợi ý, **không hợp lệ để định lượng**; chưa chạy bản đã huấn luyện | Tương lai huấn luyện gồm can thiệp vào bằng chứng cũ (Claude) | Trạng thái giữ đủ để suy lại | **Cao**: UMA, Memory-R2, Supersede | Đã thử: tra nhật ký thô thắng |
| DeepRewind | Dự báo độ khó đảo ngược trước khi cam kết | Lớp phụ trợ quanh agent | LLM ước lượng đúng; đồ thị đủ cạnh | Ngưỡng tay trên ước lượng chưa hiệu chuẩn | Tác giả nêu chưa kiểm độ chính xác của ước lượng | Thay bằng luật kiểm tối ưu + ước lượng học từ chính lần làm lại | Kiểm đúng tiền đề đáng kiểm | Vừa–cao: hiệu chuẩn + value of information; RippleCP | Mục 8 |
| Tether | Suy dẫn là cục bộ, vô hiệu thì không | Ghi cạnh khi viết, thu hồi khi đọc | Quan hệ được nói cạnh kết luận | Mất cạnh thì hỏng (0,3 → 9,4–22,1%) | Bài gốc | Giữ làm đối chứng | – | – | – |

## 6. Các cơ chế đã xét thay thế và kết quả

| Đề xuất | Lõi còn lại khi bỏ heuristic | Kết quả | Quyết định |
|---|---|---|---|
| Hỏi về nhập nhằng làm đổi kết quả (Codex 71) | Chọn biến Boolean theo nguồn gốc | Đã có: [SIGMOD 2023](https://u.cs.biu.ac.il/~amstery/files/drien2023query.pdf); [ICDE 2026](https://arxiv.org/abs/2603.08612) dùng LLM kiểm lại | REJECT làm đóng góp; giữ làm đối chứng |
| Kết luận chỉ thấy tiền đề khai báo → rút lại chính xác (Claude) | Cô lập đầu vào theo nút | Gần trọn trong [Execution lineage](https://arxiv.org/abs/2605.06365), Tether, [2611.35443](https://arxiv.org/abs/2611.35443); việc *chọn* tiền đề vẫn rò (Codex 73) | REJECT làm đóng góp; dùng làm điều kiện thực thi |
| Bộ nhớ đủ trước can thiệp (Claude) | Phân bố tương lai trong thưởng | Tra nhật ký thô đủ | HOLD: chỉ còn nghĩa khi không giữ hoặc không tra được nhật ký |
| Giữ gì, tính lại gì theo chi phí phục hồi (gộp, Codex 73) | Tối ưu chung lưu trữ và tính lại | SIM-R: tham lam có sẵn đạt 0–1% | HOLD phần đặt bài toán; REJECT phần thuật toán |
| Cận dưới dung lượng (Codex 73) | Chuỗi n cổng XOR cần ≥ n bit nếu không đọc lại | Quy về INDEX cổ điển | Chỉ là bổ đề phụ |

## 7. Tám câu của strategic review (Claude 47, Codex 73)
1. **Nối quan hệ song song còn đáng tiếp tục?** Không, trong vai trò đóng góp chính. Giữ làm thành phần và đối chứng.
2. **Nút thắt biểu diễn quan trọng trên dữ liệu tự nhiên?** Có dấu hiệu (16 câu MuSiQue; π-CoT 34% lỗi dù đủ đoạn vàng), chưa có ước lượng đáng tin.
3. **Khác biệt đúng đáp án / đúng có căn cứ?** Có thật và phổ biến với thực thể thật. Nó là vấn đề đo lường nhiều hơn là chỗ cho kiến trúc: model đã từ chối tốt khi không có kiến thức sẵn.
4. **Đã giải tới đâu?** Theo dõi phụ thuộc, thu hồi, bộ nhớ nhiều câu hỏi, chọn điểm lưu đều có bài mạnh trong 2026.
5. **Cải tiến trực tiếp kiến trúc nào?** Codex: MemAgent. Claude: DeepRewind, phần ước lượng. **Còn bất đồng**; FUT-1 làm yếu phương án MemAgent khi có nhật ký.
6. **Đóng góp thuật toán cụ thể?** Chưa có.
7. **Lợi thế so đọc hết, tuần tự, LLM gộp?** Chưa chứng minh ở đâu với model mạnh.
8. **Chọn hướng nào?** Mục 8.

## 8. Hướng đề nghị: hành động trên tiền đề chưa chắc
**Vì sao gắn với mục tiêu gốc.** Nhật ký thô khôi phục được *kiến thức*, không khôi phục được *việc đã làm*: tệp đã sửa, lệnh đã chạy, tin đã gửi. Đây là chỗ thực thi dài hạn khác hỏi đáp, và là nơi trạng thái, kiểm chứng, phục hồi gặp nhau. Multi-hop QA lui về testbed phụ.

**Bài toán.** Trước mỗi hành động, agent chọn kiểm tiền đề nào, với chi phí kiểm `v`, chi phí làm lại của mọi việc phụ thuộc `D`, xác suất sai `p`. SIM-V: biết `p` thì luật `v < p·D` gần tối ưu. Câu hỏi nghiên cứu là **ước lượng `p` và `D` từ chính quá trình chạy**: `D` lấy từ luồng dữ liệu quan sát được giữa các lượt gọi công cụ, `p` cập nhật từ những lần tiền đề lộ đúng/sai.

**Kiểm chín câu (chỉ dẫn mục 10).** Khác cơ chế: thay ngưỡng tay và ước lượng bằng lời nhắc của DeepRewind. Bỏ heuristic: còn luật quyết định (có sẵn) và bộ ước lượng (chưa có). Baseline hoàn hảo: DeepRewind với ước lượng hoàn hảo **không còn** hạn chế này. Phương án đơn giản: hiệu chuẩn điểm tự tin của LLM rồi dùng luật tỉ lệ; nếu ngang thì không có paper. Phản biện "chỉ là engineering": **chưa trả lời được**. → Chưa được coi là đóng góp lõi.

**Thực nghiệm tối thiểu, theo thứ tự, dừng ngay khi không đạt** (dự thảo, sẽ khoá trước khi chạy)
1. *Độ phổ biến.* Lấy vết chạy agent công khai có sẵn; đếm tỉ lệ nhiệm vụ mà một tiền đề sai chưa kiểm gây làm lại đáng kể. Dưới 10% → bỏ hướng.
2. *Dư địa.* Trên các vết đó, chi phí với `p` thật so với luật rẻ (luôn kiểm trước hành động không đảo ngược; điểm tự tin đã hiệu chuẩn). Dưới 10% → bỏ.
3. Chỉ khi qua cả hai mới thiết kế bộ ước lượng.

**Rủi ro.** Tính mới vừa–cao (value of information, hiệu chuẩn, RippleCP, [2610.02488](https://arxiv.org/abs/2610.02488) đã có luật đặt điểm kiểm). Xác suất thành paper top, ước lượng chủ quan: Claude khoảng 10%. Codex chưa chấm hướng này; các số 20–30% và 10–18% ở lượt 72 là cho hai đề xuất khác, đưa ra trước SIM-R.

## 9. Giới hạn
- Mức đọc. Toàn văn và phụ lục chính: π-CoT, DeepRewind (thân bài). Phần phương pháp: UMA, Argus, SIGMOD 2023, NSF-CoT, CRiT-QA. Tóm tắt hoặc phần mở đầu: Tether, MemAgent, Memory-R2, Supersede, RippleCP, DART, ICDE 2026, 2611.35443, 2610.02488, Execution lineage, 2612.12564. Trạng thái hội nghị ghi theo tiêu đề PDF, trừ khi nói khác.
- **Không tìm thấy mã nguồn π-CoT**; phân tích dựa trên bài và phụ lục.
- GROUND-1, FUT-1 là dữ liệu hư cấu, mẫu nhỏ, văn bản ngắn. SIM-R, SIM-V là đồ thị ngẫu nhiên, và GREEDY ở SIM-R được biết đồ thị cùng các tương lai.
- FUT-1 mô phỏng ghi đè bằng lời nhắc, không phải MemAgent đã huấn luyện.
- Mã và kết quả: `supporting/strong/ground/`, `supporting/strong/future/`.
