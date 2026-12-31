# 43 · Vì sao agent nhận đáp án sai, và sửa ở đâu

26/12/2026. Mọi số ở đây là **thăm dò**, đo trên dữ liệu phát triển: 256 câu E2 (HotpotQA, 2Wiki) và 100 câu MuSiQue `diag`. Tập xác nhận 397 câu chưa mở. Chưa có kết quả vòng kín nào cho phương pháp mới.

## 1. Kết luận
1. **Nguyên nhân không đồng nhất.** Trong 16 câu trả lời sai còn sửa được, khoảng một nửa là nhận khi mảnh chưa đủ, nửa còn lại có đủ mảnh nhưng dùng sai hoặc lệch cách chấm.
2. **Phần do kiến trúc:** không bước nào so *những điều câu hỏi cần* với *những điều mảnh nói*. Lead chỉ nhìn các mảnh đã có, nên mắt xích thiếu không hiện ra.
3. **Chưa có bộ phát hiện "còn thiếu" nào dùng model 4B được chứng minh là có ích.** Hỏi model 4B còn thiếu gì khi nó đã thấy mảnh: báo thiếu 35/100, thấy cả đáp án thì 9/100. Cho nó lập danh sách từ *câu hỏi trước*, có một ví dụ mẫu: 79/83, báo nhầm 22/83 khi đã đủ. **Nhưng luật đếm "dưới 3 mảnh" đạt 78/83 và 0/83** (95/100 và 0/100 trên đủ tập), nên phép đo tĩnh này chưa chứng minh model phát hiện được gì. Chờ quỹ đạo thật.
4. **Model không giỏi chỉ ra *tra ở đâu*.** Mục nó nêu kéo được đúng đoạn 36/83; truy vấn bằng thực thể cầu nối 81/83.
5. **Nhắm truy hồi không cần LLM, trong điều kiện thuận lợi.** Nếu biết đúng thực thể cầu nối, lấy nó làm truy vấn và bỏ câu hỏi gốc tăng độ phủ nguồn thiếu từ 78% lên 95% trên MuSiQue. Trên quỹ đạo thật 2 chặng thì chưa hơn.
6. Độ phủ chưa phải độ chính xác. DEV-2 sẽ cho biết model có dùng được nguồn đó không.

Đã qua phản biện Codex 53, 54 (gán nhãn mù), 55, 56 và 57.

## 2. Agent nhận đáp án sai vì sao
**Nhãn.** Claude gán 16 ca (biết là sai). Codex gán mù 40 ca, trộn 16 câu sai với 24 câu đúng. Nhãn sáu nguyên nhân chỉ trùng 5/16, nên **không dùng để đếm từng loại**. Gộp thành hai nhóm (chưa đủ = a, b, c, e; đủ = d, f và không gán) thì đọc được. 16 ca này đã được chọn từ 50 câu sai, nên không suy ra tỉ lệ chung.

| Nhóm | Claude | Codex | Hai bên cùng gán |
|---|---|---|---|
| Mảnh chưa đủ mà vẫn nhận | 8 | 9 | 6: 2wiki-8486, hqa-63, 2wiki-11395, 2wiki-320, hqa-125, hqa-192 |
| Mảnh đủ, dùng sai hoặc lệch cách chấm | 8 | 7 | 5: hqa-31, hqa-70, hqa-134, hqa-181, 2wiki-1269 |

Lệch nhau 5 ca: hqa-54, hqa-92, hqa-103, hqa-160, 2wiki-6455.

Trả lời sáu khả năng đã nêu:
- **Không biết là thiếu:** có. hqa-125 nhận con suối chảy qua Mummulgum thay cho con sông của thị trấn kế tiếp.
- **Biết thiếu vẫn nhận:** ít khi nói ra. Chỉ 2/232 lượt nhận có câu thừa nhận thiếu, và cả hai đều đúng. Câu "let me verify" rồi nhận luôn có ở 16% câu sai và 13% câu đúng. Đếm từ ngữ không đo được model thật sự "biết" gì.
- **Lấy bằng chứng gián tiếp làm xác nhận:** có. 2wiki-8486 từ "Chilean" suy ra "sinh ở Chile".
- **Kiến thức nội tại:** không ca nào cả hai bên cùng gán.
- **Đúng thực thể, chưa xác nhận quan hệ:** có. hqa-125, hai bên cùng gán.
- **Đủ mà dùng sai:** có, và nhiều. hqa-134, 2wiki-1269, hqa-70.

