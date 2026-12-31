# Tài liệu 45 · Quan hệ để ngỏ biến: hiện đứng ở đâu

*26/12/2026. Thay cho tài liệu 44. Mọi số đo ở đây là thăm dò trên tập phát triển, n nhỏ. Tập 397 câu MuSiQue vẫn đóng.*

## Kết luận

1. **Ý tưởng đúng về nguyên lý.** Câu hỏi nhiều chặng không bắt buộc đọc tuần tự. Worker độc lập vẫn giải được nếu gửi quan hệ thay vì đáp án.
2. **Chưa có đóng góp bảo vệ được.** Trích song song, nối và đọc lại chỗ đứt đều đã có bài rất gần. Claude và Codex cùng kết luận này.
3. **Trên văn bản thật, phép nối cứng thua rõ.** Với kế hoạch vàng, nó đúng 2/16 câu. Truy xuất tuần tự đúng 8/16. Đọc cả 16K đúng 13/16.
4. **Vá chỗ đứt bằng tín hiệu hai phía không đạt tiêu chí đã khoá.** Nó ngang bản vá một phía, 6 so với 6.
5. **Quyết định: HOLD kiến trúc trên MuSiQue 16K với model mạnh.** Còn một cơ chế đáng thử rẻ trước khi bỏ: dùng phép nối để tính công cho worker khi huấn luyện (mục 13).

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
- **CoA:** về lý thuyết, một lượt đọc với bộ nhớ nhỏ phải mất tin khi có nhiều dữ kiện cạnh tranh tới trước. **Thực tế không thấy.** Với Claude, CoA đúng 24/24 ở cả hai thứ tự, kể cả 40 dữ kiện. Dự đoán ban đầu của chúng tôi bị bác ở quy mô này.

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
| Đọc-nối-vá | N + s | ⌈N/W⌉ + s | Σ n_j bộ |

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

### So sánh trên văn bản thật (JR-1)

16 câu MuSiQue phát triển, 16K token, 3–4 chặng, Claude Opus 5.5 mức suy luận thấp. Mọi nhánh trừ "đọc cả văn bản", "chỉ dùng trí nhớ" dùng chung kế hoạch vàng.

| Nhánh | Đúng, chấm theo luật khoá | Đúng, chấm nới | Claude đọc tay | Độ sâu | Token vào mỗi câu |
|---|---|---|---|---|---|
| Đọc cả văn bản một lượt | 13 | 13 | 16 | 1 | 24,6K |
| Truy xuất tuần tự, BM25 top 5 | 8 | 10 | 12 | 3,25 | 6,2K |
| Để ngỏ + nối cứng | 2 | 3 | 4 | 1 | 27,7K |
| Để ngỏ + model đọc bảng | 11 | 12 | 14 | 2 | 29,2K |
| Nối, vá một phía | 6 | 10 | 12 | 2,38 | 30,4K |
| Nối, vá hai phía (đề xuất) | 6 | 11 | 13 | 2,25 | 30,2K |
| Chỉ dùng trí nhớ, không văn bản | – | 2 | 5 | 1 | – |

"Chấm nới" bỏ định dạng và phần trong ngoặc, áp như nhau cho mọi nhánh. Nó được đặt *sau* khi thấy kết quả, nên quyết định theo cột khoá.

- **Dự đoán hụt cả hai về độ đúng.** Vá hai phía không hơn một phía ≥ 2 câu, và không bằng truy xuất tuần tự theo cột khoá. Độ sâu có giảm, đổi lại token gấp gần 5 lần.
- Có 20 chỗ đứt. Ứng viên bên phải chứa giá trị đúng ở 8 chỗ.

### Vì sao model đọc bảng thắng phép nối (MASK-1)

Cùng bảng, cùng các bước. Để tên thật thì đúng 13/16. Thay tên bằng mã thì còn 3/16, ngang phép nối cứng. Vài lượt vẫn trả "Treaty of Paris" hay "15th century" dù bảng không còn chữ đó, tức là lấy từ trí nhớ.

→ Phần thắng chủ yếu đến từ nghĩa của tên và trí nhớ, **không** phải từ cấu trúc bảng. Không dùng được làm bằng chứng cho "phép nối mềm". Giới hạn: che tên cũng xoá manh mối chính đáng như "Venice là thành phố".

### Vì sao nối đứt (UR-1)

Trên 8 câu, 27 chặng: trích để ngỏ bắt được 17, hỏi thẳng với chủ thể vàng ở đúng đoạn bắt được 19. Nhiều chỗ hụt vì văn bản không nói thẳng. Ví dụ, nơi Titian mất chỉ suy ra được từ câu "tranh nay ở nhà thờ tại Venice". Đây một phần là đặc điểm của MuSiQue, nên bộ này không hợp để thử nối cứng.

### Dữ liệu hư cấu (ORD-1)

6 câu mỗi ô. Đọc-nối đúng hết và không đổi theo thứ tự, vốn là do thiết kế. CoA cũng đúng hết. Token mỗi câu: đọc-nối 5,8K–9,3K, CoA khoảng 9K–14K, đọc cả văn bản 1,3K–3,7K.

## 12. Hạn chế còn lại

- **Model mạnh nhớ sẵn MuSiQue.** 5/16 câu đúng mà không cần văn bản. Phép thử tiếp phải dùng thực thể hư cấu hoặc dữ liệu mới.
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

- Tín hiệu quá thưa. Chỉ 2/16 câu có đường nối ra đáp án đúng. Ngưỡng bác của Codex là dưới 20%, kèm một chỉ số thứ hai chưa đo.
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
| H | Nối-vá hai phía | xong, 16 câu, không đạt |

Còn phải làm: hoán vị nhiều thứ tự đoạn, tách độ nhạy của khâu trích với cả hệ; tăng độ dài, số chặng và số thực thể trùng tên.

## 14. Đóng góp kỹ thuật cốt lõi

> *"If a reviewer argues that our method is simply parallel information extraction followed by a database join, what is our scientifically defensible technical contribution?"*

**Hôm nay: chưa có. Người phản biện đó đúng với những gì đã chạy.** Đọc lại chỗ đứt cũng không cứu được, vì DocSage và Argus đã rất gần, và tín hiệu hai phía không cho lợi ích đo được.

Câu trả lời chỉ trở nên bảo vệ được nếu phép thử ở mục 13 đạt, rồi huấn luyện cho thấy cả ba điều:

1. Công tính bằng phép nối dạy worker tốt hơn phần thưởng chung và cách chia công của SELFCEST, ở cùng số lượt.
2. Nó xử lý được dữ kiện trùng hoặc thiếu nhiều cạnh, điều mà phép bỏ-một thông thường không làm được.
3. Nó hơn học khả vi kiểu Scallop, hoặc chạy được ở nơi cách đó không chạy được.

## 15. Rủi ro công bố

| Rủi ro | Mức |
|---|---|
| Trùng với DocSage, SLIDERS, Argus | rất cao với kiến trúc nối-vá |
| Trùng nguyên lý với DSR-LM, Scallop | cao với bộ tính công |
| Đọc cả văn bản hoặc truy xuất tuần tự đã đủ | cao ở 16K |
| Lợi ích mất khi model mạnh lên | cao; mới thấy lợi ở độ sâu |

**Điều khiến chúng tôi bỏ hẳn hướng này:** phép thử mục 13 không đạt, và ở văn bản dài với Qwen 4B, đọc-nối-vá vẫn không hơn truy xuất tuần tự.
