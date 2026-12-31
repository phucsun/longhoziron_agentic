# 42 · Mổ CLOSE: giữ gì, bỏ gì, thay bằng gì

> **Đính chính 26/12, 20:47.** Hàm gán nguồn quá lỏng: 14% số đoạn không đạt quy tắc chặt. Đã sửa và chạy lại mọi phân tích. Kết luận về CLOSE không đổi. Số câu trả lời khi còn thiếu đoạn vàng là **68** (E2) và **55** (B1), không phải 52 và 42. 5 đoạn theo liên kết bù đủ 62 và 50 câu; BM25 bù đủ 60 và 50. Các bảng bên dưới giữ số cũ; số mới ở `supporting/close/*.txt`, số cũ ở `supporting/close/truoc_sua_nguon/`. Trong 68/55 câu đó, 61/50 câu lead đã tự trả lời; số còn lại hết lượt. Bước tiếp theo ở tài liệu 43.
>
> **Sau phản biện Codex 53.** Mức REJECT cho luật dừng CLOSE hạ thành **không ưu tiên, theo mô phỏng trên log**: mốc trần mở đoạn dùng thông tin quỹ đạo gốc còn truy vấn hay không, và chưa khớp token. Cần vòng kín mới bác bỏ được. Số câu mất nguồn, tính đúng như `loop.py`, là 18 (V1), 12 (V2, chỉ đổi thời điểm), 6 (V2, tính cả đoạn đã mở); không phải 17, 6, 2. Chặn số bước chỉ đúng nếu kiểm sau từng truy vấn; mã kiểm sau từng lượt.
26/12/2026. **Chưa qua phản biện Codex.** Mọi số là **thăm dò trên log**, không phải kết quả vòng kín. Mã: `supporting/close/`.

## 1. Kết luận
| | Quyết định | Căn cứ |
|---|---|---|
| CLOSE như **luật dừng thích nghi** | **REJECT ở E2, theo thước mất nguồn** (kết quả loại C) | luật cố định "trần 4–5 vòng rồi xem thêm 5 đoạn BM25" ngang hoặc tốt hơn mọi bản CLOSE |
| Trạng thái "đã cạn" như **tín hiệu** | giữ làm hiểu biết | sau vòng hụt, còn đoạn điểm cao chưa có: 35% sau đó tìm được đoạn vàng; đã hết: 6% (B1: 32% và 8%) |
| **Xem nguồn trước khi nhận đáp án** | **REFINE**, đã viết mã và khoá phép thử DEV-1 (hướng B) | nhắm nhóm "trả lời sớm" mà luật dừng không chạm tới |
| Liên kết thực thể để chọn đoạn | **HOLD** | mốc BM25 viết truy vấn tốt đã ngang nó |

Phần *luật dừng* của ý tưởng ban đầu không còn đủ tiềm năng. Phần còn sống là câu hỏi khác: **lead nhận đáp án khi chưa xem đoạn quyết định.**

## 2. Tám câu hỏi về CLOSE
| Câu hỏi | Trả lời từ trace |
|---|---|
| Vì sao hai lần? | Không có cơ sở lý thuyết; tôi chọn theo quen dùng. K=1, 2, 3 chỉ là ba điểm trên đường đánh đổi: bớt 35/25/18% vòng, mất nguồn 8/2/1 câu. |
| Giả định ngầm | (a) điểm BM25 cao phủ được mọi đoạn có ích; (b) hụt lần sau độc lập với lần trước. (b) **sai**: 462/499 vòng hụt hỏi lại nhu cầu cũ. |
| Vì sao một ngưỡng cho mọi câu? | Ngưỡng chung chỉ bù cho phần nguồn chưa nhìn thấy. Khi mở thêm cả đoạn của thực thể được nhắc, K=1 mất 4 câu thay vì 8. |
| Điểm retrieval có phản ánh phần còn lại? | Một phần: 35% so với 6%. Vẫn sót khi đoạn cần không chung từ với truy vấn. |
| Hai truy vấn khác nhu cầu có nên tính chung? | Không nên, nhưng ít hại: 5/32 lần đóng của V2 (K=2) thuộc loại này, 1 lần còn đoạn vàng (hqa-88). |
| Dừng sớm khi vừa đổi mục tiêu? | Có. Với K=1, 15 lần đóng ở hai nhu cầu khác nhau, 6 lần còn vàng (hqa-86, 2wiki-5421, hqa-144...). |
| Chạy lâu vì đoạn vô ích? | Có, hiếm: 40/464 vòng có đoạn mới mà không phải đoạn vàng; 12/36 câu kéo dài có loại này. |
| Phần nào tạo lợi? | Mở nguồn. Phần đếm kiên nhẫn chỉ làm chậm lại. |

