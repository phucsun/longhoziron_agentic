# 40 · Từ "bằng chứng ở đâu" sang "đọc thêm có đáng không"
Dữ liệu: 256 quỹ đạo PARSER (E2), HotpotQA + 2Wiki, 14K token, 998 vòng. **Mọi số ở đây là thăm dò**: các câu này đều đã mở. Mã và kết quả ở [supporting/stopping/](supporting/stopping/).

## 1. Kết luận
1. **Oracle 20–23% không đo "đủ bằng chứng".** Nó đo "đã trích được một mảnh ≥5 từ từ mỗi đoạn vàng". Mảnh đó có thể thiếu đúng dữ kiện cần.
2. **Phần lớn dư địa đến từ lead bị lặp, không từ việc đọc sai chỗ.** 24/256 câu chạy hết lượt chiếm 36% số vòng, và chỉ đúng 1 câu.
3. **Một trần cố định đã lấy phần lớn dư địa đó.** Dừng ở vòng 6 bớt 27% số vòng. Chưa luật thích nghi rẻ nào hơn trần ở cùng chi phí.
4. **Bộ ước lượng đầu tiên yếu không phải vì thiếu dữ liệu huấn luyện.** Khớp ngay trên tập đo cũng chỉ được −7,8%, gần bằng ngoài mẫu (−6,0%).
5. **Quyết định:** ngừng phát triển luật dừng bằng đặc trưng rẻ như một đóng góp về hiệu quả ở 14K. Giữ hai thứ: *trần + ép trả lời* làm mốc bắt buộc, và *mở đoạn đã biết thay vì đọc lại* làm cơ chế cần kiểm (mục 7).

## 2. Ba niềm tin khác nhau
| | Câu hỏi | Trạng thái |
|---|---|---|
| Vị trí | dữ kiện ở đoạn nào? | HOLD; gần trần ở 14K, chờ log 112K |
| Đủ | những gì đã có đủ trả lời chưa? | có tín hiệu; trùng hướng với HALT, SIM-RAG, S2G-RAG |
| Đáng đọc | đọc thêm có tăng xác suất đúng nhiều hơn chi phí? | là đại lượng đúng để quyết định, nhưng cần tín hiệu phân loại câu |

**Khi nào "đủ" và "đáng đọc" cho cùng quyết định?** Gọi p là xác suất đã đủ. Nếu đọc khi đã đủ là vô ích, và đọc khi thiếu luôn tăng xác suất đúng một lượng b cố định, thì giá trị đọc thêm là b(1−p) − c. Khi đó hai câu hỏi trùng nhau tại ngưỡng p = 1 − c/b. Chúng tách nhau khi b thay đổi theo trạng thái:
| Tình huống | "Đủ chưa?" | "Đáng đọc?" |
|---|---|---|
| Thiếu, kho không có dữ kiện | đọc tiếp | dừng |
| Có vẻ đủ, còn nhập nhằng thực thể | dừng | đọc để phân biệt |
| Thiếu, mắt xích sau vẫn tìm được | đọc tiếp | đọc tiếp |
| Đáp án đúng, model kém tự tin | đọc tiếp | dừng |
| Model tự tin, bằng chứng thiếu | dừng (nếu dựa vào tự tin) | đọc tiếp |

**Kết quả lý thuyết** ([theory.py](supporting/stopping/theory.py), quy hoạch động chính xác, 48 cấu hình, 0 ngoại lệ). Một dữ kiện có trong kho với xác suất r, mỗi lần đọc thấy với xác suất d, chi phí c. Sau n lần hụt:

r_n = r(1−d)^n / (1 − r + r(1−d)^n), và nên đọc tiếp khi r_n·d > c.