**Thành phần nào của kiến trúc?**

| Thành phần | Bằng chứng | Kết luận |
|---|---|---|
| Lead nhận đáp án mà không đối chiếu yêu cầu | người gán mù thấy mắt xích chưa vững ở 12/16 câu sai, 9/24 câu đúng | tín hiệu có thật, kiến trúc bỏ qua |
| Reader trả `answer` vượt câu trích | 200/779 mảnh; đáp án chỉ dựa vào trường này sai 6/15 (E2), 3/12 (B1), so với nền 21,6% (50/232) | góp phần, chưa đủ mạnh để là nguyên nhân chính |
| Mảnh mất tên đoạn nguồn | 331/777 mảnh; hqa-160: "She… surpassed by Bishop" không rõ "She" là ai | có thật, nhưng gắn lại tên nguồn không giúp: 36 câu, sửa 0, hỏng 2 (−5,6 [−13,9; 0], thăm dò). T5-src đo tiếp việc trả lại nguyên văn |
| Lời lẽ ngập ngừng của lead | "suggests, appears…" 36% câu sai, 18% câu đúng | không dùng làm công tắc: 65% lần bật là câu đúng |

## 3. Bốn bản thiết kế và lý do sửa
100 trạng thái, đều thiếu ít nhất chặng kế tiếp (48 trạng thái thiếu hơn một chặng). "Báo thiếu" chỉ là có mục nào đó chưa vững, chưa chắc đúng mục. "Phủ" là đoạn vàng của chặng đó nằm trong 5 đoạn đưa ra.

| Bản | Cách làm | Báo thiếu | Phủ | Hỏng ở đâu |
|---|---|---|---|---|
| 1 | model liệt kê mắt xích, **thấy** đáp án | 9/100 | 77% | bỏ mất mắt xích đầu: hqa-63 thành "chỉ số Roud của *Billy Boy*?" (bản 2 cũng mắc) |
| 2 | như bản 1, **giấu** đáp án | 35/100 | 77% | phần lớn chỉ liệt kê điều các mảnh nói; 15/35 mục nêu ra kéo được đúng đoạn |
| 3 | tách mắt xích từ câu hỏi trước, rồi mới điền | 51/100 | 75% | 48 kế hoạch rỗng do bộ đọc của tôi không nhận dạng cặp. Trên 52 kế hoạch đọc được: báo thiếu 51, phủ 37/52 |
| 3 với kế hoạch vàng | chẩn đoán | 99/100 | 85% | trên cùng 52 câu đó: báo thiếu 52, phủ 44/52. Kế hoạch tốt hơn có ích cho độ phủ, chưa đủ để gọi là nút thắt duy nhất |
| **4** | thực thể cầu nối (vàng) là truy vấn, không LLM | – | **95%** | xem mục 4 |

**Bản 3b: thêm một ví dụ mẫu tự viết** (`plan2.py`). Mỗi câu đo ở hai trạng thái, thiếu chặng k và đủ mọi chặng. Số dưới đây là **83/100 câu** đã xong ở cả hai nhánh, theo thứ tự có sẵn của tập. 17 câu còn lại nhiều câu 4 chặng hơn (8/17 so với 14/83), nên tỉ lệ có thể đổi. Kết luận không dựa vào phần này, vì luật đếm mảnh đã thắng trên đủ 100 câu.

| | Kế hoạch của model | Kế hoạch vàng (chẩn đoán) |
|---|---|---|
| Đúng số bước | 57/83 | 83/83 |
| Báo thiếu khi **thiếu** | **79/83** | 82/83 |
| Báo thiếu khi **đủ** (nhầm) | 22/83 | 32/83 |
| Chênh hai tỉ lệ | +69 điểm [+58; +80] | +60 điểm |
| Mục nêu ra kéo đúng đoạn vào 5 đoạn | 36/83 | 57/83 |
| Truy vấn chung, cùng 83 câu | 64/83 | 64/83 |
| 3 đoạn theo cầu nối vàng + 2 chung (T5-last), cùng 83 câu | **81/83** | 81/83 |

