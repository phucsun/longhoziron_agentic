# 41 · Từ "dừng hay đọc" sang "đóng truy vấn": hiểu lỗi, can thiệp, phương pháp chạy được
> **Cập nhật cùng ngày:** tài liệu 42 mổ lại CLOSE. Như một luật dừng, nó không hơn "trần 4–5 vòng + xem 5 đoạn BM25" trên log. Quyết định REFINE ở mục 1 được thay bằng tài liệu 42.

26/12/2026. Đã qua phản biện Codex 53; đính chính liên quan nằm ở đầu tài liệu 42. Mọi số ở đây là **thăm dò** trên 256 câu E2 đã dùng. Nhãn: Claude và Codex gán độc lập rồi mới so; nhãn đủ hay thiếu trùng 88% (kappa 0,77), nút thắt trùng 84% (kappa 0,75). Bảng: `supporting/actions/summary.txt`.

## 1. Quyết định
| Thành phần | Quyết định | Vì sao |
|---|---|---|
| Khớp chuỗi đáp án làm thước "đủ" | **REJECT** (chỉ còn là tín hiệu phụ) | sai cả hai chiều, mục 2 |
| Mở lại nguồn để *tìm thêm dữ kiện* | **hạ xuống HOLD** | 45/59 vòng là khớp giả; 7 câu thật thì PARSER đều tự lấy lại được |
| Mở lại nguồn để *biết chắc không còn gì* | **REFINE**, thử trong AX-1 và vòng kín | nhóm "kho không có dữ kiện" chiếm 8/24 câu hết lượt |
| Cổng đọc ba tín hiệu | KEEP làm mốc | chưa có số vòng kín |
| Ép trả lời | KEEP làm mốc, **chỉ khi hết lượt** | áp cho mọi câu thì sửa 14, hỏng 22 |
| Bộ chọn nhiều hành động | **HOLD** chờ AX-1 | đã có nhiều bài; chưa có bằng chứng cần học |
| Phương pháp CLOSE (mục 6) | **REFINE**: mã chạy được, chưa có kết quả vòng kín | bản 1 hỏng trên log, bản 2 sửa đúng nguyên nhân |

## 2. Phủ nguồn khác trả lời được
| Đại lượng | Nghĩa | Thước cũ có đo không |
|---|---|---|
| A. phủ nguồn | có mảnh từ mọi đoạn vàng | có (`led`) |
| B. đủ mảnh | mảnh giữ đủ dữ kiện cần | không |
| C. đủ để kết luận | suy ra được đáp án từ mảnh | không; trước dùng chuỗi đáp án thay thế |
| D. nhất quán | mảnh không mâu thuẫn, đúng thực thể | không |
| E. đủ cho *mô hình này* | mô hình thật sự suy ra được | gián tiếp (nhánh F) |
| F. đúng | đáp án khớp nhãn | strict, nhưng strict chấm nhầm nhiều |

**73 câu PARSER sai theo strict** (số đếm là phần hai bên cùng gán):

| Nút thắt | Cả hai | Claude / Codex | Nghĩa |
|---|---:|---:|---|
| Chấm hoặc nhãn sai | **36** | 37 / 42 | "Virginia Woolf" bị tính sai vì nhãn là "Adeline Virginia Woolf" |
| Kho không có dữ kiện | **11** | 11 / 11 | đoạn văn chỉ nói nơi *mất*, câu hỏi hỏi nơi *sinh* |
| Chưa lấy đoạn cần | 8 | 12 / 8 | phần lớn là **trả lời quá sớm** |
| Không kết thúc | 3 | 6 / 3 | đã có đáp án mà vẫn hỏi tiếp |
| Trích thiếu | 2 | 2 / 5 | |
| Suy luận hoặc nối sai | 1 | 5 / 4 | |

- "25% sai dù đủ mảnh" **không phải chủ yếu do suy luận**. Trong 30 câu đã trả lời, đủ mảnh mà sai, 22 câu là do chấm hoặc nhãn.
- Độ đúng của PARSER là 71,5% theo strict. Tính cả 31 câu đã trả lời mà hai bên cùng cho là lỗi chấm hoặc nhãn thì là 83,6%. Con số này **chỉ sửa một chiều**: chưa soát 183 câu được chấm đúng.
- Khớp chuỗi sai theo cả hai chiều. *Báo đủ nhầm*: "Santiago" có mặt nhưng là nơi mất. *Báo thiếu nhầm*: "American-Swiss" với nhãn "CHE".
- Tối đa khoảng 26 câu (10%) còn sửa được bằng phương pháp. E2 ít dư địa về độ đúng; đây là lý do cần MuSiQue.