r_n chỉ giảm, nên luật tối ưu là *bỏ sau một số lần hụt cố định*. Đây là trường hợp đơn điệu cổ điển của bài toán dừng, không phải kết quả mới. **Hệ quả:** nếu mọi câu có cùng r và d thì đếm số lần hụt đã tối ưu. Luật phức tạp hơn chỉ thắng khi quan sát được r hoặc d khác nhau giữa các câu. Ví dụ, nửa số câu có r = 0,95 và nửa có r = 0,1 (d = 0,5; c = 0,03): chỉ hỏi "đủ chưa" được 0,280; đếm hụt 0,407; biết loại câu 0,449.

## 3. Bốn mức dừng, và log trả lời được gì
| Mức | Log E2 trả lời được? | Hiện biết |
|---|---|---|
| A. Dừng đọc trong một truy vấn | **Không trọn vẹn:** bỏ chunk làm lead thấy thứ khác | oracle −21% [−28; −14] số chunk, trên quỹ đạo cố định |
| B. Dừng cả quá trình | **Được:** chỉ cắt cụt quỹ đạo, trạng thái trước đó đúng như thật. Thiếu đáp án tại lúc cắt | mục 5; cần ST-1 |
| C. Bằng chứng nhất quán | Chưa đo | 198/405 vòng "đã đủ" có mảnh không nêu tên đối tượng; chưa thấy tác động nhất quán giữa các loại câu |
| D. Giá trị tính toán thêm | Một phần | mục 5, 6 |

Bớt chunk trong một truy vấn **không** suy ra bớt chi phí toàn trình hay giữ được độ đúng.

## 4. Oracle lấy lợi ích từ đâu
Oracle dùng nhãn vàng, không nhìn phản hồi tương lai (ngưỡng thì chọn trên chính tập đo).
- **Tập trung:** 10/256 câu tạo hơn nửa phần tiết kiệm (Codex). 80% số vòng thừa nằm ở 32 câu. Câu chạy hết lượt chiếm 61%. Loại "compositional" của 2Wiki chiếm 45%.

| Trong 405 vòng oracle gọi là "đã đủ" | Số vòng | Đọc là |
|---|---|---|
| Chuỗi đáp án đã tới lead, lead vẫn hỏi | 258 (64%) | có thể dừng, nhưng khớp chuỗi chưa chứng minh lead hiểu |
| Mảnh trích thiếu đáp án, đoạn nguồn có | 76 (19%) | **không nên dừng**; nên mở đoạn nguồn |
| Câu so sánh, không xét được bằng chuỗi | 61 (15%) | chưa rõ |
| Đoạn vàng không chứa chuỗi đáp án | 10 (2%) | nhãn hoặc bí danh |

Ví dụ: hỏi nơi sinh của đạo diễn Hamilton MacFadden. Reader trích ngày sinh. Oracle tính là "đủ"; lead hỏi thêm 14 vòng.

**Khoảng cách dừng toàn cục**, tính theo số vòng bớt được:
| | Bớt vòng | Câu mất bằng chứng tới sau | Triển khai được? |
|---|---|---|---|
| PARSER | 0% | 0% | có |
| Trần 6 vòng | 27% | 3,5% | có |
| Đếm hụt 3 vòng | 28% | 5,5% | có |
| "Cạn nguồn", hụt ≥2 | 27% | 4,3% | có |
| Oracle: đủ mảnh và có chuỗi đáp án | 30% | 0% | không, cần nhãn |
| Oracle: biết vòng nào còn đem về đoạn mới | 40% | 6% | không, nhìn tương lai |

Vậy phần dư địa *khai thác được* mà trần chưa lấy là nhỏ: khoảng 3 điểm so với oracle dùng nhãn.

