# 31 · Nhánh kiến trúc: PARSER còn hạn chế gì khi mọi lỗi code đã sửa (26/12/2026)
**Trạng thái:** lựa chọn sơ bộ, chưa có thực nghiệm xác nhận. E2 vẫn chạy với protocol cũ. [D] dữ kiện, [S] suy luận, [G] giả thuyết.
Bản độc lập: Claude `supporting/codex_raw/L14_claude_independent.md`, Codex `L14_answer.md`. Phản biện chéo: `L15_answer.md`.

## 1. Kết luận
**Hạn chế đáng theo nhất: sự mơ hồ bị giải quyết ở nơi thiếu thông tin nhất, rồi bị giấu đi.** Agent đọc chỉ thấy một chunk và được yêu cầu trả một kết quả. Khi chunk có hai đối tượng khớp truy vấn, nó tự chọn một và không báo còn cái kia. Agent chính không thể sửa một lựa chọn mà nó không biết là đã xảy ra.

**Lựa chọn sơ bộ: APR (Ambiguity-Preserving Reading).** Agent đọc báo mọi đối tượng khớp kèm tên đầy đủ, agent chính mới là nơi chọn. Phải qua phép thử P4 trước khi xây tiếp.

## 2. Bằng chứng hiện có: 45 câu đầu của E2, đọc tay 12 câu trượt Sub_EM [D]
Bản đầu của Claude ghi 13 câu sai và "5/45 lỗi hệ thống, HotpotQA gần cạn dư địa". **Đã rút** sau khi Codex lượt 16 đếm và phân loại lại.

| Nguyên nhân | Câu | Chắc chắn? |
|---|---|---|
| Đáp án đúng, nhãn/thước đo chấm sai | hqa-18, 19, 25 | Hai bên đồng ý |
| Nhãn có vấn đề, câu trả lời cũng chưa gọn | hqa-31, 32 | Một phần |
| Câu hỏi hoặc đoạn vàng không đủ để suy ra đáp án | hqa-15, 2wiki-6965, 8702, 8486 | Hai bên đồng ý sau khi kiểm lại |
| Đủ bằng chứng nhưng lặp tới hết lượt | 2wiki-7612 | Hai bên đồng ý |
| **Agent đọc chọn nhầm và giấu đối tượng đúng** | 2wiki-10937 | Xác minh bằng code |
| Truy vấn trộn nhiều quan hệ, agent giữ đoạn đúng im lặng | 2wiki-2184 | Nguyên nhân chưa rõ |

Chỉ 2–3 trong 12 câu trượt chắc là lỗi hệ thống. n quá nhỏ để ước tỉ lệ. **Hệ quả cho mọi hướng: phải sửa thước đo và lọc nhãn trước khi nói tới cải tiến.**

**Mơ hồ bị giấu nhưng không làm sai đáp án (Codex tìm, 49 câu):** 2wiki-2881 và 2wiki-5198. Cộng 10937 là 3/49 câu; làm sai 1. **Phản chứng:** ở 5 câu khác (90, 1746, 7478, 7612, 9755), agent tự gộp nhiều thực thể vào một JSON, nên "dung lượng 1" là xu hướng do prompt, không phải giới hạn cứng.

**Ca 2wiki-10937.** Hỏi nơi sinh của đạo diễn *Wild Geese (film)*. Chunk 1 có cả *Wild Geese* (1927, Phil Goldstone) lẫn *Code Name: Wild Geese* (1984, Antonio Margheriti). Agent trả đúng một kết quả: Margheriti. Agent chính đi tìm nơi sinh của Margheriti suốt 16 lượt. Phim đúng không bao giờ được nhắc tới.

Số trung gian (44 câu; HotpotQA / 2Wiki): agent im lặng 74% / 60%; lượt không ai trả lời 27% / 23%; lượt có ≥2 đáp án khác nhau 15% / 17%; finding giữ lại không thuộc đoạn vàng 34% / 45%; trích đúng đoạn vàng nhưng bị lỗi "unknown" loại 2/46 / 30/101.

## 3. Lỗi "unknown" theo năm cấp
| Cấp | Nội dung |
|---|---|
| 1 Code | `subagent_sp.py:49-55,72-74`: gặp "unknown" ở đâu cũng bỏ cả phản hồi. Sửa được trong một dòng → B1 |
| 2 Thuật toán | Một cờ có/không cho một phản hồi gồm nhiều mệnh đề |
| 3 Kiến trúc | Quyền loại bỏ đặt ở agent chỉ thấy một chunk |
| 4 Vấn đề chung | Loại sớm khi chưa đủ thông tin: MemAgent ghi đè, KGQA cắt thực thể sớm (CoR, Findings ACL 2026) |
| 5 Giải pháp chung | Dời quyết định loại tới nơi so sánh được |

Ca *Wild Geese* cho thấy cấp 3 **vẫn còn khi cấp 1 đã sửa**: phản hồi ở lượt đầu không chứa "unknown".