## 3. V1 → V2 đến từ đâu
Tính lại bằng một cách dựng nguồn thống nhất (nên V1 là 17 câu, không phải 18):

| Bước | Câu mất nguồn |
|---|---:|
| V1 | 17 |
| V2, chỉ tính *thời điểm đóng*, coi như không thấy đoạn đã mở | 6 |
| V2, tính cả đoạn đã mở | 2 |

**11 trong 15 câu cứu được là nhờ dừng muộn hơn**; chỉ 4 câu nhờ thật sự đã xem nguồn. Vậy V2 *chủ yếu bảo thủ hơn*. V2 vẫn mất hqa-88 và 2wiki-7814.

**Mặt Pareto (E2 / B1):**

| Luật | Bớt vòng | Câu mất nguồn |
|---|---:|---:|
| Trần 7 | 24 / 19% | 4 / 3 |
| Trần 8 | 20 / 16% | 2 / 3 |
| V2 K=2 | 25 / 20% | 2 / 2 |
| V3 K=1 (V2 + đoạn của thực thể được nhắc) | 34 / 28% | 4 / 1 |
| **Trần 4 + xem 5 đoạn BM25** | **36 / 32%** | **0 / 1** |
| **Trần 5 + xem 5 đoạn BM25** | **31 / 27%** | **0 / 0** |

- V2 so trần cùng mức tiết kiệm: −0,9 điểm [−2,6; +0,7]. Không phân biệt được.
- V3 K=1 so trần thường: −3,2 [−6,1; −0,7]. Trông như thắng, nhưng **so sánh đó không công bằng**: trần không được xem thêm đoạn nào.
- Cho trần xem 5 đoạn thì V3 kém hơn trên E2 (+1,6 [+0,4; +3,1]) và ngang trên B1.
- "Mất nguồn" coi đoạn đã đưa là đã dùng được. Đây là giả định lớn; AX-1 nhánh ON và DEV-1 kiểm nó.

## 4. Tiến triển thông tin khác tiến triển nhiệm vụ
| Đại lượng | Đo bằng | Kết quả trên E2 |
|---|---|---|
| Phát hiện nguồn | đoạn mới | 464/998 vòng |
| Thu bằng chứng | câu trích mới | thêm 62 vòng **không** có đoạn mới nhưng có câu trích mới |
| Tiến về mục tiêu con | đoạn vàng mới (chỉ để chẩn đoán) | 424/464 vòng có đoạn mới |
| Suy luận | nhãn tay | hqa-146 đủ ở vòng 2, đoạn mới dừng ở vòng 1 |
| Trả lời được | nhãn tay | 7 câu đủ mà không kết thúc, tổng 80 vòng thừa |
| Giảm bất định | chưa đo | ST-1 có đáp án nháp từng vòng |

**Trên E2, đoạn mới là đại diện khá tốt cho tiến triển (91% là đoạn vàng).** Nghi ngờ của người dùng đúng về khái niệm, nhưng ở bộ dữ liệu này khoảng cách nhỏ. MuSiQue có câu hỏi con, đo được trực tiếp hơn.