## 5. Vì sao bộ ước lượng đầu tiên yếu
Đo: số chunk để giữ 90–99% vòng trúng, so với nền chỉ dùng điểm BM25.
| Giả thuyết | Phép thử | Kết quả | Đánh giá |
|---|---|---|---|
| H1 thiếu mẫu huấn luyện | trong mẫu so với ngoài mẫu; đường học | logit −7,8% so với −6,0%; 61 câu −2,4%, 123 câu −2,8% | **không phải nút thắt** của mô hình này |
| H1' thiếu mẫu để đo | khoảng tin cậy | [−14,2; +5,6] | có thật; làm kết luận rộng, không giải thích vì sao yếu |
| H2 thiếu thông tin | thêm sổ, độ phủ từ của câu hỏi, đoạn hạng 1 đã có | gộp hết vẫn −6,0% | **được ủng hộ**, với loại đặc trưng rẻ này |
| H3 biểu diễn kém | như trên | không cải thiện | chưa tách được khỏi H2 |
| H4 mô hình không hợp | cây tăng cường thay logit | trong mẫu −15,7%, ngoài mẫu −7,3% | phần hơn chủ yếu là khớp quá |
| H5 sai đích | học "còn thiếu" rồi nhân điểm | −9,1% [−12,6; 0,0] so với −6,0% | gợi ý có vai trò, chưa kết luận |
| H6 hiệu chuẩn | — | đường đo không đổi khi biến đổi đơn điệu xác suất toàn cục | không giải thích được đường đo |
| H7 ngưỡng | áp ngưỡng sang nửa kia (Codex) | nhắm giữ 97%, thực 93,8% và 99,1% | có thật khi triển khai, không giải thích đường đo |
| H8 lệch phân phối | chia chéo trong 256 câu so với chéo hai nửa | −6,0% so với −5,1% | nhỏ |
| H9 độ phức tạp | theo loại câu | vòng thừa dồn vào "compositional" | mô tả, chưa nhân quả |
| H10 đủ ≠ đúng | độ đúng khi từng đủ | 75% so với 60% khi chưa từng đủ | **được ủng hộ**: đủ mảnh vẫn sai 25% |

**Giới hạn chính, theo bằng chứng hiện có:** đặc trưng đếm hành vi không chứa thêm nhiều thông tin (H2/H3), và đích "đủ mảnh" lệch với "trả lời được" (H5, H10). Câu cũ của tôi, "chắc chắn do mẫu nhỏ", là sai và đã rút lại.

**Một tín hiệu mới, và giới hạn của nó.** "Cạn nguồn" nghĩa là mọi đoạn có điểm ≥0,7 lần điểm cao nhất đã nằm trong sổ. Sau một vòng hụt, tỉ lệ còn nhận đoạn vàng là 66/87 nếu chưa cạn và 9/49 nếu đã cạn. Nhưng làm luật dừng thì nó không hơn trần: ở cùng số vòng bớt được, câu mất bằng chứng chênh +0,8 điểm [−1,2; 2,3]. Lý do hợp lý nhất: độ dài quỹ đạo có hai cực (232 câu tự dừng, trung bình 2,7 vòng; 24 câu chạy trung bình 15 vòng), nên trần cắt gần đúng chỗ thừa.