- **Đối chứng tầm thường** (`trivial.py`): không gọi LLM, chỉ đếm. "Dưới 3 mảnh": 78/83 khi thiếu, 0/83 khi đủ. "Ít mảnh hơn số bước kế hoạch": 69/83 và 2/83. Trạng thái thiếu vốn có ít mảnh hơn, nên phép này dễ một cách giả tạo. Bản 1 và 2 vẫn trượt cả phép dễ này.
- **Vì sao có vẻ tốt hơn bản 1 và 2:** danh sách bị khoá trước khi model thấy bằng chứng, nên mắt xích thiếu không biến mất. Bản 3 chưa có ví dụ đã báo 51/52 ở kế hoạch đọc được, nên thứ tự có thể là phần chính. Chưa tách được khỏi lời nhắc và định dạng.
- **Bốn ca bỏ sót cùng một kiểu:** mắt xích thiếu được điền bằng một giá trị có thật trong mảnh nhưng sai quan hệ. Ví dụ "ai là tổng thống Đông Timor?" được điền tên tổng thống Indonesia. Phép so chuỗi không bắt được lỗi này.
- **Báo nhầm:** phần lớn do kế hoạch tách sai, hoặc bước điền trả rỗng dù mảnh có dữ kiện.
- **Chưa công bằng một chỗ:** bản 1 và 2 chưa được đo báo nhầm ở trạng thái đủ. Phép đó đã xếp hàng.

Trạng thái mắt xích do **mã** gán, không hỏi model: *Verified* (giá trị có trong câu trích hoặc đoạn nguồn), *Unsupported inference* (trỏ mảnh mà giá trị không có), *Unverified* (mảnh không tìm được nguồn), *Contradictory*, *Missing*. Giới hạn: Verified không bảo đảm đúng quan hệ. hqa-125 qua được bước này.

## 4. Nhắm đích không cần LLM
```
khi lead định nhận đáp án a, một lần duy nhất:
  x = a nếu a ≤ 12 từ, không thì đáp án con mới nhất của reader
  lấy 3 đoạn đầu theo BM25(x) chưa có trong sổ   # không ghép câu hỏi gốc
  bù 2 đoạn theo BM25(câu hỏi + mọi đáp án con)
  đưa 5 đoạn cho lead, yêu cầu kiểm lại rồi trả lời
```
**Giả thuyết vì sao chạy:** khi nhận sớm, đáp án dự kiến thường chính là thực thể cầu nối, và đoạn kế tiếp nói về nó. Phép đo dưới đây *cho sẵn* cầu nối đúng, nên chưa chứng minh giả thuyết này; quỹ đạo DEV-1 sẽ chứng minh hoặc bác bỏ. Từ ngữ của câu hỏi gốc kéo truy vấn về các đoạn đã đọc.

| Truy vấn, 5 đoạn BM25, 222 bước MuSiQue | Phủ |
|---|---|
| câu hỏi + mọi đáp án con (T5-ans) | 78% |
| câu hỏi + câu hỏi con **đúng** | 73% |
| chỉ câu hỏi con đúng (oracle) | 95% |
| **3 đoạn theo đáp án gần nhất + 2 chung (T5-last)** | **95%** |
| 3 đoạn xoay vòng mọi đáp án con + 2 chung (T5-ent) | 95% |

**Các phép làm yếu kết quả này**

| Phép | Truy vấn chung | T5-last | T5-ent |
|---|---|---|---|
| đáp án gần nhất bị **thay** bằng tên đoạn vừa đọc | 79/222 | 79/222 | 86/222 |
| quỹ đạo thật E2, câu bù đủ nguồn | 55/61 | 53/61 | 54/61 |
| quỹ đạo thật B1 | 45/50 | 45/50 | 44/50 |