**Đã có người làm:** *Illusory Completion* (2602.07549, preprint) theo dõi trạng thái từng ràng buộc (thoả, bị bác, chưa biết), dùng bộ theo dõi 4B, tăng 4,4–16,1 điểm. S2G-RAG xuất danh sách thông tin còn thiếu. HALT kiểm phủ theo chặng. Vì vậy "theo dõi tiến triển nhiệm vụ" **không phải hướng mới**. Hạn chế còn lại: "chưa biết" gộp *chưa tìm* với *đã tìm mà không có*.

## 5. 26 câu còn sửa được
B1F đã sửa 7 câu, còn 19.

| Nhóm | Cơ chế gốc | Ví dụ | Can thiệp phân biệt | Tổng quát? |
|---|---|---|---|---|
| **Nhận đáp án khi chưa xem đoạn quyết định** (khoảng 9) | lead tin `answer` của reader; không gì báo rằng thực thể được nhắc có đoạn riêng | 2wiki-320 chưa mở "Connie Chan" → Hong Kong thay vì China; hqa-192 chưa mở "Ibn Khaldun" | đưa 5 đoạn chưa xem, so với chỉ nhắc kiểm lại | có, mọi hệ dùng ghi chú trích |
| Đủ mà không kết thúc (7 lúc đầu) | quan sát rỗng không phân biệt "không có" với "không trích được" | 2wiki-3788 | trần + ép trả lời | đã sửa phần lớn |
| Gắn sai thực thể hoặc mất chủ ngữ (khoảng 6) | mảnh không mang tên đoạn nguồn | hqa-160 "She...", 2wiki-6455 | đưa nguyên văn đoạn | có thể |
| Kho hoặc câu hỏi nhập nhằng (còn lại) | — | hqa-172 | — | không |

**Giả định chung:** *kênh reader → lead coi mảnh trích là đủ thay cho nguồn.* Nó gây cả nhóm 1 và nhóm 3. Kiểm trên log: 52 câu thiếu đoạn vàng lúc trả lời, 5 đoạn BM25 chứa đủ phần thiếu ở 45 câu. Nhưng chỉ 18–19 câu trong đó đang bị chấm sai, và phần lớn là lỗi nhãn. **E2 có ít chỗ để thấy lợi ích; MuSiQue mới là nơi thử.**

## 6. Cơ chế mới và phép thử tự bác
```
lead viết đáp án a lần đầu, hoặc hết T lượt:
    J = 5 đoạn chưa xem, điểm cao nhất theo (câu hỏi + các đáp án con reader đã trả)
    đưa nguyên văn J, yêu cầu kiểm chuỗi từ câu hỏi tới đáp án
    lead giữ, sửa a, hoặc hỏi tiếp        # chỉ xem lại một lần
```
Chi phí: một lượt lead và khoảng 600 token, trong khi một vòng PARSER đọc cả tài liệu.

**Phép thử suýt đánh lừa tôi.** Trên 222 bước chặng kế của MuSiQue (tập phát triển, tính tĩnh), chọn 5 đoạn theo liên kết thực thể chứa đoạn cần ở 76%, BM25 chỉ 55%, chênh +21 [14,5; 28,5]. Khi viết lại truy vấn BM25 thành "câu hỏi + đáp án con", nó đạt **78%** (liên kết 74% với cùng đầu vào). Lợi thế ban đầu là do mốc yếu. Hai giới hạn: phép này dùng đáp án con *vàng*, còn đáp án của reader sẽ nhiễu hơn; chưa có mốc dense.

**DEV-1** (đã khoá, test đạt, xếp sau AX-1): B1F, T5, T5-check, T5-ans, T5-link trên 100 câu MuSiQue phát triển. `T5-check` tách lợi ích của *đoạn nguồn* khỏi lợi ích của *việc nhắc nghĩ lại*. Nếu T5-ans không hơn T5 thì dừng luôn hướng này.