## 3. Mổ lại "52/59"
59 vòng thuộc 19 câu được chọn khi cùng lúc: đoạn điểm cao đã ở trong sổ, đoạn đáp án đã có mảnh, chuỗi đáp án chưa tới lead, không phải câu so sánh. **Có sai lệch chọn mẫu**: điều kiện dùng nhãn vàng và chuỗi đáp án, và 3 câu dài chiếm 29/59 vòng.

| | Vòng | Câu |
|---|---:|---:|
| Đoạn có dữ kiện thật còn thiếu | **10** | 7 |
| Khớp giả: chuỗi có mặt nhưng không nói điều được hỏi | **45** | 9 |
| Không cần mở | 4 | 3 |

(Nhãn Codex; Claude đọc riêng ra 10 vòng thật và 43 vòng khớp giả.) Cả 7 câu thật, PARSER đọc lại và **tự lấy được**. Vậy lợi ích *độ đúng* của việc mở lại, trên quỹ đạo gốc, gần bằng 0 trong nhóm này. Ngoài nhóm này còn vài ca mảnh dùng "She/Her" làm mất tên (hqa-160, 2wiki-1375). Mốc "52 lần mở trúng" ở tài liệu 40 không được dùng làm bằng chứng lợi ích nữa.

Hai việc phải tách: mất 9% lần nhận đoạn mới là do **luật đọc** ngưỡng 0,7; mở đoạn là **thao tác cộng thêm**, không cần luật đó.

## 4. 24 câu hết lượt
363 vòng, trong đó 257 vòng nằm sau đoạn mới cuối cùng. Bảng từng câu ở `summary.txt`.

| Loại | Số câu (Claude / Codex) | Ép trả lời đúng (theo nhãn Claude) | Điều cần làm |
|---|---:|---:|---|
| Kho không có dữ kiện | **8 / 8** | 2, đều là đoán | kết luận, không tìm nữa |
| Đã đủ, không kết thúc | 7 / 4 | 5 | kết luận |
| Nhãn hoặc câu hỏi sai | 5 / 7 | 2 | không tính |
| Chưa lấy đoạn cần | 3 / 2 | 0 | đổi truy vấn |
| Suy luận hoặc trích thiếu | 1 / 3 | 0 | mở hoặc suy luận lại |

- 21 trong 24 câu lead **chưa từng viết** thẻ `<answer>`. hqa-146 và 2wiki-12036 có viết nhưng quên đóng thẻ, vòng lặp không nhận. hqa-146 đã trả lời đúng "2009".
- Đọc dài không gây lỗi: đa số ca, lỗi có trước đó. Đọc dài gây **chi phí**.
- Trong 9 câu ép trả lời cứu được ở nhóm này, 2 là đoán khi kho không có dữ kiện và 2 là câu hỏi sai. Phần cứu chắc chắn chỉ khoảng 5 câu.
- Có lỗi ngược: 6 câu (cả hai cùng gán) **trả lời sớm** khi thiếu đoạn. Dừng sớm hơn không sửa được nhóm này.

## 5. Lợi ích oracle tập trung ở đâu
Theo lượt đọc chunk, 256 câu:

| | Oracle đủ mảnh | Trần 6 vòng |
|---|---:|---:|
| Tổng tiết kiệm | 35,6% [28,1; 42,1] | 27,1% [20,9; 32,6] |
| Trung vị mỗi câu | **0** | **0** |
| p90 / p95 / lớn nhất (lượt đọc) | 16 / 40 / 60 | 18 / 40 / 45 |
| Câu có lợi | 68 | 35 |
| Phần của 10 câu lớn nhất | 40% | 40% |
| Độ nhạy: bỏ 10 câu / 24 câu lợi nhất | 25,6% / 13,2% | 19,8% / 6,7% |

- Oracle ở đây tính theo mảnh lead **thật nhận**, nên 10 câu chiếm 40%; con số "hơn nửa" trước đây dùng định nghĩa khác.
- Cả 10 câu lớn nhất đều **hết lượt**. Trần 6 lấy được 67–82% phần của từng câu mà không cần nhận diện gì.
- Lợi ích nằm ở vài quỹ đạo, không ở đa số. Đây là cách hỏng có nghĩa (không biết kết thúc), không phải ngoại lai để bỏ. Kết quả chính luôn giữ đủ 256 câu.

## 6. Không gian hành động
| Hành động | PARSER | Đã có ở |
|---|---|---|
| Tìm mới | có, luôn đọc mọi chunk | mọi bài |
| Mở lại nguồn | ngầm: hỏi lại thì đọc lại | A-RAG (`chunk_read`, có danh sách chunk đã đọc), MemReread |
| Suy luận trên mảnh | ngầm trong phần nghĩ | ACE (RETRIEVE hay THINK) |
| Kết luận | có, nhưng lead phải tự làm | BeliefRAG, Stop-RAG, CGDP (cổng "cạn" theo độ lặp và độ mới), DAS |

