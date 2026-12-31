# Tài liệu 45 · Quan hệ để ngỏ biến: hiện đứng ở đâu

*26/12/2026. Thay cho tài liệu 44. Mọi số đo ở đây là thăm dò trên tập phát triển, n nhỏ. Tập 397 câu MuSiQue vẫn đóng.*

> **Cập nhật:** [tài liệu 46](46_why_join_failed.md) giải thích khoảng cách 2/16 và 12/16. Khoảng nửa số câu trong mẫu không có đủ căn cứ trong văn bản, và phần tăng của bản vá một phía ở các câu đó chủ yếu là đoán.

## Kết luận

1. **Ý tưởng đúng về nguyên lý.** Câu hỏi nhiều chặng không bắt buộc đọc tuần tự. Worker độc lập vẫn giải được nếu gửi quan hệ thay vì đáp án.
2. **Chưa có đóng góp bảo vệ được.** Trích song song, nối và đọc lại chỗ đứt đều đã có bài rất gần. Claude và Codex cùng kết luận này.
3. **Vá chỗ đứt bằng tín hiệu hai phía không đạt tiêu chí đã khoá.** Nó đúng 11/16 câu, bản vá một phía đơn giản hơn đúng 12/16.
4. **Chưa thấy lợi thế độ đúng.** Truy xuất tuần tự đúng 11/16 với khoảng 1/5 số token. Đọc cả 16K một lượt đúng 14/16.
5. **Mẫu MuSiQue 16K này không phân biệt tốt khả năng nối.** Ở 8/16 câu, chặng cuối chỉ có một ứng viên, và 6 trong 8 ứng viên đó đúng luôn.
6. **Quyết định: HOLD kiến trúc nối-vá, bỏ tín hiệu hai phía.** Bước kế tiếp là đổi bộ thử rồi kiểm cơ chế tính công ở mục 13.

## Các tên gọi

| Tên | Nghĩa |
|---|---|
| Quan hệ để ngỏ | worker ghi "sông chảy qua X là Y" cho mọi X, dù chưa biết câu hỏi cần X nào |
| Bảng | tập các bộ (quan hệ, chủ thể, giá trị, nguồn) gộp từ mọi worker |
| Nối cứng | mã ghép các bộ khi tên trùng nhau, không gọi model |
| Chỗ đứt | chặng không có bộ nào khớp với giá trị của chặng trước |

## 1. MapReduce gốc