## 4. Hạn chế theo thành phần
| Thành phần | Tác giả làm gì, vì sao | Giả định ngầm | Hạn chế nguyên lý | Lộ ra khi |
|---|---|---|---|---|
| **Trích** | Một {evidence, answer} hoặc im lặng, để ít token | Mỗi chunk có tối đa một điều cần báo | Định dạng khuyến khích báo một kết quả: mơ hồ và bằng chứng thứ hai bị giấu | Tên gần giống, hai mắt xích cùng chunk |
| Giao tiếp | Chỉ truy vấn đi xuống | Truy vấn đủ ngữ cảnh | Agent đọc không biết đang tìm ai (tác giả thừa nhận, F.2) | Đại từ, truy vấn ngắn |
| Gom | Nối JSON phẳng | Finding ngang chất lượng | Câu trích không kèm chủ thể, không kiểm được | ≥2 đáp án |
| Phân rã | Agent chính tự sinh | Bước trước đúng | Gán sai định hướng mọi lượt sau | Nhiều bước |
| "Không thấy" | Bỏ | Im lặng = không liên quan | Không phân biệt hỏi sai với tài liệu không có | Lượt rỗng |
| Dừng | Agent chính tự quyết, RL thưởng đáp án cuối | Biết khi nào đủ | Đủ bằng chứng vẫn hỏi tiếp | Không RL; RL có thể đã chữa |
| Phạm vi | Bằng chứng thưa (§2.1–2.2) | Ít agent trả lời | Finding tăng theo số chunk | Đếm, tổng hợp |
| Tính toán | Hỏi mọi chunk | KV cache giữ được | Có cache thì im lặng rất rẻ, nên lợi ích nhỏ | KV không vừa bộ nhớ |

## 5. Bảng ứng viên
| | Sửa gì | Nguyên lý | Gần nhất | Rủi ro độ mới | Bằng chứng hiện có | Chi phí thêm | Phép thử | Phần cứng |
|---|---|---|---|---|---|---|---|---|
| **F · APR** | Một kết quả → danh sách đối tượng khớp, không tự chọn | Hoãn quyết định; báo tập thay vì điểm | Evidence Aggregation (ICLR 2018), Cross-Passage Verification (ACL 2018), DrKIT, AmbigDocs (COLM 2024) | Cao: có thể bị xem là đổi prompt | 3/49 câu có hiện tượng, 1 câu sai | Token sinh ở agent đọc | P4 | Mac |
| **B · Mở nguồn** (Codex hạng 1) | Câu trích → ID câu, tra nguồn, mở khi thiếu chủ thể | Provenance | ReadAgent (ICML 2024), CoEM | Cao | F.2 của bài; 0/45 ở E2 | Token agent chính | P1 | Mac |
| **A · CLB** | Giữ tập ứng viên qua nhiều bước, chốt theo chuỗi | Trì hoãn cam kết | DrKIT, Beam Retrieval (NAACL 2024), Hình 9 của PARSER | Rất cao | 1/45, và chỉ khi có F | Agent đọc sinh O(b) dòng | P2, P3 | Mac |
| **C · Gom theo toán tử** | JSON → bản ghi có kiểu, gộp tất định | Mergeable summaries | λ-RLM, RLM, Xu và cộng sự (ICLR 2026) | Rất cao | Chưa đo | Thấp | Oolong nhỏ | Mac |
| **D · Học trích bắc cầu** (Codex hạng 4) | Có/không → trực tiếp/bắc cầu/không | Giám sát bằng chứng | DFGN, XpandA | Trung bình | 2wiki-2184 | LoRA nhỏ | Prompt trước | 5060 Ti |
| **E · Giá trị thông tin** (Codex hạng 3) | Hỏi mọi chunk → chọn hành động | Value of information | FLARE, PGM | Cao | Im lặng 60–74% | Router | So BM25 | Mac; mất lợi ích khi có cache |

## 6. Hướng ưu tiên 1 · APR
```
PARSER                                       APR
truy vấn q → agent i                         truy vấn q → agent i
   agent i: "cái nào khớp nhất?"                agent i: "những cái nào khớp?" (KHÔNG chọn)
   → 1 {quote, answer} hoặc im lặng             → [{tên đầy đủ, quote, giá trị|null}] hoặc []
nối JSON                                     nhóm theo tên; giữ mọi nhóm; đánh dấu nhóm cạnh tranh
agent chính dùng luôn                        1 nhóm → như cũ
                                             ≥2 nhóm → so tên và thuộc tính với câu hỏi rồi mới hỏi tiếp
```
```
for q in truy_vấn(agent chính):
    I = ⋃_i đọc_danh_sách(chunk_i, q)            # tối đa c mục mỗi agent
    I = {m ∈ I : m.quote có thật trong chunk}     # kiểm tất định
    G = gom_theo_tên(I)
    trả về agent chính: G; nếu |G| ≥ 2 thêm dòng "các đối tượng này KHÁC nhau"
```
Giữ nguyên chunk, model, cache, vòng lặp. Thay hợp đồng đầu ra của agent đọc và khâu gom.