## 6. Các phương pháp dừng gần nhất
Câu trả lời theo phần đã đọc; "?" là chưa xác minh.
| | Đại lượng quyết định | Tín hiệu | Xét khả năng tìm được? | Xét reader sai? | Giới hạn từ kiến trúc |
|---|---|---|---|---|---|
| [Stop-RAG](https://arxiv.org/abs/2510.14337) (workshop NeurIPS 2025; đã đọc mã) | **giá trị** dừng so với tiếp, Q(λ), thưởng = chất lượng đáp án | toàn văn trạng thái | ngầm, qua giá trị học được | ngầm | phải chạy hết lượt để tạo dữ liệu; huấn luyện mạng riêng |
| [BeliefRAG](https://arxiv.org/abs/2609.39139) (preprint) | xác suất trả lời được, và p_flip: tra thêm có đổi được không | độ đủ, mâu thuẫn, thông tin mới | **có** | một phần | bộ hiệu chuẩn nhỏ (300 câu); 100 câu mỗi tập; chưa thấy mã |
| [HALT](https://arxiv.org/abs/2608.02009) (preprint) | **đủ**, theo từng mắt xích | bộ kiểm 3B xét từng khẳng định | không | không | khẳng định cố định từ đầu; mức −20 đến −45% vòng là khi dùng khẳng định vàng |
| [SIM-RAG](https://arxiv.org/abs/2505.02811) (SIGIR 2025) | **đủ** | bộ phê bình học từ đường đi đúng/sai | không | ngầm | gắn với một hệ |
| [S2G-RAG](https://arxiv.org/abs/2604.23783) (preprint) | **đủ** + còn thiếu gì | bộ phán xét có cấu trúc | không | không | phần thiếu thành truy vấn mới |
| [Bản S2G trên Search-R1](https://arxiv.org/abs/2608.13237) (preprint) | đủ, đánh giá theo lần dừng đầu | bộ phán xét 2B | không | không | **chỉ bớt 3,7% lượt tra**, đúng −0,6 điểm |
| [TASR](https://arxiv.org/abs/2606.13814) (preprint) | ổn định đáp án + biên logit | đáp án lặp lại | không | không | cần sinh đáp án mỗi vòng |
| [VOI cho agent tìm kiếm](https://arxiv.org/abs/2605.05701) (preprint) | giá trị trên chi phí, chấm bằng luật | bộ chấm + cấu trúc | một phần | không | điểm heuristic, không phải kỳ vọng Bayes |
| [Sufficient Context](https://arxiv.org/abs/2411.06037) (ICLR 2025) | đủ, để từ chối trả lời | LLM chấm | không | không | không dừng vòng lặp |

- Gold Panning và MemReread không giải bài toán dừng: bài đầu chọn chỗ cho một truy vấn cố định, bài sau quyết định đọc lại theo câu hỏi con.
- Phát lại quỹ đạo để đo dừng **đã có** ở 2608.13237. Phân biệt "đủ" với "đáng" **đã có** ở Stop-RAG và BeliefRAG. Ta không nhận hai điều này là mới.
- **Khác biệt kiến trúc đáng khai thác:** phần lớn các hệ này giữ đoạn văn tra được. PARSER chỉ giữ *mảnh trích theo truy vấn lúc đó*. Khi nhu cầu đổi sang thuộc tính khác của cùng thực thể, dữ kiện đã bị bỏ, dù đã đọc tới đúng đoạn. (S2G-RAG cũng nén ở mức câu, nên đây không phải nhược điểm của riêng PARSER.)

## 7. Cơ chế sửa: mở đoạn đã biết trước khi đọc lại
| | |
|---|---|
| Cơ chế gốc | mỗi truy vấn, reader đọc lại mọi chunk; lead chỉ nhận mảnh trích |
| Giới hạn đã đo | 59 vòng lead hỏi lại khi sổ đã có mảnh của đoạn đáp án nhưng thiếu dữ kiện; đọc lại chỉ lấy được 13/59 |
| Nguyên nhân gốc | trích có điều kiện theo truy vấn, không giữ đường về nguồn |
| Giả thuyết sửa | trả nguyên đoạn đã biết sẽ đưa đúng dữ kiện với chi phí khoảng 150 token thay vì hàng nghìn |
| Dự đoán | luật dưới đây chọn đúng đoạn ở 52/59 vòng đó |

Ký hiệu: s_j(q) là điểm BM25 của đoạn j; L là sổ các đoạn đã có mảnh; W ⊆ L là đoạn đã mở; H(q) = {j : s_j(q) ≥ 0,7·max s(q)}.
```
với mỗi truy vấn q của lead:
    A = H(q) ∩ (L \ W);   B = H(q) \ L
    nếu A ≠ ∅: trả nguyên văn các đoạn A; W ← W ∪ A                 # MỞ, không gọi model
    nếu B ≠ ∅: đọc các chunk chứa B; cập nhật L                      # ĐỌC
    nếu A = B = ∅: báo "đã mở mọi đoạn khớp; hãy trả lời hoặc đổi hướng"   # CẠN
    nếu CẠN 2 lần liền, hoặc đã 6 vòng: ép trả lời từ sổ và các đoạn đã mở
```
- *Dạng quyết định:* chọn hành động có Δ(đúng)/chi phí cao nhất. MỞ gần như miễn phí nên đi trước; ĐỌC chỉ khi còn đoạn điểm cao chưa biết; DỪNG khi tập hành động có ích đã rỗng.
- *Chi phí thêm:* BM25 trên kho nhỏ, khoảng 150 token mỗi đoạn mở. Không thêm lượt gọi model.
- *Gần nhất:* tra câu nhỏ rồi trả đoạn cha ("small-to-big") là kỹ thuật quen thuộc, và nhánh RA của P8 đã trả đoạn trong sổ. **Khác RA:** không quay về đọc mọi chunk khi hụt, có trạng thái CẠN, có ép trả lời. **Chưa đủ để gọi là thuật toán mới.**
- *Kỳ vọng về độ đúng phải khiêm tốn:* cuối quỹ đạo chỉ còn 4/256 câu có mảnh mà thiếu dữ kiện. Lợi ích, nếu có, là chi phí; phần tăng độ đúng chủ yếu từ ép trả lời: 24 câu hết lượt đúng 1 với PARSER, 9 khi ép trả lời.

**Bác bỏ khi:**
1. P8: đưa thẳng đoạn BM25 (R5) không kém. Khi đó reader và cơ chế này đều thừa ở 14K.
2. ST-1 K3: mở đoạn không tăng độ đúng ≥3 điểm, **và** ở vòng khép kín không bớt token so với RA.
3. Trần 6 + ép trả lời đạt cùng độ đúng ở cùng chi phí.

## 8. Phép thử đã khoá: ST-1
[Tiêu chí](supporting/stopping/CRITERIA.md). Phát lại tại mỗi vòng: trả lời từ mảnh (E), hỏi LLM đã đủ chưa (J), trả lời khi mở đoạn (P). Chạy sau toàn bộ hàng đợi hiện có, khoảng 3.000 lượt gọi ngắn.
| Mốc (tên riêng, không trùng B1) | |
|---|---|
| S0 | trần k vòng |
| S1 | đếm vòng hụt |
| S2 | đáp án lặp lại |
| S3 | LLM xét đủ chưa, **mốc phải vượt** |
| SA / SB | cùng đặc trưng, học "đủ" / học "giá trị đọc tiếp" |
| Oracle | vòng đúng đầu tiên |

SA so với SB trả lời trực tiếp câu hỏi "hai cách phát biểu có khác nhau trong thực tế không". Test với dữ liệu có đáp án biết trước đều qua: khi có tín hiệu phục hồi, SB hơn SA 13 điểm; khi mọi câu như nhau, chênh 0; khi chỉ có nhiễu, không có lợi giả.

## 9. Belief vị trí ở 112K: kiểm dư địa trước
[p7_room.py](supporting/stopping/p7_room.py) in năm đại lượng người dùng yêu cầu, rồi mới áp quy tắc đã khoá. Số ở 14K để đối chiếu:
| | 0–140 | 140–256 |
|---|---|---|
| Vòng ≥2 trúng ngay chunk hạng 1 | 85/95 | 84/88 |
| Quyết định tra cứu khó (ngoài top 2) | 5/224 | 4/192 |
| Truy vấn lặp lại (giống ≥0,6) | 45% | 39% |
| Vẫn cần cùng chunk như vòng trước | 65% | 58% |
| Vòng mà lịch sử *có thể* giúp | 42/193 | 21/144 |

Ở 14K, cơ hội để lịch sử giúp chỉ có 15–22% số vòng còn thiếu. Đây là **thiếu cơ hội cải thiện**, chưa phải bằng chứng cơ chế hỏng.

## 10. Giới hạn
- "Chuỗi đáp án đã tới lead" là khớp chữ, bỏ bí danh dưới 4 ký tự; có thể khớp nhầm hoặc sót.
- Trần 6 và mọi luật ở mục 4–5 được chọn sau khi xem dữ liệu.
- Một model, một cấu hình (penalty 1,5), 14K token. Tỉ lệ lặp của lead có thể khác hẳn với PARSER đã huấn luyện RL.