Codex chỉ ra cấu tạo dữ liệu: cả 222 câu hỏi con của MuSiQue đều nhắc tới đáp án chặng trước, nên thực thể cầu nối luôn là chìa khoá. Bỏ tiêu đề đoạn khỏi kho thì T5-ent vẫn còn 203/222 (Codex tính).

**Loãng truy vấn không riêng BM25.** Với `qwen3-embedding:0.6b`, 87 bước của 40 câu: câu hỏi + đáp án con 84%, chỉ đáp án gần nhất 93%, chỉ câu hỏi con đúng 94%, câu hỏi gốc + câu hỏi con đúng 87%.

**Giới hạn:** đáp án con ở đây là đáp án vàng, và cách này được chọn trên chính 100 câu đó. Khi đáp án sắp nhận không phải cầu nối, nó không hơn truy vấn chung. Chi phí: một lượt gọi lead và 5 đoạn, bằng T5-ans.

### Ghép hai phần
```
trước khi đọc:   P = các mắt xích tách từ câu hỏi            # 1 lượt gọi ngắn, một lần mỗi câu
lead định nhận a: điền P bằng mảnh trong sổ                 # 1 lượt gọi ngắn
                 mã đối chiếu giá trị với câu trích và đoạn nguồn
  mọi mắt xích vững  → nhận a, không tra thêm
  có mắt xích thiếu  → 3 đoạn theo BM25(a) + 2 đoạn chung → lead kiểm lại một lần
```
Ý định: LLM trả lời *có thiếu không*, BM25 trả lời *tra ở đâu*. Vế đầu chưa được chứng minh. Giá trị dự kiến của bộ phát hiện là **tránh đổi đáp án đúng thành sai**, không phải tiết kiệm, vì hai lượt gọi thêm tốn gần bằng chính lượt xem lại.
**Phép bác bỏ:** ghép kết quả T5 và T5-last theo bộ phát hiện, không chạy thêm vòng kín. Nếu "chỉ xem khi báo thiếu" không hơn "luôn xem" thì bỏ bộ phát hiện, giữ bản đơn giản.

## 5. Các phương pháp gần nhất
Trạng thái bình duyệt: chỉ ghi điều đã kiểm được.