[LLM×MapReduce](https://aclanthology.org/2025.acl-long.1341) (ACL 2025): mỗi worker trả thông tin trích, lý lẽ, đáp án và độ tin cậy. Mảnh ghi "NO INFORMATION" bị bỏ trước khi gộp. Chúng tôi đã đối chiếu với mã công bố.

## 2. Chain-of-Agents gốc

[CoA](https://arxiv.org/abs/2406.02818) (NeurIPS 2024): các worker đọc nối tiếp và chuyền bản tóm tắt. Bài viết rằng với worker độc lập, "it is impossible to answer hop two while the answer of hop one is held by another worker".

## 3. Hạn chế đo được

- **MapReduce:** worker vứt dữ kiện chặng sau vì không thấy nó liên quan. Trên dữ liệu hư cấu, nó đúng 0/24 lượt. Chỉ bỏ bước vứt thì đúng 12/12 khi có 4 dữ kiện cạnh tranh và 0/12 khi có 40.
- **CoA:** về lý thuyết, một lượt đọc với bộ nhớ nhỏ phải mất tin khi có nhiều dữ kiện cạnh tranh tới trước. **Thực tế không thấy.** Với Claude, CoA đúng 12/12 ở mỗi thứ tự, kể cả khi có 40 dữ kiện. Dự đoán ban đầu của chúng tôi bị bác ở quy mô này.

## 4. Giả định bị thách thức

Câu của CoA gộp bốn loại phụ thuộc làm một.

| Phụ thuộc | Có buộc tuần tự không |
|---|---|
| Logic: kết luận cần nhiều tiền đề | Không. Các tiền đề có thể tìm cùng lúc |
| Thông tin: cần biết X để *tìm chọn lọc* đoạn về X | Có, nếu muốn đọc ít. Không, nếu chịu đọc hết |
| Thực thi: thao tác sau chờ thao tác trước | Tuỳ kế hoạch |
| Truyền thông: phải gom đủ bằng chứng về một nơi | Phải gom, nhưng một vòng là đủ nếu tin nhắn đủ lớn |

Câu của CoA đúng khi worker chỉ gửi đáp án. Nó không đúng khi worker gửi quan hệ. Không nên diễn giải thêm là CoA sai về thực nghiệm.

## 5. Ý tưởng

Tuần tự là một *đánh đổi*, không phải yêu cầu của bài toán. Trả bằng số vòng thì đọc ít. Trả bằng tổng token và cỡ tin nhắn thì chỉ cần một vòng đọc.

## 6. Kiến trúc đã thử

```text
câu hỏi ─► kế hoạch r1(a,x) ∧ r2(x,y) ∧ r3(y,?)
đoạn 1 ─► worker ┐
đoạn 2 ─► worker ┼─► bảng ─► nối ─┬─ đủ đường ─► đáp án + nguồn
đoạn 3 ─► worker ┘                └─ đứt ở r_j ─► đọc lại r_j ─► nối tiếp
                                      ▲ giá trị từ bên trái: x đã biết
                                      ▲ ứng viên từ bên phải: các y nối tới đáp án
```

## 7. Công thức

- Kế hoạch: `Q(z) = ∃x₁…x_{k−1}: r₁(a,x₁) ∧ … ∧ r_k(x_{k−1},z)`, cộng các ràng buộc `C`.
- Bảng: `T = ⋃_c E(c)`, mỗi bộ `t = (j, u, v, nguồn)`. Phép hợp không phụ thuộc thứ tự worker.
- Gán một phần: `θ` gắn giá trị cho một số biến, mỗi giá trị kèm nguồn.
- Trạng thái dùng chung là `(Q, T)`. Từ đó đọc ra:

| Cần biết | Đọc từ trạng thái |
|---|---|
| Đáp án | phép gán đủ mọi quan hệ |
| Thiếu gì | quan hệ đầu tiên không có bộ khớp |
| Hỏi gì tiếp | `r_j` với chủ thể đã biết |
| Mâu thuẫn | hai phép gán đủ cho hai đáp án |
| Dừng | có phép gán đủ và đã kiểm nguồn, hoặc hết ngân sách |

**Điểm mù:** "không có trong bảng" không phân biệt được "không tồn tại" với "worker bỏ sót". Tệ hơn, một đường sai hoàn chỉnh che được đường đúng bị đứt.

**Diễn đạt được:** bắc cầu, nhiều ràng buộc, so sánh, đếm, thời gian, số học đều viết được bằng phép toán bảng. Đếm và phủ định cần bảng *đầy đủ*, nên hỏng ngay khi sót một bộ. Quan hệ chỉ ngụ ý trong văn bản là chỗ yếu nhất (mục 11).

## 8. Giả mã

```text
ĐỌC-NỐI-VÁ(Q, các đoạn, B):
  T ← hợp các bộ worker trích song song
  i, θ ← đi xa nhất có thể trên T từ hằng a
  khi i ≤ k và còn ngân sách B:
      U ← chủ thể của các đường nối đủ r_{i+1}..r_k          # ứng viên bên phải
      v ← đọc 5 đoạn BM25 cho r_i(θ, ?), gợi ý U
      i, θ ← đi tiếp trên T sau khi gắn v
  trả θ(z) cùng nguồn, hoặc "thiếu r_i"
```

## 9. Chi phí

`N` đoạn, `W` worker chạy cùng lúc, `k` chặng, `n_j` số bộ của quan hệ `j`, `s` số chỗ đứt.

| | Lượt đọc | Độ sâu nối tiếp | Tin nhắn phải giữ |
|---|---|---|---|
| MapReduce | N | ⌈N/W⌉ + 1 | N bản tóm tắt |
| CoA | N | N + 1 | một bản tóm tắt |
| Truy xuất tuần tự | k lượt, mỗi lượt 5 đoạn | k | k giá trị |
| Đọc-nối-vá | N + s lượt, tức N + 5s đoạn | ⌈N/W⌉ + s | Σ n_j bộ |

- `N` tính theo lượt gọi worker. Mỗi lượt vá đọc 5 đoạn BM25 ngắn. Độ sâu là số vòng lý tưởng, chưa phải thời gian đo được.
- Bước lập kế hoạch cộng 1 cho mọi hệ dùng kế hoạch.
- **Đọc song song có lợi khi** đủ worker, `k` lớn, `s` nhỏ, `n_j` nhỏ, và khó tìm đoạn bằng từ khoá.
- **Thua khi** truy xuất tốt. Trên MuSiQue, khi biết chủ thể thì đoạn đúng nằm trong 5 đoạn đầu ở 95% trường hợp với kho 130 đoạn, và 84% với kho 9.431 đoạn.
- Trên một máy chỉ chạy một lượt mỗi lúc (`W = 1`), không có lợi ích độ trễ.
- Bùng nổ ứng viên xảy ra ở phép nối. Trường hợp xấu là tích các `n_j` nếu mọi khoá trùng nhau. Tên trùng và bí danh làm nó nặng thêm.
- [Beame, Koutris và Suciu](https://arxiv.org/abs/1306.5972) (PODS 2013) đã có lý thuyết đánh đổi số vòng và truyền thông cho phép nối song song. Chặn của họ không tự áp dụng cho LLM.

## 10. Bài gần nhất

| Bài | Phần trùng |
|---|---|
| [SLIDERS](https://arxiv.org/abs/2604.22294) | trích song song thành bảng, có nguồn, đối soát và trả lời bằng SQL |
| [DocSage](https://arxiv.org/abs/2603.11798) | bảng nối được; khoá ngoại không khớp thì có thể truy xuất lùi có đích. **Gần như chính là "đứt thì đọc lại"** |
| [Argus](https://arxiv.org/abs/2605.16217) | đồ thị bằng chứng, tìm mảnh còn thiếu, phái nhiều bộ tìm song song |
| [Abductive RAG](https://arxiv.org/abs/2511.04020) | phát hiện thiếu, sinh tiền đề thiếu rồi kiểm |
| [He và cộng sự 2021](https://arxiv.org/abs/2101.03737) | suy luận hai chiều trên đồ thị tri thức |
| [SR-RAG](https://aclanthology.org/2026.findings-acl.1922.pdf) | truy vấn có biến và phép thế |
| [EGAS](https://neurips.cc/virtual/2026/160062) | tách thành ẩn số, tác tử song song, sổ bằng chứng. Mới đọc tóm tắt |
| [Khung phân rã nhiễu](https://arxiv.org/abs/2506.16411) (ICLR 2026) | phân tích khi nào chia đoạn có lợi, gồm phụ thuộc chéo đoạn |

SLIDERS và DocSage phải là đối thủ mạnh trong mọi thí nghiệm sau. Bản OPEN của chúng tôi **không** phải là cài đặt lại hai bài đó.

## 11. Bằng chứng

### So sánh trên văn bản thật (JR-1, sau sửa lỗi)

16 câu MuSiQue phát triển, 16K token, 3–4 chặng, Claude Opus 5.5 mức suy luận thấp. Các nhánh có đọc theo chặng dùng chung kế hoạch vàng.

| Nhánh | Đúng (cùng một luật chấm) | Độ sâu | Token vào mỗi câu |
|---|---|---|---|
| Đọc cả văn bản một lượt | 14 | 1 | 24,6K |
| Truy xuất tuần tự, BM25 top 5 | 11 | 3,25 | 6,2K |
| Để ngỏ + nối cứng | 2 | 1 | 27,7K |
| Để ngỏ + model đọc bảng (có câu hỏi gốc) | 12 | 2 | 29,2K |
| Nối, vá một phía | **12** | 2,44 | 30,5K |
| Nối, vá hai phía (đề xuất) | **11** | 2,44 | 30,6K |

Luật chấm bỏ định dạng, phần trong ngoặc và mệnh đề phụ, áp như nhau cho mọi nhánh. Luật khoá ban đầu cho 13, 8, 2, 11, 12, 11. Cột đó thiệt cho truy xuất tuần tự vì câu trả lời của nó dài hơn, nên không dùng để nói vá thắng tuần tự.

- **Lần chạy đầu có lỗi mã.** Phép nối bỏ qua hằng ở chặng đầu, nhận cả bộ ghi "NONE", và chọn đường theo thứ tự hàng. Codex 65 phát hiện. Khi đó hai bản vá cùng đúng 6 câu theo luật khoá. Kết quả cũ vẫn lưu.
- **Tín hiệu hai phía:** 23 chỗ đứt, ứng viên bên phải chứa giá trị đúng ở 9 chỗ. Đọc lại trúng 13/23, bản một phía trúng 15/23.
- **Khớp tên còn lỏng.** "Germany" được coi là khớp "East Germany" ở một câu, nên đáp án đúng nhưng đường suy luận sai. Số đọc lại trúng vì vậy hơi cao.
- Chênh 1 câu trên 16 không phân biệt được các nhánh gần nhau. Kết luận chắc chỉ là: không đạt mức hơn 2 câu đã khoá.
- Hỏi không kèm văn bản, Claude vẫn đúng 2/16 theo luật chấm cũ, khoảng 5/16 khi Claude đọc tay (chưa kiểm độc lập). Trí nhớ có ảnh hưởng.

### Lối tắt của MuSiQue 16K (MASK-1b và đối chứng không model)

Cùng một bảng, chỉ chọn ô trả lời:

| Cách chọn | Đúng /16 |
|---|---|
| Nối cứng | 2 |
| Claude, thấy tên thật | 10 |
| Claude, chỉ thấy mã E1, E2… | 10 (9 nếu buộc trả đúng một mã) |
| **Không dùng model:** lấy ô chặng cuối có đường nối ngược dài nhất | 9,4 (kỳ vọng) |
| Không dùng model: đoán ngẫu nhiên một ô ở chặng cuối | 7,2 (kỳ vọng) |
| Trần: ô đúng có trong bảng | 11 |

**Chưa có bằng chứng** model đọc bảng thắng nhờ suy luận nối mềm, vì luật đơn giản đã gần bằng. Cũng chưa loại trừ được khả năng đó: luật đường ngược vẫn dùng một phần phép nối. Quan hệ cuối, như "hiệp ước nào nhường đất tới sông này", thường chỉ có một bộ trong 16K. Bản MASK-1 đầu tiên kết luận là nhờ trí nhớ. Kết luận đó sai do đề bài thiếu ánh xạ và không yêu cầu trả mã, nay đã rút.

→ Bộ thử tiếp phải có nhiều thực thể cạnh tranh ở **mọi** chặng, đặc biệt chặng cuối, và phải báo điểm của luật không model này. Thiết kế Codex 66 đề xuất: 24 câu hư cấu, ba quan hệ một-một giữa bốn nhóm, mỗi nhóm tám thực thể. Mọi đáp án cuối đều có đường ngược đầy đủ, chỉ hằng đầu phân biệt được đường đúng. Đoán mò chỉ đạt 1/8. Chấm cả đường lẫn đáp án.

### Vì sao nối đứt (UR-1)

Trên 8 câu, 27 chặng: trích để ngỏ bắt được 17, hỏi thẳng với chủ thể vàng ở đúng đoạn bắt được 19. Nhiều chỗ hụt vì văn bản không nói thẳng. Ba kiểu gặp khi đọc các chỗ đứt:

- **Chỉ ngụ ý:** nơi Titian mất chỉ suy ra được từ câu "tranh nay ở nhà thờ tại Venice". Worker không nộp bộ nào.
- **Khác tên:** chặng trước ra "Saint Peter", bảng ghi "St. Peter's Basilica".
- **Ngược chiều:** hỏi quận có thủ phủ là Appleton, worker ghi quận trước thủ phủ sau.

### Dữ liệu hư cấu (ORD-1)

6 câu mỗi ô. Đọc-nối đúng hết và không đổi theo thứ tự, vốn là do thiết kế. CoA cũng đúng hết. Token mỗi câu: đọc-nối 5,8K–9,3K, CoA khoảng 9K–14K, đọc cả văn bản 1,3K–3,7K.

## 12. Hạn chế còn lại

- **MuSiQue 16K có lối tắt và model mạnh nhớ sẵn một phần.** Phép thử tiếp cần thực thể hư cấu hoặc dữ liệu mới, có cạnh tranh ở mọi chặng.
- Kế hoạch vàng che lỗi lập kế hoạch.
- Mới có Claude. Kết quả Qwen 4B đang chờ máy.
- Chưa đo 112K, nơi đọc cả văn bản không còn khả thi với model nhỏ.
- Chưa có thí nghiệm riêng cho bí danh, tên trùng, dữ kiện mâu thuẫn.
- Các khung DocSage, SLIDERS, Argus chưa chạy.

## 13. Tinh chỉnh kế tiếp: phép nối làm bộ tính công

[SELFCEST](https://arxiv.org/abs/2602.13262) huấn luyện các bản sao đọc song song, có thử trên MuSiQue. Bài tự nêu rằng chia công cho từng bản sao là nút thắt, và cách dò "có được dùng hay không" của họ chia nhầm.

Khi bộ gộp là phép nối, công của worker `i` tính được chính xác bằng mã, không gọi thêm model:

```text
D_i = R(nối(T)) − R(nối(T bỏ phần của worker i))
```

Nếu các worker độc lập khi đã biết đầu vào, dùng `D_i` thay phần thưởng chung không làm lệch gradient kỳ vọng (Codex 64 chỉ ra).

**Những gì đang chống lại nó:**

- Tín hiệu quá thưa. Chỉ 2/16 câu có công khác 0 ở ít nhất một worker. Codex đề xuất bỏ nếu dưới 20% *và* chỉ số thứ hai, chưa đo, dưới 10%.
- Hai worker cùng nộp một dữ kiện thì cả hai nhận 0. Hai cạnh cùng thiếu thì không ai nhận gì.
- [DSR-LM và Scallop](https://arxiv.org/abs/2304.04812) đã học bộ trích quan hệ qua suy luận ký hiệu khả vi. Khác biệt nguyên lý hiện yếu.
- MuSiQue có sẵn nhãn từng chặng, nên học có giám sát thông thường là đối thủ trực tiếp.

**Phép thử tiếp, không huấn luyện:** lấy 4 mẫu mỗi worker từ Qwen 4B trên dữ liệu hư cấu, thay từng mẫu và xem phần thưởng có đổi không. Bỏ nếu dưới 20% câu có tín hiệu *và* dưới 10% câu sai đổi được thưởng khi thay một worker, hoặc dưới 80% công dương rơi vào bộ đúng.

### Ma trận thí nghiệm A–H

| | Nhánh | Tình trạng |
|---|---|---|
| A, B | MapReduce gốc; bản bỏ bước vứt mảnh | xong trên dữ liệu hư cấu |
| C | CoA | xong trên dữ liệu hư cấu |
| D | Truy xuất tuần tự | xong, 16 câu |
| E | Trích bằng câu văn, không cấu trúc | **chưa có bản dùng cùng kế hoạch** |
| F, G | Bảng + model; bảng + nối cứng | xong, 16 câu |
| H | Nối-vá hai phía | xong, 16 câu, không đạt tiêu chí |

Còn phải làm: hoán vị nhiều thứ tự đoạn, tách độ nhạy của khâu trích với cả hệ; tăng độ dài, số chặng và số thực thể trùng tên.

## 14. Đóng góp kỹ thuật cốt lõi

> *"If a reviewer argues that our method is simply parallel information extraction followed by a database join, what is our scientifically defensible technical contribution?"*

**Hôm nay: chưa có. Người phản biện đó đúng với những gì đã chạy.** Đọc lại chỗ đứt cũng không cứu được, vì DocSage và Argus đã rất gần, và tín hiệu hai phía không cho lợi ích đo được.

Đường khả dĩ nhất chúng tôi thấy là mục 13. Để bảo vệ được đường đó, cần cho thấy:

1. Công tính bằng phép nối dạy worker tốt hơn phần thưởng chung và cách chia công của SELFCEST, ở cùng số lượt.
2. Nó xử lý được dữ kiện trùng hoặc thiếu nhiều cạnh, điều mà phép bỏ-một thông thường không làm được.
3. Nó hơn học khả vi kiểu Scallop, hoặc chạy được ở nơi cách đó không chạy được.

## 15. Rủi ro công bố

| Rủi ro | Mức |
|---|---|
| Trùng với DocSage, SLIDERS, Argus | rất cao với kiến trúc nối-vá |
| Trùng nguyên lý với DSR-LM, Scallop | cao với bộ tính công |
| Đọc cả văn bản hoặc truy xuất tuần tự đã đủ | cao ở 16K |
| Bộ thử có lối tắt nên lợi ích đo được là giả | cao với MuSiQue 16K |
| Lợi ích mất khi model mạnh lên | cao; mới thấy lợi ở độ sâu |

**Điều khiến chúng tôi bỏ hẳn hướng này:** phép thử mục 13 không đạt, và trên bộ thử không có lối tắt, với Qwen 4B ở văn bản dài, đọc-nối-vá vẫn không hơn truy xuất tuần tự.