**Trả lời câu hỏi trung tâm:** chọn giữa tìm, mở lại và suy luận **không phải ý tưởng mới**. Phần còn đáng thử hẹp hơn: trong kho *hữu hạn*, mở đoạn nguồn cho biết đoạn đó có dữ kiện hay không. "Cạn" khi đó dựa trên việc đã xem nguyên văn, thay vì dựa trên việc truy vấn trông lặp lại như CGDP. Giới hạn: chỉ chắc với các đoạn đã mở, không chắc với đoạn BM25 xếp thấp.

**Bốn loại trạng thái nhớ:** mảnh đã trích (PARSER có), nguồn đã thấy và đã mở, truy vấn đã thử, thông tin còn thiếu. CLOSE dùng ba loại đầu. Loại thứ tư cần LLM tự khai; S2G-RAG đã làm, nên chưa thêm.

### CLOSE
```
L: đoạn đã có mảnh   M: đoạn đã mở   k = 0
lặp tối đa T lượt:
  lead viết q, hoặc trả lời → xong
  đọc các chunk có u(điểm đoạn chưa có trong L, số truy vấn, độ giống truy vấn cũ) ≥ θ
  nếu có đoạn mới: thêm vào L; k = 0
  ngược lại J = đoạn điểm ≥ 0,7·max CHƯA thuộc M, kể cả khi reader không trích gì (tối đa 3)
      J khác rỗng: đưa nguyên văn J; M ∪= J; L ∪= J; k = 0
      J rỗng: k += 1        # mọi đoạn điểm cao của truy vấn này đã được xem
  nếu k = 2: kết luận một lượt từ mảnh + đoạn trong L
hết lượt: kết luận như trên
```
Mỗi lần k về 0 phải thêm một đoạn vào L hoặc M, nên vòng lặp chắc chắn dừng sau tối đa 2·(2N+1) truy vấn, N là số đoạn. Đây chỉ là bảo đảm dừng, không bảo đảm đúng. Chi phí thêm: vài trăm token mỗi lần mở, không gọi thêm LLM để quyết định.

**Bản 1 hỏng, và vì sao.** Bản đầu chỉ mở đoạn đã có mảnh, nên "đóng" cả khi reader chưa trích gì và chưa ai xem nguồn. Đếm trên log E2 (`trigger.txt`):

| Luật | Bớt vòng | Câu mất đoạn vàng tới sau (đang đúng) | Đoạn mở mỗi câu |
|---|---:|---:|---:|
| Đếm hụt 2 | 37% | 22 (12) | 0 |
| Đếm hụt 3 | 28% | 10 (5) | 0 |
| Trần 6 | 27% | 5 (2) | 0 |
| CLOSE bản 1 | 31% | 18 (9) | 0,6 |
| **CLOSE bản 2** | **25%** | **2 (0)** | 1,3 (~180 token) |

Bản 2 tốt hơn trần 6 về số câu mất nguồn ở mức tiết kiệm gần bằng. Ba giới hạn: chênh chỉ 3 câu; bản 2 được sửa *sau khi* nhìn chính các ca này; và "đã xem" chưa chắc lead dùng được. Sau khi mở đoạn lead sẽ hỏi khác, nên log không thay được vòng kín.

**Lý thuyết đơn giản nhất.** Nếu mỗi lần hỏi lại có xác suất hụt độc lập, hụt nhiều lần chỉ làm niềm tin giảm dần. Mở nguyên văn loại bỏ nguyên nhân "reader trích sót", chỉ còn "sai đoạn" hoặc "không có". Vì thế sau khi mở, một lần hụt nói được nhiều hơn. Điều này sai nếu lead đọc nguyên văn cũng sót, và AX-1 nhánh O đo một phần chỗ đó (O chỉ mở đoạn đã có mảnh; nhánh N gần hơn với phần mở thêm của bản 2).

## 7. AX-1: can thiệp tại cùng trạng thái
Đã viết, test, khoá tiêu chí, xếp sau ST-1. Mỗi câu một trạng thái: vòng hụt đầu tiên (119 câu "kẹt") hoặc lúc lead muốn trả lời (137 câu "xong").

| Nhánh | Token bằng chứng | Phân biệt điều gì |
|---|---:|---|
| A trả lời ngay | 172 | mốc |
| O mở đoạn cũ | 456 | trích thiếu |
| N thêm cùng số đoạn mới | 454 | dừng sớm; đồng thời là đối chứng "chỉ thêm chữ" |
| R suy luận lại từng bước | 172 + đầu ra dài | suy luận |
| ON mở + 5 đoạn mới | 1.177 | chính sách cố định mạnh, đắt hơn |
| C tiếp tục thật rồi ép trả lời | theo log | giá trị của đọc tiếp |