| | Biểu diễn trạng thái | Biết thiếu bằng cách nào | Quyết định tra thêm | Gặp bằng chứng phản bác | Hạn chế do thiết kế |
|---|---|---|---|---|---|
| **S2G-RAG** ([ACL 2026](https://aclanthology.org/2026.acl-long.1185/); đọc phương pháp, ablation) | đủ/thiếu + mục thiếu (đối tượng, thuộc tính) | judge 3B đã tinh chỉnh; không tinh chỉnh mất 4,1 EM | mỗi vòng, khi judge báo thiếu | không có trạng thái riêng | **ghép mục thiếu vào câu hỏi gốc** |
| **ACE** ([2601.08747](https://arxiv.org/abs/2601.08747); đọc bài và [mã](https://github.com/Anya-RB-Chen/EvoCtx)) | không tường minh; ngữ cảnh + truy vấn con | mã phát hành dùng khoảng cách embedding, ghi đè lựa chọn của model | THINK hoặc RETRIEVE, số vòng cố định | không | **ghép câu hỏi gốc với mọi truy vấn con** (`pipeline.py`); không kiểm khi trả lời |
| **A-RAG** ([2602.03442](https://arxiv.org/abs/2602.03442); đọc bài và [mã](https://github.com/Ayanami0730/arag)) | tập đoạn đã đọc | không có; model tự lo | khi model gọi công cụ | không | không gọi công cụ nữa là nhận luôn |
| **Illusory Completion** ([2602.07549](https://arxiv.org/abs/2602.07549); đọc bài, prompt phụ lục) | từng ràng buộc × từng ứng viên: đạt / bị bác / chưa rõ | tracker 4B cập nhật mỗi lượt từ kết quả tìm | agent tự quyết khi nhìn sổ | có, trạng thái "bị bác" | cần ràng buộc song song cho trước; tác giả nói rõ tránh câu nhiều chặng |
| **HALT** ([2608.02009](https://arxiv.org/abs/2608.02009); đọc phương pháp) | từng claim: MATCH/PARTIAL/NULL | claim sinh từ **câu hỏi**, verifier 3B LoRA | chỉ dừng khi mọi claim khớp | không | claim tự sinh khớp vàng F1 0,455 trên HotpotQA; claim từ câu hỏi là đúng ý của bản 3 và 3b, nên phần này **kế thừa HALT**; ta dùng nó để chặn nhận sớm, không để dừng tìm |
| **SAFE** ([2604.01993](https://arxiv.org/abs/2604.01993); đọc bảng, phương pháp) | từng bước ứng một bộ ba tri thức | verifier đã huấn luyện | phản hồi từng bước | qua nhãn lỗi | tự kiểm không huấn luyện làm Qwen3-4B giảm 67,3 → 64,6 |
| **CoVe** ([Findings ACL 2024](https://aclanthology.org/2024.findings-acl.212/); đọc phương pháp) | câu hỏi kiểm chứng | sinh từ đáp án nháp | không truy hồi | sửa ở bước cuối | bản chung lặp lại lỗi nháp; bản tách giấu nháp. Bản 2 của ta **kế thừa** ý này |
| **BeliefRAG** ([2609.39139](https://arxiv.org/abs/2609.39139); đọc phương pháp) | vector: đủ, tin cậy, mâu thuẫn, bất định | một lượt verifier | theo ngưỡng | bỏ đoạn, viết lại truy vấn, tra lại | điểm vô hướng, không chỉ ra mắt xích |

**Chỗ cải tiến cụ thể:** bước dựng truy vấn của S2G-RAG và ACE. Đây là sửa nhỏ trên thành phần có thật, kiểm được bằng cách đổi bước dựng truy vấn trong mã của họ. Ta **chưa** làm phép đó, nên chưa được nói phương pháp của họ kém. Dùng tên thực thể làm truy vấn không mới; phần chưa thấy trong các bài trên là dùng *đáp án sắp nhận* làm truy vấn để kiểm chính nó. Chưa đủ căn cứ nói là mới, và một mình nó chưa đủ cho hội nghị hàng đầu.

## 6. Tách nguồn lợi ích
| Nguồn | Hiệu số | Phép |
|---|---|---|
| suy luận thêm | T5-check − T5 | DEV-1 |
| truy hồi thêm | T5-ans − T5-check | DEV-1 |
| nguyên văn của nguồn đã có | T5-src − T5-check | DEV-2 |
| **nhắm đích** | T5-ent − T5-ans, T5-last − T5-ans | DEV-2 |
| giá trị của xoay vòng | T5-ent − T5-last | DEV-2 |
| trần khi có đúng nguồn | T5-orac − T5-check (dùng nhãn vàng, chỉ chẩn đoán) | DEV-2 |
| thêm ngân sách vòng | B1F − T5 | DEV-1 |

Mỗi nhánh báo đủ đúng→đúng, đúng→sai, sai→đúng, sai→sai so với T5. Vì sao bằng chứng mới làm hỏng đáp án đúng thì **chưa trả lời được**: cần log vòng kín. Đã cài sẵn hai chính sách tính lại từ log: chỉ đổi khi đáp án mới có trong đoạn hoặc mảnh (R1), và bản chặt chỉ tính một đoạn hay một câu trích (R1s).
Quy tắc: `supporting/verify/CRITERIA_DEV2.md`. Điều làm hướng này mất giá trị: orac − check < 4 điểm (đưa đúng nguồn vẫn không đủ), hoặc độ phủ trên quỹ đạo thật không hơn T5-ans. Nếu điểm tăng mà một trong hai điều này xảy ra thì ghi xung đột, không kết luận.
Các hiệu số so chính sách hoàn chỉnh. Sau khi xem, lead còn có thể hỏi tiếp, nên chúng chưa cô lập tuyệt đối từng nguồn.

## 7. Lỗi mã tìm được hôm nay
Lỗi ở DEV-1, DEV-2, AX-1 đều được sửa trước khi các phép đó chạy; bản cũ còn giữ.

| Lỗi | Ai thấy | Hệ quả |
|---|---|---|
| Hàm gán nguồn quá lỏng: 14% số đoạn "đã xem" không đạt quy tắc chặt | Claude | DEV-1 giấu mất đoạn cần xem: 41/68 câu bù đủ, bản sửa đạt 51/68 theo cùng thước |
| Trả lời ở lượt trần: log ghi đã xem 5 đoạn, thực tế không đưa | Codex 53 | DEV-1 đo sai |
| `an_dev1.py` không chạy được | Codex 53 | mất kết quả sau nhiều giờ chờ |
| AX-1: O thêm 0 đoạn, N thêm 1 ở 39 câu | Codex 53 | sai điều "cùng số đoạn" |
| Độ phủ DEV-2 tính theo sổ cuối quỹ đạo; quy tắc có thể tự mâu thuẫn | Codex 55 | có thể giữ hoặc loại nhắm đích sai |
| Trần có mở đoạn dùng thông tin tương lai | Codex 53 | hạ REJECT của luật dừng CLOSE thành **không ưu tiên, theo mô phỏng** |

## 8. Có phải do model 4B quá yếu?
Một phần, chưa đủ căn cứ nói là nguyên nhân chính.
- **Nghiêng về model:** Codex gán mù thấy mắt xích chưa vững ở 12/16 câu sai và 9/24 câu đúng; 4B (bản 1) báo 4/16 và 7/24. Hai bên khác lời nhắc nên so chưa sạch. 5/16 câu sai có đủ dữ kiện mà vẫn dùng sai.
- **Nghiêng về thiết kế:** cùng model, đổi cách hỏi thì tỉ lệ báo thiếu đổi từ 9 lên 35 rồi khoảng 95 phần trăm (kèm báo nhầm). Illusory Completion dùng tracker 4B cho việc hẹp và vẫn có lợi.
- **Phép phân xử đã xếp hàng** (`size_test.py`): cùng 40 lượt nhận thật, cùng lời nhắc, `gemma3` 4B so 12B. 12B phân biệt rõ hơn thì năng lực là phần quan trọng; ngang nhau thì cách hỏi đáng ngờ hơn.

## 9. Quyết định
| Thành phần | Quyết định |
|---|---|
| Kiểm nguồn trước khi nhận | KEEP, chờ DEV-1 |
| Nhắm đích bằng đáp án sắp nhận | REFINE, vào DEV-2. Ưu tiên bản một truy vấn T5-last |
| Hỏi còn thiếu gì khi model đã thấy mảnh hoặc đáp án (bản 1, 2) | Bỏ, thay bằng bản 3b |
| Lập kế hoạch từ câu hỏi rồi điền (3b) | HOLD: chưa hơn luật đếm mảnh trên phép tĩnh; chờ quỹ đạo thật (`gate_real.py`). Không dùng để chọn chỗ tra |
| APR (reader trả danh sách mọi đối tượng khớp) | REJECT theo tiêu chí khoá của P4: độ phủ +2,9 [−2,9; +9,2], nhiễu 1,4 → 4,7 đoạn mỗi câu |
| Dừng sớm kiểu CLOSE | HOLD, không ưu tiên |

## 10. Đang chờ gì để kết luận
| Câu hỏi | Phép | Điều làm ta đổi ý |
|---|---|---|
| Xem nguồn trước khi nhận có hơn chỉ nhắc nghĩ lại? | DEV-1 | ans − check < 2 điểm: chưa nói được truy hồi có ích |
| Tra theo đáp án sắp nhận có hơn truy vấn chung? | DEV-2 | độ phủ trên quỹ đạo thật không hơn |
| Đưa đúng nguồn thì model có sửa được không? | DEV-2, T5-orac | orac − check < 4 điểm |
| Bộ phát hiện thiếu có giá trị không? | `gate_real.py` | không hơn "luôn xem" **hoặc** không hơn luật đếm mảnh |
| Model yếu hay thiết kế yếu? | `size_test.py` | như mục 8 |