## 7. So với bài gần nhất
| Bài | Điều họ đã có | Phần còn hở với ta |
|---|---|---|
| CGDP (preprint) | cổng cạn: độ lặp hành động + độ mới quan sát | không xem lại lúc nhận đáp án |
| ACE (preprint) | chọn RETRIEVE hay THINK mỗi bước | không có bước kiểm khi nhận |
| A-RAG (preprint) | đọc nguyên chunk, ghi chunk đã đọc | lead tự quyết khi nào đủ |
| BeliefRAG (preprint) | có hành động verify theo p_flip | cần hiệu chuẩn; chưa thấy mã |
| Illusory Completion (preprint) | trạng thái từng ràng buộc | "chưa biết" không tách đã tìm hay chưa |
| Stop-RAG (workshop), SIM-RAG (SIGIR 2025) | học khi nào dừng | nhắm thời điểm dừng |

**Độ mới: thấp tới trung bình.** Kiểm chứng trước khi trả lời và mở lại nguồn đều đã quen thuộc. Bản thân cơ chế này chưa đủ cho hội nghị lớn. Phần có thể thành đóng góp là phát hiện *lỗi dừng nằm ở điều kiện nhận đáp án, không ở độ kiên nhẫn; một trần cố định cộng một lần xem nguồn thay được luật dừng thích nghi*. Phát hiện này cần đứng vững trên MuSiQue và so với bản **gốc** của ít nhất một phương pháp dừng. Bảng trên dựa vào phần phương pháp đã đọc; chưa đọc phụ lục và mã của ACE, A-RAG, Illusory Completion.

## 8. Điều kiện trước ST-2
| Mục | Trạng thái |
|---|---|
| Trùng câu hỏi | xong: 397 câu, khoá băm |
| Cấu hình model | giữ như E2; phải ghi manifest lúc chạy |
| Đúng thuật toán | test + phát lại cache (E2 255/256, B1 256/256); chờ Codex |
| Chấm | strict lỗi nhiều với tên viết khác. ST-2 thêm F1 và chấm nghĩa mù trên cặp lệch |
| Ngân sách khớp | báo token vào, ra, lượt đọc; hai nhánh xem lại cùng đúng 5 đoạn |
| Baseline đã công bố | JUDGE và SAME là bản rút gọn, **không dùng để tuyên bố thắng**. Cần chạy mã gốc Stop-RAG hoặc bỏ tuyên bố đó |
| Nhiều seed | nhiệt độ 0 nên seed không đổi gì; dùng 3 thứ tự đoạn văn khác nhau trên 100 câu |

**Công suất (397 câu):** tỉ lệ câu lệch 15% thì phát hiện được chênh 5,4 điểm (80%). Chứng minh "không kém quá 3 điểm" chỉ có 34% cơ hội dù hai bên thật sự bằng nhau; mức 5 điểm là 73%. **Không nên đặt mục tiêu "tương đương ±3".**

**Dự thảo thành công** (khoá sau DEV-1, trước khi mở dữ liệu):
- *Chính:* T5-ans − T5 ≥ +4 và cận dưới > 0, tổng token ≤ 1,25 lần T5.
- *Phụ, nếu chính không đạt:* T5-ans so B1F không kém quá 5 điểm (cận dưới > −5) và giảm ≥25% token.
- Không đạt cả hai: dừng hướng này.

## 9. Cái gì chuyển được sang hướng khác
1. 93% vòng hụt hỏi lại nhu cầu cũ: vấn đề là *lead không biết đã tìm rồi*, không phải thiếu lượt.
2. So luật dừng phải cho mốc cố định *cùng số đoạn nguồn*. Thiếu mốc đó, V3 trông như thắng.
3. So cách chọn đoạn phải thử vài cách viết truy vấn cho BM25.