- **Giả thuyết:** PARSER mất câu trả lời khi một chunk có nhiều đối tượng khớp, vì agent đọc chọn thay. Trả danh sách sẽ tăng tỉ lệ đoạn đúng tới được agent chính, và lợi ích tập trung ở các câu có tên cạnh tranh trong cùng chunk.
- **Dự đoán kiểm được:** chunk càng dài càng dễ chứa nhiều đối tượng khớp, nên lợi ích phải tăng theo cỡ chunk. Bảng 4 của bài cho thấy điểm giảm khi chunk lớn (84,6 ở 4K; 80,3 ở 131K); họ giải thích bằng context rot. APR là một giải thích cạnh tranh **[G]**.
- **Bác bỏ khi:** P4 tăng recall ≤ 3 điểm; hoặc tăng recall mà điểm cuối không tăng so với B1; hoặc nhiễu nuốt hết lợi ích.
- **Đối thủ đơn giản nhất:** chính prompt "trả danh sách" không có bước gom theo tên; chia chunk nhỏ hơn; hỏi agent đọc 2 lần rồi hợp kết quả ở cùng số token.
- **Phần có thể là đóng góp:** không phải prompt, mà là phép đo *mơ hồ bị giấu* như một nguồn mất mát riêng của kiến trúc đọc song song, cộng quy tắc phân quyền: agent cục bộ được quyền báo, không được quyền chọn. **Chưa đủ cho main track** nếu chỉ dừng ở đổi định dạng.

## 7. Hướng ưu tiên 2 · B, và hướng 3 · CLB
**B:** agent đọc trả ID câu, hệ thống tra nguyên văn, chỉ mở tiêu đề/câu trước khi thiếu chủ thể. Nếu "luôn gửi tiêu đề + câu trước" ngang bằng thì không cần cơ chế thích nghi. Trường `entity` của APR đã làm một phần việc này.

**CLB:** hạ ưu tiên sau phản biện, vì:
1. Hình 9 và E.5 của bài: agent chính đã tự giữ hai ứng viên và hỏi song song (1,06 → 1,62 truy vấn mỗi lượt khi RL bản 9B). Bản nháp đầu của Claude mô tả PARSER yếu hơn thực tế.
2. "Chiều rộng miễn phí" chỉ đúng với prefill có cache. Mỗi agent vẫn sinh b dòng, nên decode tăng ít nhất tuyến tính theo b (phụ lục A).
3. Lưu riêng từng miền giá trị làm mất liên kết: từ (An, Hà Nội) và (Bình, Huế) có thể ghép nhầm (An, Huế). Phải lưu bảng cạnh có nguồn.
4. DrKIT đã lan truyền tập thực thể qua quan hệ.
CLB chỉ có nghĩa nếu ứng viên đúng tới được agent chính, tức sau APR.

## 8. Mốc so sánh bắt buộc
B0 gốc · **B1** sửa "unknown" · **B1f** = B1 + bắt trả lời khi hết lượt (6/45 câu không có đáp án, riêng việc này cứu được 2) · B2 giữ mọi phản hồi · B1 + prompt "giữ hai ứng viên" · B1 lấy mẫu nhiều lần ở cùng số token · M. Chỉ tính phần hơn **B1f** và hơn bản cùng ngân sách.

## 9. Rủi ro lớn nhất
- **Dư địa chưa biết và có thể nhỏ:** mới một câu sai chắc chắn do cơ chế này. Cần một tập có tên cạnh tranh tự nhiên (ví dụ AmbigDocs) trước khi đầu tư lớn.
- **Độ mới:** "sinh ứng viên cục bộ, phân xử toàn cục" đã có từ 2018. APR ở dạng hiện tại chưa phải đóng góp main track.
- **Nếu chỉ thêm tiêu đề đoạn đã cứu được tương đương thì chọn B.**
- Bằng chứng dựa trên model Q4, không RL, temperature đọc 0. Checkpoint RL có thể đã học hỏi lại cho rõ.
- Giả thuyết APR sinh ra từ đọc lỗi E2, nên không được xác nhận bằng chính các câu đó.

## 10. Hai bên thống nhất và còn bất đồng
- **Thống nhất:** PARSER là baseline; điểm yếu nằm ở việc bảo toàn danh tính và phương án cạnh tranh; APR là hướng *thăm dò* trước, chưa phát triển; mọi so sánh phải với B1f.
- **Chưa ngã ngũ:** lợi ích nằm ở *danh sách* (Claude) hay *mở nguồn* (Codex). Phân xử bằng thiết kế 2×2 danh sách × tiêu đề nguồn, đo điểm cuối trên câu mới.