Nếu một nhánh cố định ngang bộ chọn, **bỏ bộ chọn**. 256 câu và độ lệch nhỏ khiến phép này chỉ phát hiện được chênh cỡ 3–5 điểm.

## 8. Baseline và ablation (một mã, chỉ khác công tắc)
| Nhánh | Thêm gì |
|---|---|
| PARSER | bản gốc |
| B1 | sửa lỗi "unknown" |
| B1F | + ép trả lời, nhận thẻ quên đóng |
| G3 / G3F | cổng ba tín hiệu, không / có ép trả lời |
| CAP6 | G3F + trần 6 |
| MISS2 | G3F + dừng sau 2 lần hụt, không mở đoạn |
| JUDGE, SAME | dừng theo LLM tự phán, theo đáp án lặp: **bản rút gọn theo ý** S2G-RAG/SIM-RAG và TASR, không phải tái lập |
| CLOSE | đề xuất (bản 2) |
| CLOSE-v1 | chỉ mở đoạn đã có mảnh |
| CLOSE-fo, CLOSE-gate | bỏ đoạn nguồn lúc kết luận; bỏ cổng đọc |

Đóng góp của CLOSE chỉ được tính bằng **CLOSE − MISS2** và **CLOSE − CAP6**. Cả ba đều đã có ép trả lời, nên phần lợi của ép trả lời không lẫn vào.

**Kiểm mã.** Phát lại từ cache E2, không gọi model: nhánh PARSER trùng hệt 255/256 quỹ đạo và kết quả, B1 trùng 256/256. Câu lệch duy nhất (hqa-29) là do bản gốc cứu đáp án in đậm bằng cách nhìn nhãn vàng; mã mới bỏ quy tắc đó cho mọi nhánh.

**B1 đã xong (strict, 256 câu).** PARSER 71,5 → B1 73,8 (+2,3 [−0,8; +5,9], chưa đạt tiêu chí khoá) → B1F 76,6 (ép trả lời thêm +2,7 [+0,8; +5,1], sửa 7, hỏng 0). B1F là mốc phải vượt. P5a chỉ 1,2% (<3%): trên E2, đổi cách đọc khi bế tắc gần như không tăng được độ đúng. **CLOSE ở E2 vì vậy chỉ có thể thắng về chi phí**; lợi về độ đúng, nếu có, phải thấy trên MuSiQue.

## 9. Bốn giới hạn → bốn việc
| | Phủ ≠ trả lời được | Nguồn đã đọc còn ích | Quỹ đạo đắt không tiến triển | Đọc/không đọc là chưa đủ |
|---|---|---|---|---|
| Bằng chứng | 36/73 lỗi chấm, 11/73 kho thiếu | 7 câu, đều tự phục hồi | 257/363 vòng sau đoạn mới cuối | 6 câu dừng sớm, 4–7 câu không kết thúc |
| Đã có | Sufficient Context, SURE-RAG | MemReread, A-RAG | CGDP, Stop-RAG, DAS | ACE, BeliefRAG |
| Còn yếu | thước tự động | lợi độ đúng rất nhỏ | tín hiệu lặp không biết đã xem đủ nguồn chưa | chưa rõ có cần học |
| Sửa | chấm nghĩa mù trên cặp lệch | mở nguồn để đóng truy vấn | luật đóng | AX-1 trước |
| Phép nhỏ nhất | đã làm | AX-1: O − N | CLOSE − MISS2 | AX-1: theo tầng − cố định |
| Nguy cơ trùng | cao | cao | **cao** (CGDP) | cao |
| Khái quát | cần MuSiQue | kho dài | kho mở thì "đóng" yếu đi | |

## 10. Tính sạch của dữ liệu
116 câu P8 "xác nhận" **nằm trọn trong 256 câu E2**. Từ nay gọi là *kiểm lại có tiêu chí khoá*. Chỉ 24 câu P7 (112K) nằm ngoài. Tập xác nhận độc lập cho ST-2: **397 câu MuSiQue 16K** (3–4 chặng), chưa chạy, danh sách và mã băm đã khoá. Chi tiết: `supporting/actions/OVERLAP.md`.

## 11. Khi nào bỏ CLOSE
1. AX-1: cả O lẫn N đều không hơn A → đưa nguyên văn không có ích; CLOSE thu về MISS2, gần với cổng "cạn" của CGDP. Bỏ như đóng góp.
2. ST-2: CLOSE không hơn CAP6 cả về độ đúng lẫn token → dùng CAP6.
3. MuSiQue có ít câu kẹt → hiện tượng này là đặc thù của 2Wiki, nơi nhiều câu hỏi thiếu dữ kiện trong kho.

**Chưa có gì cho thấy CLOSE thắng.** Phần có bằng chứng tới nay là chẩn đoán lỗi, không phải phương pháp.
