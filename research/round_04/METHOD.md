# Tài liệu phương pháp chính

> **Cập nhật 28/12/2026 · [C5–C9](#codex-c5-c9).** C4 vẫn là mốc. C6 tìm được nhân chứng cho 25/27 lần gọi sai trên DEV nhưng không vượt C4 về gỡ, không vượt S về định vị ở phép kiểm chuyển bộ sinh h0. [Báo cáo và kiểm thử](codex_recovery/feasible/README.md).

> **28/12/2026.** Xem [vòng Codex C1–C4](#codex-c1-c4) và [báo cáo thực nghiệm](codex_recovery/README.md). Các mục 1–10 bên dưới lưu lập luận ngày 27/12. EXEC-27 đã triển khai và khóa 32 cơ chế theo CRITERIA_EXEC27.md, chưa có phán quyết.

**Bài toán:** Counterfactual Recovery for Long-Horizon AI Agents under Uncertain Environment Dynamics. **Parent:** STRATUS (NeurIPS 2025).
**Phiên bản:** v5 đang phát triển, 27/12/2026. Mọi số ở mục 6 phần "phát triển" là trên cơ chế đã xem, chưa phải xác nhận.

**Đích cố định.** Nhật ký D gồm trạng thái đầu s0, chuỗi sự kiện E và các ghi quan sát được. Bên ghi khác agent chạy theo cơ chế h* chưa biết. R_h(0) là trạng thái cuối khi chạy lại E với cơ chế h và bỏ mọi ghi của agent. Cần đưa hệ về R_{h*}(0), hoặc nói rõ phần nào chưa xác định được.

## 1. Current method and remaining limitations
| Bản | Biểu diễn bất định | Giới hạn chính |
|---|---|---|
| EXEC-17 | một chương trình LLM + khoảng ngưỡng, sửa từng ô | ghép ô thành trạng thái không tồn tại |
| EXEC-23 | thêm chọn thời điểm bù theo thành phần | chọn thời điểm đã hết dư địa (0,1 điểm) |
| EXEC-26 (khoá, trượt H4 và H6) | mẫu cơ chế + ngoại lệ tuỳ ý, luật trội | 98% hư hại còn lại ở nhóm "chưa biết" |
| v5a (ghép) | LLM khai không gian luật có lỗ, máy giữ chính xác mọi luật khớp | LLM neo vào dạng sai; đắt |
| v5b (đề xuất, chưa chạy) | một chương trình khớp + đối thủ có chủ đích | xem mục 9 |

## 2. Root-cause analysis (mười câu hỏi về EXEC-26)
1. **Vì sao đa số hơn trội?** Luật trội cho mọi giả thuyết, kể cả giả thuyết hiếm, quyền phủ quyết. Trong 10 nhóm đa số đúng mà trội sai, 9 nhóm có đáp án đúng bị ràng buộc này loại. Chiều ngược lại có 1 nhóm.
2. **Đa số khai thác gì?** Tần suất trong mẫu. Trên 153 nhóm chưa nhất trí và không có ⊤, kết quả đông nhất chiếm trung bình 90% phiếu, và đa số trùng chương trình LLM gốc ở 88% nhóm. Chưa tách được phần nào là tần suất, phần nào là thiên lệch của LLM và bộ sinh mẫu.
3. **Sáu ca vi phạm:** các cơ chế khớp với nhóm lỗi đều tự vi phạm bất biến. Ngoại lệ gán từng trường riêng nên tạo ra ghi không mạch lạc. Ghép nhóm không phải nguyên nhân đủ.
4. **Nhạy thứ tự mẫu:** chỉ hàng "một nghiệm" nhạy, vì nó lấy mẫu đầu tiên. Trội và đa số không đổi khi đảo mẫu. Vì vậy H3 phụ thuộc đối chứng này và không vững.
5. **Biểu diễn làm mất thông tin?** Có. Một ⊤ trong một mẫu phủ quyết cả nhóm. 1.531/1.561 ô còn lại thuộc nhóm có ⊤.
6. **Quyết định từng nhóm mất phụ thuộc toàn cục?** Về nguyên lý có, vì tham số luật dùng chung. Có nhân chứng chung trong mẫu cho mọi nhóm đã sửa ở 87/240 ca (đa số 88/240). Đây là cận dưới; tác hại chưa đo được.
7. **Thông tin hay thuật toán?** Kiểm toàn tập, với họ luật rộng có từ vựng đặc quyền: 97,2% hư hại EXEC-26 xác định được (EXEC-15: 92,3%; EXEC-23: 90,0%), 0 ô sửa sai trong cả 720 ca của ba bộ. Vậy phần lớn không phải giới hạn thông tin *khi biết từ vựng luật*.
8. **Xây được cơ chế tốt hơn không?** Được, và bằng cách đơn giản hơn dự tính: xem 9.
9. **Vượt đa số cả lý thuyết lẫn thực nghiệm?** Khi đủ bằng chứng, một chương trình được sửa cho khớp *vết hiện tại* đã gần chạm trần, nên thắng đa số EXEC-26 không còn là mốc có ý nghĩa.
10. **Hợp nhất EXEC-17/23/26?** Mục 8.

**Nguyên nhân bị bỏ sót từ EXEC-15 đến 26:** LLM có vòng phản hồi trên nhật ký *lịch sử*, nhưng mâu thuẫn với *vết hiện tại* không bao giờ được đưa lại cho nó. Dạng luật chưa lộ trong lịch sử vì thế không thể sửa. Trên cùng 6 cơ chế phát triển: chỉ thấy lịch sử 59,5%; sau khi sửa ở vết 0, chấm trên các vết sau 88,1%. Mức 99,6% còn nhờ tích luỹ qua 20 vết. Chưa có phép thử sửa độc lập từng vết trên EXEC-26, nên chưa quy được bao nhiêu phần khoảng cách của EXEC-26 cho vòng này.

## 3. Proposed architectural improvement
Hai loại "không biết" cần hai cơ chế khác nhau; EXEC-26 gộp chung vào ⊤.
- **Thiếu luật:** không giả thuyết nào khớp D. Lỗi tự lộ. Trả mâu thuẫn về nơi sinh giả thuyết.
- **Khớp mà sai:** nhiều giả thuyết khớp D nhưng cho R(0) khác nhau. Lỗi không tự lộ. Cần chủ động tìm **đối thủ**: cơ chế khác vẫn khớp D nhưng đổi quyết định sửa.

v5b (đã sửa theo Codex 98):
1. Tìm một chương trình h0, sửa tới khi khớp D.
2. Với quyết định sửa của h0, tìm **cơ chế đơn giản nhất khớp D mà cho trạng thái phục hồi cuối khác**. Khác ở một lần gọi trung gian là chưa đủ, vì khác biệt đó có thể bị ghi đè.
3. So độ phức tạp hai phía. Nếu đối thủ đơn giản hơn thì đổi quyết định. Nếu gần bằng nhau thì chưa sửa và nêu câu hỏi phân biệt. Nếu mọi đối thủ đều phức tạp hơn nhiều thì sửa.

## 4. Why the improvement should work
Lấy thêm mẫu LLM tìm giả thuyết *hay gặp*. Lỗi im lặng lại đến từ thiên lệch chung, nên các mẫu cùng sai. Đối thủ được tìm theo tiêu chí ngược: phải khác ở đúng chỗ quyết định. Đây là giả thuyết, chưa được kiểm.

## 5. Mathematical formulation and algorithm
H: các chương trình; V(D) = {h ∈ H : h khớp mọi quan sát của D}. Ô k được *xác định* nếu R_h(0)_k giống nhau với mọi h ∈ V(D).
- Nếu h* ∈ H thì sửa ô xác định không bao giờ sai. Hiển nhiên, không nhận là đóng góp.
- Nếu H không giới hạn, luôn dựng được đối thủ bằng một ngoại lệ tại đầu vào chưa thấy, nên không ô nào phụ thuộc đầu vào mới được xác định. Vì vậy cần giá mô tả.
- **Chi phí của từng đáp án** (Codex 98): C_k(a) = min { L(h) : h khớp D, R_h(0)_k = a }, với L là độ dài mã theo một ngôn ngữ cố định trước thí nghiệm, tính cả hằng số, điều kiện và ngoại lệ. Khoảng cách Δ_k giữa hai đáp án rẻ nhất xếp hạng độ tin; báo cả đường rủi ro theo độ phủ thay vì chọn một ngưỡng.
- Hết ngân sách tìm kiếm thì báo "chưa biết", không báo "đã xác định".
- Quyết định khi có trọng số: chọn trạng thái khả thi z* = argmin_{z ∈ {R_h(0)}} Σ_h p(h|D)·H(z, R_h(0)) (Codex 96), nên z* luôn do một cơ chế duy nhất sinh ra.

Máy suy luận chính xác (`supporting/stratus/ghep/may.py`): lỗ là miền giá trị; so sánh tách miền; phép tính giữ ký hiệu; chạy lại tách thế giới khi đầu ra bất đồng.

## 6. Experimental evidence
**Kiểm mã.** 180 phép so với vét cạn, 0 lệch. Thư viện viết tay đúng họ (oracle): 144/144 ca chứa sự thật. Codex 97 tìm 4 lỗi trong máy và 5 lỗi giao thức hoặc đối xứng; đã sửa, bốn lỗi máy có kiểm hồi quy. Các số dưới đây dùng máy đã sửa.

**A. Đủ bằng chứng (phát triển, 6 cơ chế, 120 vết, nối tiếp; mỗi vết tối đa 2 vòng sửa cho cả hai bên).**
| | Gỡ hư hại | Phá (% hư hại gốc) | Đúng trọn | Token ra |
|---|---|---|---|---|
| Một chương trình, sửa dần theo vết | **99,6 [99,2; 99,9]** | 0,1 | 117/120 | 38.940 |
| v5a ghép, trạng thái ít rủi ro nhất | 82,9 [55,6; 96,0] | 0,1 | 88/120 | 166.935 |
| v5a ghép, chỉ sửa ô nhất trí | 81,6 [54,7; 95,0] | 0,0 | 82/120 | (cùng trên) |

Token trên chưa gồm lần viết đầu. v5a ra kết quả ở 96 ca, cả 96 chứa sự thật. Nhưng trên chính 96 ca đó chương trình đơn sai 0 ô, v5a sai 12 (ít rủi ro nhất) và 28 (nhất trí). **v5a thua.** Prompt hai bên khác nhau, nên chưa tách được phần do biểu diễn và phần do cách hỏi.

Chương trình gốc chỉ thấy lịch sử: 59,5%. Sau khi sửa ở vết 0, chấm trên các vết sau: 88,1%.

**B. Ít bằng chứng (phát triển, 12 cơ chế, 1 vết mỗi cơ chế, 3 chương trình độc lập).**
| Bằng chứng | Khớp nhật ký | Khớp mà vẫn sai | Gỡ TB | Ca có bản sai | trong đó cả ba cùng một đáp án sai |
|---|---|---|---|---|---|
| Vết hiện tại, không lịch sử | 36/36 | **15** | 90,7% | 5/12 | **3** |
| Chỉ phần sau khi agent ghi | 35/36 | **24** | 75,3% | 9/12 | **4** |

**C. Bất định thật (oracle đúng họ luật, 360 ca).** Rút ngẫu nhiên một cơ chế khớp: sai ở 7% ca (có lịch sử), 15% (chỉ vết hiện tại), 72% (chỉ sau khi agent ghi; chỉ 171/360 ca tính được, nên con số có thể lệch). Không so trực tiếp được với B vì khác tập ca.

**C2. Lỗi im lặng ở bảng B đến từ đâu?** (oracle đúng họ luật, trên đúng các vết của B; Codex 98 và Claude tính độc lập, trùng nhau)
| Bằng chứng | Ô sai của bản khớp nhật ký | Đáp án sai mà mọi luật khớp trong họ đều loại | Đáp án sai vẫn khả thi |
|---|---|---|---|
| Vết hiện tại | 42 | **36** | 6 |
| Sau khi agent ghi | 111 | **78** | 33 |

Vậy phần lớn ô sai không phải do thiếu dữ liệu, *xét trong họ luật này*. LLM chọn dạng luật khớp nhật ký nhưng ngoài họ. Ở cơ chế 1307, oracle chỉ còn một đáp án mà cả ba bản vẫn cùng sai. Chưa chứng minh được thiên lệch của LLM là nguyên nhân duy nhất.

**D. Rút một dạng luật khỏi họ (oracle).** 2.822/3.200 lần tập nghiệm rỗng, tức là tự lộ. Trong 378 lần còn nghiệm, 16 lần sửa sai.

## 7. Comparison with previous versions
EXEC-26 đã khoá: 45,7%, đa số 46,3%, một chương trình 57,0%. **Không so ngang với bảng A:** khác cơ chế, vết và lượng thông tin LLM được xem. Kết luận khoá giữ nguyên.

## 8. What has been retained, modified and removed
- **Giữ:** đích cố định R(0) và chạy lại (EXEC-17/23); nguyên tắc chỉ sửa khi mọi giả thuyết trụ được đồng ý; trạng thái cuối phải do một cơ chế sinh ra.
- **Sửa:** vết hiện tại quay lại nơi sinh giả thuyết; "không biết" tách làm hai loại.
- **Bỏ:** ngoại lệ gán từng trường; luật trội; chọn thời điểm bù; yêu cầu LLM khai cả không gian từ đầu (v5a, trừ khi có bằng chứng mới).

## 9. Remaining scientific challenges
1. **Trên môi trường thử hiện tại, khi đủ bằng chứng, hầu như hết dư địa** (0,4%). Đây là tính chất của môi trường nhỏ này, không phải của bài toán.
2. **Phản ví dụ mạnh nhất cho v5b:** luật thật có ngoại lệ hiếm chưa lộ, còn luật sai đơn giản hơn và khớp trọn D. Ưu tiên đơn giản sẽ chọn sai; khi đó chỉ quan sát thêm mới giải được.
3. Đối thủ có thể gây báo động giả, làm mất lợi ích ở những ca vốn đúng.
4. Chưa có môi trường ngoài họ luật tự viết: trạng thái ẩn, luật đổi theo thời gian, hậu quả ra ngoài.
5. Tính mới chưa xác lập. Phần nền đã có: program sketching và CEGIS, version space algebra, Hypothesis Search, minimum Bayes risk. Gần nhất với bước đối thủ là đầu vào phân biệt trong [Jha và cộng sự, ICSE 2010](https://people.eecs.berkeley.edu/~sseshia/pubdir/icse10-TR.pdf) (Codex nêu, chưa đọc kỹ). Phần có thể khác: chọn theo hậu quả lên trạng thái phục hồi cuối, không theo đầu ra từng lần gọi.

## 10. Next concrete method-development iteration
**EXEC-27.** Phát triển trên 1300–1311 ở chế độ B, rồi khoá tiêu chí, rồi mới sinh 12 cơ chế mới.
- **Đối thủ mạnh nhất:** K chương trình độc lập, cùng tổng token, chỉ sửa phần đồng thuận. Thêm: K chương trình được yêu cầu "hãy đa dạng" nhưng không cho biết chỗ quyết định, để tách lợi ích của việc nhắm đích. Thêm hai đối chứng: tìm đối thủ khác ở lần gọi trung gian so với khác ở trạng thái cuối; sửa độc lập từng vết so với tích luỹ qua vết.
- **Phân tầng khoá trước bằng oracle:** ô xác định, ô mơ hồ, ca không tính được. Đo riêng khả năng phát hiện lỗi đồng thuận sai trên ô xác định.
- **Đo:** lỗi im lặng, hư hại gỡ được, ô đúng bị phá, báo động giả, và số câu hỏi cần để xử lý phần còn lại.
- **Bác bỏ v5b nếu:** với cùng token, lỗi im lặng không giảm so với K chương trình độc lập; hoặc mức giảm chỉ đến từ từ chối nhiều hơn (so ở cùng độ phủ).

## Core Methodological Contribution
**Chưa có đóng góp phương pháp được xác nhận.** Điều học được: lỗi phục hồi gồm loại tự lộ, xử lý được bằng vòng phản hồi đơn giản, và loại im lặng, mà lấy thêm mẫu có thể không phát hiện vì các mẫu cùng sai. Cơ chế nhắm vào loại thứ hai mới ở mức thiết kế.

<a id="codex-c1-c4"></a>
## 11. Codex C1–C4 · 28/12/2026 · DEV, không đổi EXEC-27

**Câu hỏi.** Nếu cố định chương trình h0 và không gọi thêm LLM, có thể xác định sự kiện đáng kiểm tra bằng ảnh hưởng lên trạng thái phản thực cuối không? Mọi số gỡ ở mục này dùng môi trường giả lập có thể chạy bên ghi thật b=1,2,3 lần, lịch chốt trước. Không phải hiệu quả tự sửa khi không có quyền hỏi.

**C1.** Với mỗi cơ chế h trong kho, giữ cùng h làm đích R_h và bên trả lời ở các id thuộc Q, còn lại chạy h0. Tìm Q tối thiểu tổng khoảng cách Hamming tới các R_h. Cách này giữ tương tác qua trạng thái. Trên DIV đạt 85,56% so với bất đồng 86,98% và giá trị từng lần hỏi 84,92%. Ở 1309, id 37 giúp gỡ bốn ô thật mà không mô hình nào dự đoán có lợi. Giới hạn ở chất lượng kho.

**C2.** Ép một điều kiện tĩnh luôn đúng hoặc luôn sai, kiểm toàn bộ nhật ký và yêu cầu đổi đích. Chỉ 7/178 biến thể đạt hai điều kiện. Gỡ 81,90%, thua chứng thực 88,55%.

**C3.** Đảo riêng một lần thực thi If/IfExp, chạy phần còn lại qua h0, ghi tập Δ các ô cuối thay đổi. Chọn lịch phủ nhiều ô có ít bằng chứng. Gỡ 86,31%. Việc cộng khả năng gây ảnh hưởng từ nhiều nhánh loại trừ nhau có thể đánh giá quá cao nơi dễ bị tác động.

**C4.** Với mỗi id i, S_i là số lần chứng thực nhỏ nhất theo đầu dò cũ. P_i = max_j |Δ_j|/(1+n_j), j là một lần thực thi điều kiện tại i, n_j đếm số lần gọi thật có cùng site và kết quả. Lấy b id theo S tăng rồi P giảm, phá hòa chung. Đây là nghiệm tối ưu của tổng P trong các lịch có vector chứng thực đã sắp nhỏ nhất từ điển. Tối ưu đại lượng thay thế không bảo đảm sửa đúng. Đầu dò không được xem là cơ chế thật. Dạng không trọng số cho cùng số lỗi theo seed và ngân sách trên DEV sau.

| Kiểm tra | Chứng thực | Chứng thực rồi sớm | C4 | C4 trừ sớm, điểm và CI 95% |
|---|---:|---:|---:|---|
| Sau khi agent ghi, 12 cơ chế | 88,55 | 90,29 | 91,50 | +1,21 [−0,78; 3,69] |
| Cả vết, cùng cơ chế | 95,98 | 98,23 | 98,23 | 0 |
| Hoàn tác một phần, 72 ca phụ thuộc | 88,68 | 90,43 | 91,79 | +1,36 [−0,73; 3,88] |

**Kết luận.** Cả bốn vòng không đạt tiêu chí vượt đối chứng đã đặt. C4 thắng sớm ở 3, hòa 8, thua 1 cơ chế trên sau. Chỉ 8/240 vết chuyển giao khớp h0 cũ. Không có bằng chứng tổng quát độc lập. Cơ chế đảo điều kiện kế thừa Zhang, Gupta và Gupta (ICSE 2006). Phần đang đánh giá là dùng ảnh hưởng cuối chưa có nhãn để chọn nơi hỏi dưới ràng buộc chứng thực. Xem [phân rã TGTA, công thức, đối chứng, nguồn và giới hạn](codex_recovery/README.md). Câu hỏi tiếp theo là cách ràng buộc thay đổi cơ chế khả thi xuyên nhiều vết, đặc biệt khi lỗi ở phép tính hoặc thiếu nhánh.

<a id="codex-c5-c9"></a>
## 12. C5–C9 · Ảnh hưởng dưới ràng buộc quan sát

**C4, chẩn đoán thăm dò.** S hòa ở biên 23/36, P phân biệt 20/36, chỉ 5/36 khác lỗi so với chọn sớm. 1305 thắng 2 ô và 1309 thua 2 ở b=1. Tại 1309, P(48)=2,5 lớn hơn P(37)=0,67 nhưng lợi ích thật 2 so 4. Bỏ bốn seed h0 đúng chỉ để chẩn đoán cho hiệu +1,71 [−0,97; 5,43]. Toàn bộ 0,11 điểm lợi của tổng ảnh hưởng đến từ 1310, b=3. Không thay kết luận khóa.

**Biểu diễn.** Mỗi cơ chế h phải giải thích tất cả ghi factual trên prefix quan sát. R_h là đích theo h. Y_h(Q) dùng h ở Q còn lại h0. Phân biệt A là khối lượng h khác ghi, B là độ lệch cuối kỳ vọng khi hỏi một lần, C là kỳ vọng H(h0 cuối,R_h) − H(Y_h(Q),R_h). Với một id, |C| ≤ B, C có thể âm. Thực tế 27 lần khác ghi, 24 lần đổi đích khi thay một lần, 16 lần có lợi, 7 có hại, 4 hòa. Hỏi thật chỉ trong mô phỏng.

### C5 · Tích các hàm bên ghi
Tách DIV theo writer và lấy tích các hàm khớp, mỗi thế giới cố định suốt vết. Tối ưu C trên lịch tĩnh bằng quỹ đạo ghép. Ba seed có thêm trạng thái cuối nhưng không đổi lịch ở 12/12. Gỡ 85,56%, bằng C1 DIV. Thiếu hàm ngoài kho.

### C6 · Tổng hợp nhánh có ràng buộc
Thư viện 12 h0 DEV. Với từng donor f, một writer và điểm u khác h0, chọn hội tối thiểu tối đa hai literal từ đầu dò hai hàm, đúng ở u và sai ở mọi quan sát f mâu thuẫn. Dùng f nếu hội đúng, ngược lại h0. Kiểm toàn bộ nhật ký. Khác F2 ở việc chuyển cả giao dịch và khai thác chữ ký cặp hàm; không nhận tính mới của học luật có điều kiện. Tăng từ 8/27 lần sai được phát hiện ở C5 lên 25/27, đồng thời có 48/256 báo động giả. C6 gỡ 89,85%, hơn donor không guard 7,37 [0,61; 13,23], kém C4 1,66 điểm [−7,39; 3,59] theo hiệu C6 trừ C4. Không hỏi, medoid C6 chỉ gỡ 66,23% so h0 75,50%. Risk75 DEV 1,13% nhưng không chuyển thành thắng S ở kiểm tra mới.

### C7 · Quyết định sau khi nhận câu trả lời
Chia thế giới theo transcript, tối thiểu Hamming trong lớp giữa trạng thái lai và các đích. Không tăng rủi ro trong kho, có thể tăng lỗi thật. Gỡ 83,84%, kém C6 6,00 điểm. Ngoài kho 16,6/36 trung bình qua phá hòa. Giữ phép phân lớp cho chẩn đoán.

### C8 · Chính sách thích nghi
Bellman trên (thời gian, trạng thái lai, thế giới cùng transcript, ngân sách). Dừng hỏi khi hết giả thuyết. Lỗi trong kho 24,36 → 21,64. Gỡ thật 84,77%, tĩnh cùng dừng 85,21%, tĩnh đủ lượt 89,85%. Chỉ dùng 58/72 lượt. Không kết luận thích nghi vô ích ngoài kho này.

### C9 · Lập lại kế hoạch trên hậu tố
Sau mỗi câu trả lời, neo lại cả hai quỹ đạo tại trạng thái hiện tại, giữ các h khớp nhật ký gốc. Dùng 72/72, gỡ 89,18%, thua C6 0,66 điểm do 1306 ở b=3. Trạng thái neo có thể sai. Không thay C4.

### Giới hạn và kiểm chuyển giao
Trên 232/240 vết không khớp, 1.222 lỗi đầu ra ngay cả khi cấp prefix thật. C4 stress gỡ 58,59%, C3 60,23%. Không còn ứng viên C6 cũ trên cả 12 seed sau hai vết bổ sung. Biết họ luật, thêm 0/1/2/5 vết cho xác suất khớp vết mới trung bình 17,98/40,55/65,50/82,78%. Trần 94,70% chỉ cho lịch truy vấn và h0 cố định trên DEV, hỏi hết gỡ 100%.

Đã khóa phép thử C6 rủi ro 75% trên 64 luật mới, h0 rút từ họ luật đã biết. Một vết, C6 2,55%, S 2,51%, hiệu +0,03 [−1,59; 1,63] tính trước làm tròn. Không đạt. Không coi đây là kiểm chứng trên h0 LLM. Tiếp theo tập trung vào không gian cơ chế giữ được nghiệm qua nhiều vết và dự báo đúng phản hồi ngoài vết. Xem [thuật toán, sơ đồ, độ phức tạp, ablation, giới hạn và nguồn](codex_recovery/feasible/README.md).

## C10 và C11 · DEV đa vết
Trong codex_recovery/multitrace, C10 học cây giao dịch theo bản ghi với giá trị tuyệt đối. C11 tổng hợp biểu thức số rồi phủ tham lam và phân nhánh theo nhãn. Cùng 120 lượt nối tiếp, sai 836 và 205 ô trên 1246 so với 5 của chương trình sửa dần. Khớp factual chưa giải quyết được việc gán nhãn đồng nhất cho các điểm có nhiều biểu thức đúng. Xem nhật ký 0006.

## 28/12/2026 · C12 và kiểm toán STRATUS
C12 trì hoãn chọn biểu thức đến khi vùng có nhân chứng chung. Trên 24 cơ chế mới ở 5 vết giảm lỗi 42 → 12 trên 294 so với C11. Chuỗi DEV vẫn thua sửa dần 60 so với 5. [Nhật ký](../../codex/0006_2026-12-28_da-vet.md).
[Audit STRATUS](../../codex/0007_2026-12-28_stratus.md) xác định EXEC và C chưa đối đầu hệ gốc. Chạy component offline ghi nhận payload cũ và báo thành công dù apply bị từ chối. Chưa xác nhận mất cập nhật trên Kubernetes. Tách sửa lỗi khỏi thuật toán và benchmark mở rộng.

## C13–C16 · Khi nào cần phục hồi hậu quả ngoài đối tượng gốc?

### 1. Hiện trạng và giới hạn
STRATUS giữ diagnosis, mitigation, LLM, prompt, validation, retry. Đơn vị undo là action trong stack. A1–A3 giúp giải thích đích checkpoint. Các thay đổi độc lập và controller có ký ức khiến đích bỏ action khác checkpoint. [Kiểm toán cũ](../../codex/0007_2026-12-28_stratus.md). [Mã và dữ liệu](codex_recovery/parent13/). Đây là nghiên cứu cơ chế, chưa tái lập điểm paper.

### 2. Nguyên nhân và bằng chứng ngoài simulator
L1 không có tác nhân khác, lỗi exit code là engineering. L2 ghi trường độc lập, field diff đã đủ nếu biết đúng tập ghi và không có hậu quả khác. L3 ghi đè cùng trường đòi hỏi phát hiện ABA, khi live bằng post vẫn có thể có lần ghi hợp lệ mới. Ghi có phụ thuộc phải phân loại theo L4–L5 dù cùng trường. L4 một controller, L5 nhiều controller liên tiếp. Sau undo cần phân biệt cạnh sẽ tự hội tụ trong hạn với đầu ra tồn tại lâu hơn. Đó là giả định mới ngoài undo A2, không phải phản ví dụ cho định lý gốc.

Đọc [Deployment sync](https://github.com/kubernetes/kubernetes/blob/master/pkg/controller/deployment/sync.go#L301), [ReplicaSet](https://github.com/kubernetes/kubernetes/blob/master/pkg/controller/replicaset/replica_set.go#L629), [HPA](https://github.com/kubernetes/kubernetes/blob/master/pkg/controller/podautoscaler/horizontal.go#L1003) và [StatefulPodControl](https://github.com/kubernetes/kubernetes/blob/master/pkg/controller/statefulset/stateful_pod_control.go#L140). Deployment scale ReplicaSet, ReplicaSet điều chỉnh Pod. HPA lưu lịch sử recommendation nên hai trạng thái hiện tại giống nhau có thể có tương lai khác. StatefulSet có thể tạo PVC khi scale, mặc định [giữ PVC khi giảm replica](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/#persistentvolumeclaim-retention). PVC còn lại không tự động là thiệt hại, không xóa volume theo suy luận này.

[AIOpsLab](https://github.com/microsoft/AIOpsLab/blob/main/aiopslab/orchestrator/problems/scale_pod/scale_pod_social_net.py) dùng [inject_virtual](https://github.com/microsoft/AIOpsLab/blob/main/aiopslab/generators/fault/inject_virtual.py#L49) scale Deployment về 0 và kiểm desired/available về 1. Đường L5 có sẵn, nhưng lỗi được inject trước agent khác hậu quả do agent tạo. Chưa ghim fork xlab. [ITBench](https://github.com/itbench-hub/ITBench-Scenarios/tree/main/sre) dùng Ansible. [Bản dữ liệu công khai Scenario 38](https://huggingface.co/datasets/ArtificialAnalysis/ITBench-AA) mô tả HPA sai cấu hình. Chưa xác minh mã injector chi tiết hoặc nó thuộc 18 task paper. Chưa có tần suất L1–L5 trong các lượt rollback thật.

### 3. Kiến trúc thay đổi
~~~mermaid
flowchart LR
 subgraph Parent
 M[Mitigation] --> S[ActionStack] --> U[Undo agent] --> R[RollbackTool pop] --> X[Apply hoặc delete]
 end
 subgraph Proposed
 N[Mitigation] --> T[Stack và nhật ký phiên bản] --> V[Undo agent] --> W[RollbackTool peek]
 W --> H[Miền phản thực theo writer]
 H --> P[Chỉ sửa phần nhận dạng được]
 P --> Q[Kiểm phiên bản và xác minh hội tụ]
 Q --> Z[Xác nhận hoặc giữ node]
 end
~~~
Mỗi node giữ UID, RV, before/after patch qua GET và phản hồi API. Lấy live từ GET, thứ tự theo watch trên từng resource, liên kết theo ownerReferences và audit nếu có. managedFields là tín hiệu sở hữu, chưa đủ để xác định writer cuối hoặc biết đã đọc gì. Cần instrumentation controller hay replay cô lập để kiểm tra input, nhánh và cơ chế tự hội tụ. Không so sánh RV giữa tài nguyên. Nếu log đứt, tránh chứng nhận. Không giả định UID, provenance hoàn hảo, tín hiệu ngoài u hoặc thời gian hội tụ luôn quan sát được. Prototype hiện nhận chúng qua fixture. Chỉ áp dụng trên ConfigMap cục bộ.

### 4. Core Methodological Contribution
[RETRO, OSDI 2010](https://www.usenix.org/legacy/events/osdi10/tech/full_papers/Kim.pdf) cung cấp ý tưởng đồ thị hành động và replay chọn lọc. Ở đây xét tập writer có thể phù hợp dữ liệu và cả hành vi tự điều chỉnh sau rollback. Đọc A chỉ tạo cạnh tiềm năng. Cần sửa B khi giá trị cuối khác đích sau khi đã tính cả hội tụ, quyền ghi và ràng buộc. Một writer max(A,u) có đọc A nhưng khi u đủ cao tác động bằng 0. Khi A=3,u=3,B=3, copy(A) và trả u đều đúng. Nếu bỏ action đưa A về 1, hai đích là 1 và 3. Không thể chọn một giá trị B tĩnh bảo đảm cả hai. Nếu controller tự tính lại thì sửa A có thể đúng ở cả hai thế giới. Đây là phân biệt disagreement, impact và utility của can thiệp. Chưa nhận tính mới cho selective replay hay version space.

### 5. Hình thức hóa và thuật toán
Trên chuỗi writer riêng biệt, H_j={f | f(x,u)=y với mọi quan sát j}. Cho h trong tích H_j, đích T_h là replay bỏ action nhưng giữ đầu vào ngoài. E_h(p) là tập ô sai so T_h sau patch p và một lượt reconcile theo thứ tự topo. g là sửa gốc có kiểm quyền.
- C13 áp giá trị chung của mọi T_h lên từng trường, kể cả trường sắp hội tụ.
- C14 duyệt tập con patch chung nhỏ nhất sao cho mọi E_h rỗng. Nếu không có thì giữ toàn bộ. Mất lợi ích khi chỉ một trường chưa rõ.
- C15 yêu cầu E_h(p) ⊆ E_h(g) với mọi h. Tối thiểu hóa lần lượt max |E_h|, tổng |E_h|, số ghi. Tổng phụ thuộc số cách biểu diễn. Tìm kiếm O(2^d d ∏|H_j|).
- C16 (project) đặt V0 là singleton giá trị gốc sau g. Tính Vj={f(x,u_j) với x thuộc V trước, f thuộc H_j}. Bỏ qua ghi nếu cạnh tự reconcile. Nếu cạnh tồn lưu và Vj singleton thì sửa về giá trị ấy. Nếu đa trị giữ nguyên và đánh dấu chưa hoàn thành. Nếu H rỗng dừng. O(Σ |H_j| |V trước|) sau lọc. Quy nạp trên chuỗi cho tập giá trị chính xác khi chọn writer độc lập, u cố định. Nếu mọi cạnh tồn lưu có đích xác định, từng cạnh tự hội tụ sẽ nhận đúng input và cho đúng output. Không mở rộng bảo đảm sang DAG có phụ thuộc chung, vòng lặp, writer lặp hoặc nhiều trường cần giao dịch. So sánh C15 và C16 là kiểm tra hữu hạn, chưa phải định lý tương đương chung.

### 6. Thực nghiệm
A chưa chạy. B offline dùng stack, rollback tool và generator gốc với stub từ probe, snapshot giả lập và kubectl 1.34.1 patch --local cho nhánh mới. 8 ca × 4 nhánh. Khi từ chối, original pop và báo thành công, Checked giữ node. Khi RV cũ, JSON Patch test chặn ghi. L5 ở fixture cho payload cũ (1,0,0,0), three-way (1,3,3,1), C16 (1,1,1,1). Một ConfigMap, không xác nhận kết quả apply thật. Checked chỉ hỗ trợ đường YAML một đối tượng. Chưa có multi-object commit hay kiểm health thật.

C gồm 1208 dòng có cặp lặp. Mỗi chế độ lịch sử có L1 một, L2 một, L3 hai, L4 24, L5 576. L4/L5 có cả đối chứng không có hiệu ứng. Mỗi cạnh chọn copy, trả u, max, u từ 1 đến 4 và cờ tự hội tụ. Tất cả L4–5 có thêm D hợp lệ trên root. Do đó snapshot toàn root luôn mất D và từ chối khi RV thay đổi luôn bỏ sót sửa gốc. Đây là stress test, không dùng kết quả đó để tuyên bố vượt STRATUS. Với 0 ví dụ bổ sung:

| Cách | Đúng /600 | Ô sai | Phá ô đúng | Vi phạm cạnh trước hội tụ | Ghi hạ nguồn |
|---|---:|---:|---:|---:|---:|
| Snapshot mô phỏng |0|858|600|150|0|
| Version nghiêm |0|1044|0|0|0|
| Field, three-way, ownership hoặc conflict |414|258|0|150|0|
| Một writer khớp đầu tiên |471|170|118|123|656|
| C13 |489|147|0|93|186|
| C14 |405|396|0|129|78|
| C15 và C16 |489|147|0|168|93|

Invariant ở đây chỉ là số phương trình cạnh active chưa thỏa trước reconcile. Sau một sweep bằng 0 theo thiết kế. D được giữ ở 600/600 trừ snapshot. C16 phải chấp nhận nhiều bất nhất tạm thời hơn C13. L3 three-way đúng 1/2, owner 2/2 nhờ thông tin writer lý tưởng. C16 trung bình 2,1 µs, C15 13,17 µs trong lần chạy này, không gồm cluster. Không có LLM hay retry tác vụ, task success, token và retry thực chưa đo.

### 7. So sánh và phản ví dụ
C16 so three-way trên toàn cạnh tự hội tụ cùng đạt 156/156. Mọi cạnh tồn lưu 108/156 so 78/156. Hỗn hợp 225/288 so 180/288. C16 xác nhận 405/600 và đúng thêm 84 ca chưa chứng nhận. Hai ví dụ đối chiếu (1,3),(3,1) phân biệt hoàn toàn ba luật nên 600/600 là điều kiện thuận lợi nhân tạo, lookup chỉ đạt 435/600. Thêm min và hằng 1..4 vào miền, C16 giảm về 414/600 với một vết, 522/600 khi thêm hai ví dụ. Khi writer đầu thực ra luôn trả 3, miền hẹp xác nhận sai 46/200 rồi 62/200. Miền rộng 0 xác nhận sai trên tập này, nhưng sửa gốc cũng đủ. Không coi kết quả trên là xác nhận độc lập. [Bảng stress](codex_recovery/parent13/stress.txt).

### 8. Giữ và bỏ
Giữ replay, phân biệt ảnh hưởng và khả năng sửa, counterexample khả thi, yêu cầu consistency. Không đưa C4/C6 vào runtime hay chuyển chương trình DEV sang Kubernetes. 5/1246 của baseline sửa dần là trên schema khác. Chỉ dùng làm world model sau kiểm tra factual trên controller thật. Không có đường gọi luật thật từ recovery.py.

### 9. Thách thức còn lại
Mất lợi thế khi nới miền là bottleneck nhận dạng. Cả phiên bản hẹp và rộng vẫn biết sẵn cấu trúc đường, lịch hoạt động và nhận được input exogenous. Cần phân biệt hội tụ chậm với hậu quả không tự đảo. Thêm bằng chứng có thể tăng tự tin sai ngoài họ. Cần từ chối chứng nhận nếu không xác lập điều kiện mô hình. Không dùng patch tùy ý với PVC/Pod do controller quản lý.

### 10. Vòng tiếp
Đo trace thụ động trước, từ root patch đến ổn định trên AIOpsLab scale và target-port, ghi nhận UID, actor, gap và thời gian. So với sửa root + chờ đúng cùng deadline. Chỉ đi sâu nếu còn sai lệch hợp lệ cần khắc phục. Trên replay cô lập, chọn cặp history khiến hai writer khớp factual bất đồng về hành động sửa tối thiểu. Chấm trên cơ chế chưa xem, không dùng EXEC-27.
## C16 · Nhận dạng hành động phục hồi dưới bất định về hội tụ

### 1. Phương pháp hiện tại và giới hạn
Mục tiêu tiếp tục STRATUS, xét tối thiểu hóa số trường agent phải can thiệp để đạt trạng thái không có hành động lỗi, dưới hạn quan sát xác định trước. Không đồng nhất điều này với số request, health hay thành công trên benchmark. [Mã và raw output](codex_recovery/c16_decision/). Mọi thí nghiệm ở đây đều là mô phỏng hoặc thành phần offline. C16 gốc nhận cờ active chính xác. Vòng này bỏ cờ này khỏi bộ chọn bằng chứng. Không sửa EXEC-27.

### 2. Phân rã nguyên nhân
[paired.py](codex_recovery/c16_decision/paired.py) tái tạo 1.208 dòng, lấy 600 L4–5 không ví dụ bổ sung. Mỗi phương pháp có cùng bốn mốc gồm can thiệp đầu, một lượt topo, sửa bổ sung, lượt topo cuối. Wait dùng root repair, chờ một lượt, rồi áp mọi giá trị xác định từ C13 còn khác live. Không đếm ghi nếu giá trị không đổi. Đơn vị là một trường, mỗi lần sửa tính riêng. Invariant là phương trình của cạnh active, không phải kiểm tra sức khỏe Kubernetes.

| Phương pháp | Đúng cuối | Ghi trực tiếp | Tổng ghi | Ô sai tại 4 mốc | Vi phạm tại 4 mốc | Hoàn tất bền vững lần đầu ở từng mốc |
|---|---:|---:|---:|---|---|---|
| Sửa gốc |414|600|786|444/258/258/258|150/0/0/0|300/114/0/0|
| C13 + gốc + chờ + sửa còn lại |489|702|897|444/258/156/147|150/0/9/0|300/114/66/9|
| C13 |489|786|897|258/147/147/147|93/0/0/0|414/75/0/0|
| C15, C16 |489|693|897|351/147/147/147|168/0/0/0|348/141/0/0|

Thời điểm là pha logic, chưa có độ trễ giây. C16 đạt trạng thái đúng bền vững sớm hơn wait ở một số ca, tiết kiệm 9 lần ghi trực tiếp, chuyển việc sang controller. C13 chủ động còn hoàn tất sớm hơn C16. Tổng ghi bằng nhau giữa ba cách. Với hai ví dụ, wait/C16 cùng đúng 600, ghi trực tiếp 858/822, tổng cùng 1044. Xem [paired.txt](codex_recovery/c16_decision/paired.txt).

Gốc + chờ → C13 + chờ đo lợi ích của suy luận phản thực **có điều kiện theo miền hẹp** (+75). C13 → C16 đo lợi ích từ bỏ can thiệp tự hội tụ (−93 lần ghi trực tiếp, 0 ca đúng thêm). Global consistency C15 không tăng số ca đúng ở chuỗi này. Nới miền làm mất 75 ca lợi thế ở một vết. Không cộng các hiệu ứng thành đóng góp độc lập. Chưa chứng minh C16 có năng lực phục hồi cuối vượt wait trên chuỗi cũ.

### 3. Kiến trúc cải tiến
~~~mermaid
flowchart LR
 A[ActionStack và quan sát factual] --> B[Tập thế giới phù hợp]
 B --> C[Replay chung tham số]
 C --> D[Miền kế hoạch phục hồi]
 D --> E{Đủ chứng cứ}
 E -->|Chưa| F[Chọn lịch sử làm rõ quyết định]
 F --> B
 E -->|Có| G[Patch có điều kiện]
 G --> H[Đợi xác minh độc lập trước khi pop]
 E -->|Hết ngân sách| I[Giữ node]
~~~
Giữ agent chẩn đoán, mitigation, prompt và retry. C16 áp dụng trên đường, graph.py là bộ giải tham chiếu riêng cho DAG nhỏ. Chưa tích hợp graph.py vào vòng truy vấn hay controller thật.

### 4. Core Methodological Contribution
Kế thừa [Javdani et al., AISTATS 2014](https://proceedings.mlr.press/v33/javdani14.html) về miền quyết định giao nhau và [Zhang et al., ICML 2022](https://proceedings.mlr.press/v162/zhang22ab) về phản thực chỉ nhận dạng một phần. Thay việc tìm một thế giới đúng duy nhất bằng tìm patch chung với điều kiện hội tụ được định nghĩa rõ. Không kế thừa bảo đảm xấp xỉ của các bài đó.

Gọi H là các thế giới phù hợp, T_h là đích phản thực, F_h(p) là trạng thái sau can thiệp và lịch điều chỉnh, P_h là tập patch có F_h(p)=T_h. Tách bốn câu hỏi:
- Nhận dạng mô hình khi còn một cơ chế trong miền. Chỉ số model ở đây còn yêu cầu cả thời điểm phản ứng.
- Nhận dạng trạng thái khi mọi T_h giống nhau.
- Nhận dạng hành động đủ khi giao các P_h khác rỗng. Hành động tối thiểu chung theo từng thế giới mạnh hơn, cần giao của các tập argmin số ghi khác rỗng. Trong chuỗi này mỗi h có một patch tối thiểu, chỉ số exact.
- Nhận dạng sự cần thiết khi tập vị trí bắt buộc can thiệp đồng nhất (need). Biết phải sửa B nhưng B có thể là 1 hoặc 2 thì chưa có giá trị chung. Ngược lại, nếu B sẽ tự điều chỉnh ở mọi h, sửa gốc là đủ ngay khi T_h(B) khác nhau. Nếu B tự sửa ở một thế giới và tồn lưu ở thế giới khác, ghi B có thể đủ cho cả hai nhưng thừa ở một thế giới.

### 5. Lý thuyết và thuật toán
**Điều kiện đủ C15 = C16.** Chuỗi hữu hạn, mỗi nút có một cha, writer xác định, độc lập giữa nút, H là tích khác rỗng của các miền cục bộ, cùng tín hiệu ngoài và hàm ở factual, replay và settle. Biết trước nút nào ghi đè hoàn toàn theo thứ tự topo và nút nào giữ nguyên. Đích tính theo replay. Chỉ cho phép patch các giá trị đích chung khác live như C15. Mỗi ghi có chi phí dương. Tách chuỗi thành các đoạn bắt đầu bằng gốc hoặc nút tồn lưu, sau đó là các nút tự hội tụ. Sau một sweep ghi trực tiếp lên nút tự hội tụ không đổi kết quả, luôn tốn thêm. Với đầu đoạn có đích chung khác live, sửa nó đưa cả đoạn về đúng đích trong từng thế giới bằng quy nạp. Không ảnh hưởng đoạn kế tiếp. Bỏ sửa làm sai ít nhất đầu đoạn trong mọi thế giới, nên bị trội nghiêm ngặt. Đầu đoạn có đích không chung không được ghi theo lớp patch này. Vậy C16 đạt điều kiện không tăng tập lỗi của C15 và tối ưu bộ ba mục tiêu của C15. Độc lập bảo đảm propagation cục bộ cho đúng miền vì mọi lựa chọn tiền tố có thể ghép với mọi hàm tiếp theo. Lập luận còn áp dụng cho rừng phân nhánh không nhập lại, không buộc chung chi phí. Không suy rộng từ việc trùng 1.208 ca.

**Phản ví dụ và sửa biểu diễn.** [graph.py](codex_recovery/c16_decision/graph.py) giữ một định danh thế giới chung khi tính mọi nút, tối ưu trên tập lỗi sau settle. B=C=h khi bỏ action, với h là bit ẩn. D=B XOR C luôn 0. Tích hai biên B,C sinh thêm D=1 giả. Ví dụ thứ hai, factual A=B=C=1, D=B XOR C=0. B tồn lưu có đích h, C tồn lưu có đích 0. Chỉ sửa C làm D=1, phá D vốn đúng nếu h=0. Solver loại patch này theo ràng buộc C15. Đường có writer dùng chung tham số cũng phải giữ ràng buộc chung. Với vòng lặp x←1−x không có điểm cố định nhị phân, quy nạp topo không còn đúng. Với trạng thái ẩn y←max(y,x), trả x về cũ không xóa ký ức. Cần đưa bộ nhớ và lịch vào thế giới, trải theo thời gian hữu hạn hoặc chứng minh hội tụ riêng. Chưa triển khai solver vòng lặp tổng quát.

**C16 với thời gian chưa biết.** Mỗi h gồm hàm f_j và thời điểm d_j trong {1,2,quá hạn}, điều chỉnh theo thứ tự topo tại hạn 2. Tại vị trí j lấy tập yêu cầu W_j={T_h(j) với h còn phù hợp và d_j quá hạn}. Nếu rỗng để controller sửa. Nếu singleton sửa khi khác live. Nếu có hai giá trị, không có patch tĩnh chung tại vị trí đó. Điều kiện cần do giá trị tồn lưu không bị ghi đè, đủ do quy nạp topo. Như vậy khi có chứng nhận, số ghi là nhỏ nhất trong các patch chung. Khi không có, mô phỏng chấm cả sửa từng phần, adapter thực nghiệm giữ node và từ chối ghi. Không được chuyển recovery rate mô phỏng thành success của adapter. Nếu không tin lịch sử phản ánh độ trễ hiện tại, cho phép mọi cạnh quá hạn. W_j trở thành toàn bộ miền đích. Chi phí tăng nhưng tránh lấy lịch cũ làm bảo đảm.

**Lấy bằng chứng.** Hai điểm (1,3),(3,1) của C13–16 được gắn cố định cho từng writer trong parent13/experiment.py. Không dùng nhãn từng cơ chế để chọn, nhưng biết họ và dùng chính hàm thật sinh kết quả. Hai cặp phân biệt copy, trả u và max. Thí nghiệm mới có sáu bản ghi quá khứ khả dụng. Biết chỉ mục writer, x trước, z sau, u và thời gian t. Một lần đọc trả một số f(x,u) hoặc f(z,u) tùy thời gian, không trả loại controller. Tất cả cùng trần 0/1/2 lần đọc, có thể dừng sớm. Recent dùng cuối thứ tự archive ngẫu nhiên, diverse dùng khoảng cách Hamming, model tối đa entropy câu trả lời, necessity giảm số loại patch tối thiểu, oracle xem hết sáu nhãn rồi chọn tập con ưu tiên chứng nhận. Oracle này là trần chứng nhận, không tối ưu recovery thực. C4 yêu cầu trace predicate chương trình, C6 yêu cầu mã donor và replay kiểu cũ, không có giao diện tương đương nên không gắn tên hai baseline đó cho proxy.

decision.py chia H theo câu trả lời khả thi. Tổn thất lá là bộ ba tổng số thế giới còn lỗi, tổng ô sai, số ghi nhân |H| của patch quy tắc trên. V(H,b)=min theo thứ tự từ điển giữa dừng và min_q Σ_y V(H_qy,b−1). Dừng sớm khi đã bảo đảm đúng, không truy vấn thêm để giảm ghi. Trọng số đều trên mô hình hữu hạn, nhạy việc đếm lặp. Dynamic programming tối ưu lựa chọn truy vấn cho quy tắc lá và điều kiện dừng này, không chứng minh tối ưu mọi chiến lược. robust.py đổi tổn thất lá thành |H| nếu chưa xác định được đích và 0 nếu xác định, cho phép trễ bất kỳ ở lượt hiện tại. Quy mô xấu nhất tăng theo số thế giới và số cây truy vấn, chỉ phù hợp tập nhỏ. Không dùng ground truth để chọn q. Sim cung cấp nhãn cho bản ghi sau khi q đã được chọn.

### 6. Bằng chứng thực nghiệm
[protocol.md](codex_recovery/c16_decision/protocol.md), [scores.txt](codex_recovery/c16_decision/scores.txt), [verify.txt](codex_recovery/c16_decision/verify.txt). 360 episode mới cùng họ 8 hàm, khác phân phối DEV, tối đa hai cạnh. Không so trực tiếp với 600 ca cũ. Dữ liệu cũ mở rộng miền và ẩn thời gian, 563/600 đúng với decision b=2.

| Bộ chọn | Đúng b=1 | Đúng b=2 | Chứng nhận b=2 | Tổng lượt đọc b=2 |
|---|---:|---:|---:|---:|
| Không hỏi |324|324|174|0|
| Ngẫu nhiên |341|347|297|720|
| Gần nhất |334|341|297|720|
| Đa dạng |339|346|308|720|
| Entropy mô hình |343|351|331|499|
| Theo tập hành động tối thiểu |346|352|337|526|
| Theo kết quả phục hồi |348|355|328|253|
| Oracle archive |347|355|345|xem hết 2160 nhãn|

Decision b=2 nhận dạng 5 mô hình, 282 trạng thái, 306 patch tối thiểu theo từng thế giới và 306 tập vị trí. 46 ca chứng nhận được patch chung khi chưa xác định trạng thái. 22 chứng nhận chưa xác định patch tối thiểu theo từng thế giới. Dùng 0/1/2 lượt ở 190/87/83 ca. So model thắng 4 thua 0, p ghép cặp hai phía 0,125 ở mức episode, chưa đủ bằng chứng vượt. Đây là các cấu hình lặp lại hữu hạn, không suy rộng ra quần thể controller. Duyệt mọi patch trên giá trị 1..4 kiểm tra 960 lá được policy b=2 ghé qua, xác nhận khả thi và chi phí tối thiểu khi có chứng nhận.

### 7. Thử thách lịch phản ứng và vòng cải tiến
Khi mọi controller hiện tại quá hạn, 53/328 xác nhận trước đó sai ở 360 ca. [Khóa phép kiểm tiếp](codex_recovery/c16_decision/confirm.md) rồi chạy 480 seed mới cùng họ. Mỗi cặp dùng cùng archive, so lịch ổn định với lịch trễ toàn bộ.

| Bộ chọn và giả định | Đúng ổn định | Đúng trễ | Chứng nhận | Xác nhận sai khi trễ | Ghi trực tiếp | Đọc |
|---|---:|---:|---:|---:|---:|---:|
| Random theo lịch cũ |462|371|387|56|524|960|
| Entropy theo lịch cũ |465|369|432|84|529|688|
| Decision theo lịch cũ |474|370|441|91|531|348|
| Decision cũ + bảo vệ lịch |474|426|373|0|594|348|
| Robust chọn theo hạn |472|462|438|0|631|413|
| Entropy + bảo vệ, bổ sung |465|449|411|0|611|688|
| Random + bảo vệ, bổ sung |462|411|353|0|567|960|

Tách hiệu ứng. Loại xác nhận sai trong phép thử này đến từ giả định cho phép mọi cạnh trễ. Đổi logic truy vấn trên cùng lớp bảo vệ tăng 36 ca đúng khi trễ so giữ nguyên truy vấn, thêm 37 ghi, 65 đọc, mất 2 ca ổn định. So entropy có bảo vệ, tăng 13 ca khi trễ. Hai hàng cuối exploratory sau khóa. Không giải quyết misspecification hàm ngoài miền. Tất cả kết quả mô phỏng cho phép patch từng phần và ghi trên trường giả định có quyền.

### 8. Tích hợp và phạm vi giữ lại
[adapter.py](codex_recovery/c16_decision/adapter.py) tái sử dụng lớp RollbackTool, ActionStack và adapter offline, mock CrewAI, JSON Patch bằng kubectl --local trên ConfigMap, 12 ca × 2 phiên bản. 11 pending validation, 11 conflict, 2 unresolved. Không pop khi chưa có xác minh ngoài. Chưa chạy Kubernetes. git ls-remote chưa phân giải được github.com, Docker socket từ chối, kubectl chưa có context. Không dùng API trả phí.

### 9. Bất định không thể loại bỏ từ một prefix
Với bất kỳ cửa sổ hữu hạn, writer sẽ đổi ngay sau cửa sổ và writer không bao giờ đổi có thể cùng lịch quan sát. Không suy ra persistence bằng timeout. Cần deadline nghiệp vụ, sự kiện xác nhận hoặc cận trễ có bảo đảm. [Deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#progress-deadline-seconds) có điều kiện tiến độ, chưa bảo đảm hội tụ. [HPA](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/#stabilization-window) lưu lịch đề xuất. [StatefulSet](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/#persistentvolumeclaim-retention) có chính sách giữ PVC. Không suy ra quyền xóa PVC. GET/watch, observedGeneration, status, audit log và metric lịch sử có thể cấp một phần quan sát. Không tự có graph, chính xác đầu vào đã đọc, u, số lần xử lý, chi phí đồng nhất, archive cân bằng hay hàm ổn định. Đây là những thông tin giả định cần kiểm tra.

### 10. Vòng tiếp
Giữ C16. So mô hình giới hạn độ trễ có bằng chứng với bảo vệ toàn bộ trên trace Kubernetes không đầy đủ. Kiểm định khả năng viết tối thiểu theo từng UID và tính hợp lệ trung gian, đặc biệt ở chỗ nhập nhánh. Tách đánh giá policy sửa một phần và adapter chỉ nhận patch được chứng nhận. Không mở rộng tuyên bố ra STRATUS end-to-end.

## 0010 · Củng cố và kiểm chứng C16 Robust

### 1. Hiện trạng
[Bản thảo tiếng Anh](PAPER_DRAFT.md) là tài liệu cho bài nghiên cứu. [Mốc đóng băng và cách tái lập](codex_recovery/validation16/README.md) bảo tồn toàn bộ code, dữ liệu #0009 và source liên quan. Chạy lại trong bản sao, diff khớp. Không thay đổi tiêu chí khóa. Tiêu chí chính cũ là số episode xác nhận sai khi trễ toàn bộ so với decision2. Các phân tích bổ sung sau khi đã xem dữ liệu là exploratory.

### 2. Nguyên nhân
Mọi ca thắng trước Entropy có bảo vệ khi trễ đều cần thêm trường ghi. 9 ca thêm 1, 4 ca thêm 2. Trong 18 ca cả hai sai có 3 ca Robust ghi thêm 1. 449 ca cùng đúng có số ghi bằng nhau. Ví dụ seed 960018 live (4,4,4), gốc 1, hai max với u=(3,1), đích (1,3,3). Entropy đọc 1,4 chỉ sửa gốc. Robust đọc 5,1 xác định cả hai hậu quả. Khi lịch ổn định 7 thắng, 465 cùng đúng, 8 cùng sai, 0 thua. Thêm bằng chứng cho phép biết thêm vị trí nên ghi, cũng làm tăng chi phí. Không tiếp tục dùng 50% giảm ghi làm claim chính.

### 3. Kiến trúc thống nhất
Joint propagation giữ cùng định danh thế giới qua từng writer, xuất T_h. Recovery Action Identifiability xét giao các tập patch hợp lệ và chi phí. Decision-directed acquisition chọn bản ghi làm giảm số thế giới chưa thể ra quyết định, lặp lại bước suy luận. Đầu ra là patch, chứng nhận có điều kiện và quyết định từ chối. Chi tiết module, sơ đồ, pseudocode, giả định và độ phức tạp trong PAPER_DRAFT §§6–10. Bộ chọn đóng băng liệt kê thế giới, uniform theo assignment, không tối ưu trực tiếp chi phí ghi.

### 4. Core Methodological Contribution
Phân biệt hành động đủ chung, hành động chung rẻ nhất và một hành động tối ưu riêng cho mọi thế giới. Tập đích có thể đa trị khi các cạnh chắc chắn hội tụ. Với Robust cho phép mọi cạnh cùng trễ, mỗi trường cần giá trị chung, nên nhận dạng patch tĩnh đầy đủ tương đương nhận dạng vector đích trong mô hình này. Không dùng 46 ca của phiên bản tin lịch hội tụ để khẳng định Robust vẫn nhận dạng được hành động khi đích mơ hồ. Nhận dạng mô hình đầy đủ vẫn không cần thiết. Kế thừa decision regions, counterfactual replay và variable elimination. Chuyển đổi đã làm nằm ở ràng buộc theo lịch controller và cách chọn bằng chứng theo miền hành động. Tính mới tổng quát còn mở.

### 5. Thuật toán và lý thuyết
Định lý đường độc lập C15–C16 giữ nguyên với chi phí cộng dương, tập patch unanimous, miền tích, lịch topo ghi đè đã biết. Với DAG, [factors.py](codex_recovery/validation16/factors.py) biểu diễn quan hệ hữu hạn, dùng chung biến tham số. Mỗi bước nối mọi bảng chứa biến bị loại rồi chiếu bỏ biến đó, tương đương tồn tại một giá trị mở rộng chung. Suy ra miền đầu ra chính xác bằng quy nạp. 720 kiểm tra biên khớp vét cạn, chuỗi 36 bit dùng chung từng cặp XOR có 2^36 assignment, bảng trung gian lớn nhất 4 dòng. Đây là ví dụ độ rộng nhỏ, không chứng minh khả năng mở rộng tổng quát. Chưa thay solver đóng băng. Trường hợp hành động liên kết phải giữ biến hành động và constraint chung. Không suy ra từ singleton từng trường rằng mọi ràng buộc hệ thống đều thỏa.

### 6. Kiểm chứng thống kê
[Thống kê](codex_recovery/validation16/stats.txt) và [tỷ lệ](codex_recovery/validation16/rates.txt). 480 seed cũ, không phải holdout mới. Chứng nhận sai khi tất cả trễ giảm 91/480 → 0/480 so decision2, chênh 18,96 điểm, CI cụm 95% [9,47,28,89]. Tỷ lệ sai trong chứng nhận tương ứng 91/441 và 0/438. Cận trên Clopper–Pearson hai phía theo episode của 0/438 là 0,84%, giả định độc lập. Không bảo đảm ngoài miền.

So Entropy có bảo vệ, chênh ổn định +1,46 điểm [0,52,2,71], trễ +2,71 [1,30,4,44], coverage +5,63 [3,47,8,51]. Bootstrap cặp 20.000 lần trên 71 cụm tuple hàm theo thứ tự. Kiểm định đổi dấu theo cụm p tương ứng 0,015625, 0,000977 và xấp xỉ 0,000001. Cụm theo cả thời gian 217, chênh trễ [1,30,4,38]. Không hiệu chỉnh nhiều so sánh. Exact McNemar theo episode trễ p=0,000244. Mức ý nghĩa phụ thuộc giả định đổi dấu giữa các cụm.

### 7. So sánh công bằng
[Kết quả ngân sách](codex_recovery/validation16/matched.txt). Khi ép đủ hai đọc, bù truy vấn dư bằng entropy hoặc bản ghi chưa đọc, Robust/Entropy/EC² đúng trễ 462/449/460. EC² là đối chứng chuyển từ cắt cạnh giữa các lớp đích. Robust so EC² thắng 2 hòa 478 thua 0, p cụm 0,5. Cùng trần hai ghi mỗi ca, cắt theo gốc rồi thứ tự topo, đạt 445/437/445. Cùng tổng 611 ghi và 480 gốc bắt buộc, cấp gói nguyên nhỏ trước đạt kỳ vọng 452/449/453. Cấp trường ngẫu nhiên, Robust 442,95 và Entropy 449. Ở tổng 531, cấp gói nhỏ trước, Robust 381,82 và decision2 370 khi trễ, nhưng 448,21 và 474 khi ổn định. Các can thiệp cắt patch không bảo toàn chứng nhận. Đo riêng số ô sai giữa/cuối và số ghi ở bảng paper. Trên 411 ca cùng chứng nhận, cả hai đúng 411/411, cùng 533 ghi. 27 ca tăng coverage là khác biệt chính. Không có bằng chứng vượt đối chứng mạnh ở mọi ngân sách.

### 8. Transfer và thành phần giữ lại
Giữ Original STRATUS và Checked trong parent13/component.py, ba-way và wait trong các thí nghiệm trước, không trộn kết quả component với điểm 480. Root và three-way trùng ở panel không ghi đè gốc. [wait.txt](codex_recovery/validation16/wait.txt) có thêm đối chứng C13 chờ dùng cùng thông tin đã chọn, một lượt topo trước sửa còn lại. [strict.jsonl](codex_recovery/validation16/strict.jsonl) chạy điều kiện từ chối như adapter, 4 phương pháp × 2 lịch × 480. Robust đúng 438 thay vì 472/462, từ chối 42, ghi 578. Entropy đúng 411 thay vì 465/449, từ chối 69, ghi 533. Partial được định nghĩa giảm Hamming so không sửa ở cùng lịch mà chưa hết lỗi. Robust có 8/480 ổn định và 18/480 trễ, Entropy 15 và 31. Khi strict, trường gốc sai không thay nên từ chối không được tính là đúng. Chưa xác minh health trên cluster.

| Đầu vào | Nguồn hoặc tình trạng |
|---|---|
| UID, resourceVersion, live và patch response | GET/API với RBAC phù hợp, cần kiểm phiên bản trước ghi |
| Trạng thái trước agent, sự kiện | Tự ghi trước lệnh, watch, audit nếu bật, có thể thiếu |
| Writer cuối và quyền sở hữu | managedFields, audit và ownerReferences chỉ là manh mối |
| Quan hệ đọc và tham số chung | Phải suy luận hoặc instrument, simulator cấp sẵn đường |
| Tín hiệu u, bộ nhớ, archive đầy đủ | Có thể lấy một phần qua metrics/log, giả định đặc quyền ở đây |
| Cận trễ có bảo đảm | Hợp đồng hệ thống nếu có. Không suy ra từ một prefix im lặng |
| Đích phản thực và luật thật | Không quan sát trực tiếp, chỉ scorer được dùng |
| Ghi tùy ý lên mọi trường | Không thực tế với status, tài nguyên do controller quản lý hoặc dữ liệu không thể đảo |

### 9. Sai mô hình
[stress.txt](codex_recovery/validation16/stress.txt) ghi 240 seed mới ghép cặp mỗi điều kiện. Chứng nhận sai/tổng chứng nhận lần lượt là cơ sở 0/207, thiếu nhánh 110/204, nhầm cha 49/206, shared writer 0/202, bộ nhớ 23/199, luật lạ 212/215, trễ 0/207, archive rút còn hai mục 0/161. Thiếu live chặn ở giao diện cả 240. Không cấp equality shared cho phương pháp, khi cấp chẩn đoán có 217 chứng nhận. Wrapper mới từ chối câu trả lời ngoài miền. Probe bổ sung ở record chưa dùng bắt được 26/110 lỗi nhánh, 23/49 nhầm cha, 6/23 memory, 112/212 luật lạ nhưng đánh dấu cả 67 chứng nhận đúng trong ca memory. [Chỉ dùng ngân sách dư](codex_recovery/validation16/reserve.txt) còn 93/171, 31/188, 19/136, 103/106 sai tương ứng. Bác bỏ việc coi kiểm tra tương thích đơn thuần là đủ. Không đưa probe vào phương pháp đóng băng.

### 10. Bước xác nhận còn thiếu
Kiểm tra trên cụm cô lập với HOME, Docker context, kubeconfig và thông tin xác thực riêng. Hiện Docker desktop-linux không cho kết nối, thiếu kind, kubectl không có context, git ls-remote không phân giải github.com. Chưa chạy AIOpsLab/ITBench hoặc tính task success, chi phí token, độ trễ thật. Ưu tiên đối chứng EC², protected entropy và C13 + wait ở ngân sách ghi đã khóa trước trên trace thật. Không dùng lại panel này để xác nhận claim mới.

## 0011 · Kiểm chứng C16 Robust với đối chứng miền hành động

### 1. Hiện trạng
[Thư mục và hướng dẫn](codex_recovery/validation11/README.md). Docker context desktop-linux từ chối socket, thiếu kind, kubectl chưa có current-context, git ls-remote không phân giải github.com. Đã tạo cluster.sh, smoke.py và test_smoke.py. Chỉ nạp code rollback từ bản sao và chạy kiểm tra hợp đồng transport offline. Không phát sinh mẫu Kubernetes. Không tính tỷ lệ mất cập nhật hoặc tự hội tụ khi chưa có mẫu. Trong snapshot, crew.py:291–315 đặt undo đầu lượt mitigation. NL2Kubectl sinh inverse trước khi thực hiện và đẩy stack sau thao tác thành công. Việc gọi tool do agent, retry còn phụ thuộc validation và submit trong agent/base.py. Chưa quan sát kích hoạt thật. C16 không thay trực tiếp được khi không có đầu vào và validator.

### 2. Vấn đề cần tách
Điểm 480 cũ trộn mục tiêu, trần ngân sách và số lượt thực dùng. Vòng này khóa trước bench.py và protocol.md, 960 seed 980000–980959 cùng họ. Không thay kết luận cũ. Cùng lớp 8 hàm, tín hiệu, archive 6 dòng, trì hoãn tùy ý, cùng quyền dừng, cùng quy tắc chứng nhận. Giá trị thực tế của từng lần đọc/ghi chưa biết. Đơn vị ghi là trường đổi. Confidence về tần suất ngoài họ không suy ra từ đây.

### 3. Cơ chế và thông tin
H → replay chung writer → patch bắt buộc cho mỗi thế giới → miền quyết định khả thi dưới trần w → truy vấn b lần → patch hoặc từ chối. w nằm ngay trong hàm terminal, trước khi chọn câu hỏi. Khi w=3 so với mã đóng băng ở cả b=0,1,2, patch, certificate và thứ tự truy vấn khớp ở mọi episode. Không cấp ground truth cho policy. Bằng chứng là giá trị lịch sử, khác lời gọi counterfactual oracle. Strict giữ nguyên khi chưa có chứng nhận. Partial tối đa số trường sai có đích chung sửa được dưới trần, phá hòa theo thứ tự topo. Không gán chứng nhận cho kết quả partial.

### 4. Core Methodological Contribution
Với mọi controller có thể trễ đồng thời, static patch bắt buộc ghi đúng toàn bộ đích khác live. Hai thế giới có patch tối thiểu khác nhau không thể dùng cùng một patch tĩnh, giả sử không có conditional writes. Miền hành động vì thế trở thành các lớp rời. [Javdani et al.](https://proceedings.mlr.press/v33/javdani14.pdf) nêu trường hợp HEC với k=2 tương ứng EC². Kết quả bằng nhau khi w=3 là tất yếu, không phải bằng chứng C16 vượt HEC cho miền chồng lấn. Nếu reviewer kết hợp inference chuẩn, DRD hữu hạn và giả định lịch này thì tái tạo được quy tắc ra quyết định. C16 Robust đóng băng không cần variable elimination cho đường ngắn. Đóng góp khả dĩ là điều kiện khi nào có thể bỏ qua một phụ thuộc, cùng đo lường thực tế. Chưa chứng minh thuật toán lõi mới.

### 5. Formulation, giới hạn và contingent policy
Đặt R_p={h : F_h(p)=T_h, cost(p)≤w}. Một action chung tồn tại iff có p với H⊆R_p. Với hữu hạn và chi phí hữu hạn, lấy min trên p thỏa. Tổng quát hơn khi biết hợp đồng hội tụ, bỏ qua yêu cầu giá trị của các nút sẽ ghi đè hoàn toàn, dùng W_j như mục 0010. Có thể tồn tại giao các action đúng dù đích khác nhau. Shared parameters cần giữ chung assignment, projection biên độc lập có thể sinh thế giới giả. Exact VE phụ thuộc bề rộng cảm sinh. Tìm cây b lượt có chi phí tăng theo số trạng thái niềm tin, không scale mặc định. Bộ dừng chung dùng kiểm tra tồn tại một nhánh quan sát còn có thể đạt chứng nhận. Phân bổ động C16 tối đa số thế giới nhận patch dưới ngân sách. DRD chính xác xét phép thử ở mỗi nhánh với cùng mục tiêu và dùng số đọc kỳ vọng để phá hòa.

Với contingent policy và quan sát o, cần một continuation chung đúng cho từng H_o, gồm chi phí phần đã làm. Nếu có một observation im lặng tương thích với tất cả thế giới bất đồng và tất cả vẫn có thể trễ thì không bảo đảm đúng mọi nhánh. Sau sửa gốc giả định được phép, quan sát thêm nút thứ nhất ở tick 1, rồi xem xét mọi trường còn lại có thể trễ, 88 ca chưa chứng nhận có 46 ca tồn tại nhánh có ích, 10 ca xác định đích theo lịch mô phỏng ổn định, 0 bảo đảm mọi nhánh. Đây là phân tích sau phép thử, không so trực tiếp với strict. Chưa có lý do thay đổi kiến trúc.

### 6. Kết quả
[Thống kê](codex_recovery/validation11/summary.txt), [Pareto](codex_recovery/validation11/pareto.csv). Strict, b=2, w=3. C16 872/960, EC² và HEC rời 851, entropy 823, greedy tối đa chứng nhận một bước 860. So EC², 21 thắng, 939 hòa, 0 thua, chênh +2,19 điểm, CI cụm 95% [1,31 đến 3,33], p=0,00000763. 72 cụm tuple hàm, sign-flip ghép cặp và bootstrap cụm 20.000 lần seed 11. Trọng số episode, giả định đổi dấu theo cụm. Không tính theo sample độc lập trong cụm. C16 dùng 830 đọc, 1.132 ghi strict, EC² dùng 685 và 1.093. EC² chỉ dừng tự nhiên dùng 710 đọc, cùng 851 đúng. Không ca xác nhận sai trong lớp này do kiểm tra bằng miền chứa cơ chế thật. Không ngoại suy. Cùng trần không đồng nghĩa cùng chi phí đã dùng.

### 7. Đối chứng mạnh nhất
[region.txt](codex_recovery/validation11/region.txt) là phép đối chiếu bổ sung sau khi có số chính. DRD chính xác xác nhận đúng cùng tập với C16 ở cả w=1,2,3, lần lượt 637/846/872. Chi phí đọc 539/655/669 so với 736/820/830. Ở w=3 cùng 1.132 ghi, nhưng bớt 161 lượt đọc (19,4%). Trung bình pha logic trên ca nhận 1,61 so 1,77. Không tính network. CPU trung vị theo more.txt có thể tăng. C16 không chiếm ưu thế Pareto so bộ này trên chi phí quan sát và can thiệp. Không gán kết quả cho novelty của DP.
 
### 8. Tách strict và partial
Ở b=2,w=3, partial C16 đúng 942 ổn định, 912 trễ, 1.239 ghi trực tiếp, 1.280 tổng ghi ổn định. EC² 935/899, 1.221/1.271. Lỗi ngay sau patch và cuối ổn định lần lượt 61→20 và 79→29. Strict 168→168 và 207→207. Sửa gốc rồi đợi đạt 851/668. C13+wait cùng evidence C16 đạt 939/912, ghi 1.058 trực tiếp khi ổn định. Sửa sau thời gian quan sát tại hạn, không cấp sweep thứ hai. Các kết quả wait không phải strict. Không có token LLM, chưa đo latency thật.

### 9. Misspecification và giả định liên quan
Kiểm 409 ca hai cạnh đã được C16 xác nhận. Cho phép thay tùy ý một ô bảng writer đầu, giữ nguyên dữ liệu factual/đã hỏi, cấu trúc, tín hiệu và writer thứ hai trong từng thế giới. Nếu thay ở input ngoài tuyến factual và replay thì không ảnh hưởng do quy nạp. Với mỗi giả thuyết h, sai lệch δ không đổi quyết định đủ khi F_{h+δ}(p)=T_{h+δ}. Cần kiểm cả hai vế, không chỉ một nhánh đổi. Với chuỗi topo có hợp đồng hội tụ, đủ và cần là mọi vị trí tồn lưu sau patch khớp đích dưới mọi δ đang xét. Khi nút đầu hội tụ và nút sau tồn lưu, điều kiện chính xác là ảnh qua hàm thứ hai của mọi giá trị thay thế khả thi vẫn bằng yêu cầu cũ. Trong 393 ca tồn tại thay đổi đích thứ nhất, 191 không thể phá patch trong hợp đồng này và 202 có phản ví dụ. Nếu cả hai hội tụ, 0 phản ví dụ. Nếu nút đầu tồn lưu thì cả 393 có phản ví dụ, kể cả lịch trễ toàn bộ. 16 ca còn lại không thay được đích bằng can thiệp đã định. [counter.jsonl](codex_recovery/validation11/counter.jsonl). Không cung cấp loại hội tụ thật cho agent. Mask là điều kiện chẩn đoán. Không bảo vệ thay đổi bộ nhớ hay sai cạnh. Không dùng đây như tỷ lệ lỗi thực.

### 10. Tiếp theo
Chạy kịch bản độc lập với LLM trên kind riêng khi có quyền. Xác minh trên trace có tồn tại tín hiệu phản hồi làm hẹp tập quyết định trước deadline và giữ nguyên đánh giá strict, DRD, EC². Chỉ sau đó chạy agent gốc AIOpsLab và ITBench. Không tự động ghi lên tài nguyên người dùng.

## 0012 · Khi sai mô hình nhưng quyết định vẫn đúng

### 1. Hiện trạng
Giữ STRATUS, C16 Robust và Exact DRD. [Mã, protocol và kết quả](codex_recovery/ident12/README.md). Đây là phép kiểm sau khi sửa gốc đã được cho phép, khác strict trước khi đụng gốc ở 0011. Không xếp chung hai tỷ lệ. Chưa chạy Kubernetes thật. Docker từ chối socket, kind chưa có, Kubernetes chưa có context, GitHub không phân giải từ shell. Đã kiểm lại checksum đóng băng. Không thay đổi EXEC-27.

### 2. Nguyên nhân
Gồm A gốc, B=F(A), C=G(A,B) với ngữ cảnh ngoài cố định. Khi mọi writer có thể trễ, không thể bỏ qua hai đích khác nhau bằng patch tĩnh. Không thay giả định đó bằng dự báo lạc quan. Tách dự đoán hội tụ trong tương lai khỏi bằng chứng một phản ứng đúng thế hệ đã hoàn thành. Một lần phản ứng sau sửa gốc chỉ thay thế replay của B nếu F ổn định, đủ đầu vào, không có ký ức liên quan, không xen ghi khác và chính đầu vào đó cũng xảy ra nếu agent chưa từng sai.

### 3. Luồng quyết định
~~~mermaid
flowchart LR
 A[Undo và sửa gốc đã được phép] --> B[Đọc phiên bản và phản ứng thực hiện]
 B --> C{Đủ bằng chứng B}
 C -->|Chưa| D[Tìm bản ghi F đúng ngữ cảnh]
 C -->|Có| E[Ràng buộc B phản thực]
 D --> E
 E --> F[Tìm G ở cặp A và B cần thiết]
 F --> G[DRD kiểm patch chung và quyền ghi]
 G --> H[Kiểm tra lại phiên bản hoặc từ chối]
~~~
Nhánh thiếu bản ghi dừng nếu không còn đường xác định. Prototype không gửi patch thật. Giao dịch trên nhiều resource cần validation độc lập. Không coi hai patch khác UID là một giao dịch nguyên tử.

### 4. Core Methodological Contribution
Phát hiện khoa học là ranh giới hiệu lực cục bộ. Với mọi thế giới và sai lệch được chấp nhận, chỉ cần kiểm các giá trị đích có thể ảnh hưởng trường tồn lưu hoặc invariant chung, nếu các writer còn lại chắc chắn tái tính đúng theo thứ tự. Không cần đúng toàn bộ bảng hàm. Khi tất cả có thể cùng trễ, mọi trường cần đích chung. Quan sát đã xảy ra có thể xác định một trong các đích, không hồi sinh lợi thế action identifiability so với state identifiability của static patch. Đóng góp là định vị chứng cứ và phản ví dụ cho giả định, chưa có thuật toán vượt Exact DRD.

### 5. Điều kiện và thuật toán
Gọi H(D) là tập completion của các bảng phù hợp lịch sử D. Patch đủ khi với mọi h thuộc H(D), F_h(p)=T_h và các ràng buộc ghi đều thỏa. Một sai lệch không liên quan nếu giữ nguyên điều kiện này. Tại nút tồn lưu đầu tiên có hai completion cho hai đích khác nhau, không còn patch tĩnh chung. Nếu biết nút giữa sẽ tính lại và nút cuối giữ nguyên, chỉ cần toàn bộ ảnh G của các B khả thi trùng với giá trị cuối cần giữ, không nhất thiết B trùng. Chưa cấp hợp đồng tương lai đó cho policy.

Thử lớp không tham số với mọi bảng F trên ba giá trị và mọi G trên cặp ba giá trị. Có 3^12 bảng ghép trước lọc. Không cần liệt kê. Khi F(a) chưa được chứng kiến, cần bản ghi F(a), sau đó mới cần G(a,F(a)). Với miền bảng tùy ý, nếu thiếu một trong hai giá trị có thể thay một ô chưa quan sát giữ mọi log còn lại, nên không có chứng nhận tĩnh. Nếu đủ và được phép, ghi đúng các mismatch với live là tối thiểu. Tính đủ dùng quy nạp trên hai nút, điều kiện cần dùng completion đối lập. Điều kiện này không tổng quát cho tập hàm có ràng buộc khác. Chi phí tra cứu O(|D|) để lập chỉ mục, tối đa hai lookup sau đó. DRD tham chiếu rút về 3×3^3=81 khả năng trước bằng chứng hoàn thành, vì các hàng G ngoài gốc mục tiêu độc lập. Không sử dụng ground truth để chọn câu hỏi.

### 6. Bằng chứng
DEV 240 seed. Sai cha: từ 106 chứng nhận sai trong 192 xuống 0/157 khi cho phép chọn một trong hai cha. Khi G thật sự dùng đồng thời hai cha, còn 68 sai trong 176. Sau phân rã, khóa protocol kiểm tra mới 480 seed 1020000–1020479 trên mỗi điều kiện. Mỗi lần cho đọc tối đa hai bản ghi trong sáu bản ghi, cùng ảnh chụp live, không cho phép tiên tri lịch tương lai. Tín hiệu done trong simulator là đặc quyền thay cho bằng chứng chuyển tiếp, chưa được xác minh trên cluster.

| Hai đầu vào | Chứng nhận | Sai trong đó | Đúng cuối /480 | Lỗi cuối | Ghi | Đọc |
|---|---:|---:|---:|---:|---:|---:|
| DRD với một cha chưa biết |372|133|276|221|228|635|
| Đọc hai bản ghi cuối, đủ ngữ cảnh |50|0|212|307|24|960|
| Khớp ngữ cảnh, bỏ tín hiệu chuyển tiếp |145|0|272|233|98|427|
| Một lần đọc |151|0|257|262|69|151|
| Cấm ghi trường B |177|0|274|245|86|285|
| Khớp đủ ngữ cảnh |207|0|304|201|130|315|
| DRD cùng miền và thông tin |207|0|304|201|130|315|

Đúng cuối gồm ca từ chối nhưng đã đúng. 207 ca chứng nhận bao gồm patch rỗng. 97 ca đúng thêm không phải thành công đã được chứng nhận. Tra cứu và DRD trùng action trên từng episode, 8.640 kiểm tra bổ sung qua quyền ghi và ngân sách. Đây là kiểm tra lớp mô hình, không phải tỷ lệ lỗi Kubernetes.

### 7. Ablation và thất bại
62 ca chứng nhận thêm khi có bằng chứng B, 0 mất. Lợi thế này biến mất khi toàn bộ phản ứng trễ, cùng 145 chứng nhận. Lịch sử DEV có 139/240 phản ứng trước hạn, panel chuẩn có 314/480, shift 0/480. Không dùng tần suất để cấp chứng nhận từng ca. Khi G thật sự là hàm một đầu vào B, DRD lớp biết đúng cha chứng nhận 397 ca (xem new.txt để đối chiếu theo dòng table), lớp rộng phải trả chi phí coverage. Khi bộ nhớ ẩn thay đổi đích C bằng phép quay giá trị nhưng mọi quan sát và câu trả lời không đổi, 207/207 chứng nhận khớp ngữ cảnh đều sai. Đây là cặp môi trường không thể phân biệt, không phải tần suất tự nhiên.

### 8. STRATUS và những phần giữ lại
Giữ Undo, stack, kiểm UID/RV của vòng trước. witness.py kiểm UID, generation, observedGeneration, đủ replica mới, available, ready, ownerReferences và Pod Ready. Quan sát Deployment trước/sau cùng resourceVersion giúp phát hiện xen thay đổi, không chứng minh snapshot nguyên tử hoặc không có state ẩn. [Mã DeploymentComplete](https://github.com/kubernetes/kubernetes/blob/master/pkg/controller/deployment/util/deployment_util.go#L687) và [sync](https://github.com/kubernetes/kubernetes/blob/master/pkg/controller/deployment/sync.go#L473) cho thấy cần đọc nhiều trường cùng nhau. Không ghi đè field do controller quản lý trong ablation owned. Trên cluster chỉ có kế hoạch thu bằng chứng, chưa nối tự động.

### 9. Điều kiện thất bại
Mất phiên bản, ngữ cảnh khác, trạng thái controller ẩn, sự kiện đã phát ra, tác động không thể đảo hoặc thiếu dependency đều có thể làm chứng cứ không hợp lệ. Khi biết thiếu thông tin phải giữ node. Lịch sử có thể mô tả cận số lần hoàn thành trong cửa sổ theo từng UID, không nhận dạng tương lai khi phân phối đổi. Cần kiểm bất biến trên tập thế giới chung. Chỉ commit cả nhóm nếu đích và quyền ghi cùng hợp lệ. Chưa giải quyết atomicity qua nhiều resource.

### 10. Bước tiếp
Chạy cluster.sh trong môi trường có quyền, kiểm bằng chứng generation đối chiếu rollout và thời điểm controller, ghi gap/timeout. So trực tiếp Exact DRD với cùng record, cùng cap và phép từ chối. Không tiếp tục bổ sung scoring. Chỉ cân nhắc lợi thế tính toán qua benchmark độ phức tạp, không tuyên bố chất lượng cao hơn bộ giải tối ưu cùng thông tin.

## 0013 · Học biểu diễn môi trường trước Exact DRD

### 1. Hiện trạng
Chính thức dùng Exact DRD từ ../ident12/worlds.py làm solver chung, kế thừa [Javdani et al.](https://proceedings.mlr.press/v33/javdani14.html). [Hướng dẫn và artifact](codex_recovery/representation13/README.md). Giữ bài toán, snapshot C16 Robust, các protocol cũ và EXEC-27. Mục tiêu mới là tự xây lớp ngữ cảnh mà agent có thể tái sử dụng khi cần ước lượng kết quả của việc bỏ hành động sai.

### 2. Phân rã 273 ca
[Danh sách từng ca](codex_recovery/representation13/refusals.jsonl). Có 222 thiếu riêng G(a,F(a)), 25 thiếu riêng F(a), 26 thiếu cả hai. Khi thiếu F, việc xác định G có mặt ở đầu vào đúng chỉ dùng nhãn để chẩn đoán sau thực nghiệm. Đã duyệt mọi đích khả thi sau khi mở cả sáu câu trả lời. Cả 273 vẫn đa trị trong lớp bảng tùy ý. Không có ca nào do DRD bỏ lỡ trong giới hạn hai lượt. Chỉ 97 trong 273 ca từ chối đã tình cờ đúng.

Nếu biết G(a,b)=h((a+b) mod 3) nhưng chưa biết h, 190/222 ca thiếu G có thể dùng bằng chứng tương đương. Còn 32 thiếu G ngay cả trong lớp đó, cộng 51 thiếu F thành 83. Đây là phân rã có điều kiện, không khẳng định thiếu thông tin tuyệt đối trước mọi giả định. Hồi cứu học phân hoạch từ DEV cùng họ lấy lại đúng 190 ca, 397/480 chứng nhận. Không có công thức modulo trong learner. Khi áp sang họ tables khác thì sai 198/397. Kết quả hồi cứu không phải xác nhận mới.

### 3. Kiến trúc
~~~mermaid
flowchart LR
 A[Log theo writer và thời điểm] --> B[Tìm tập cột giải thích biến thiên]
 B --> C[Đồ thị xung đột ngữ cảnh]
 C --> D[Tất cả phân hoạch tương thích]
 D --> E[Replay chung cho đích và bằng chứng]
 E --> F[Exact DRD giữ nguyên]
 F --> G[Patch chung hoặc giữ node]
~~~
Thông tin cũ được cấp sẵn gồm A đã đúng, vị trí B,C, bộ đối số của F,G, tín hiệu done không lỗi và nhóm DEV cùng họ. Thử nghiệm mới không cấp danh sách cha thật, phân hoạch hoặc đáp án phản thực cho planner. Vẫn cấp thứ tự và ID writer, giá trị quan sát, ranh giới nhóm cùng cấu trúc, chỉ mục archive, khả năng thiếu ít nhất một phép ghi sau deadline và giả định không bỏ sót cột. Mỗi writer dùng tối đa hai cột, tối đa ba lớp ngữ cảnh, dữ liệu ba giá trị. Đây là inductive bias mạnh, không phải khám phá cấu trúc hoàn toàn tự do. Cột lag là giá trị đại diện được sinh, không phải chuỗi thời gian thật. Các tập lựa chọn gồm toàn bộ cột trước mỗi writer, không chỉ các cột dùng thật.

### 4. Core Methodological Contribution
Tách cấu trúc dùng chung khỏi tham số từng môi trường. Hai đầu ra khác nhau trong một cơ chế là bằng chứng hai ngữ cảnh phải phân biệt. Đầu ra bằng nhau chưa chứng minh hai ngữ cảnh tương đương. Tích lũy ràng buộc qua các cơ chế có cùng phân hoạch nhưng khác bảng tham số, sau đó giữ chung assignment khi dự báo đích và câu trả lời. Kế thừa ý tưởng đồ thị bất tương thích từ [Heule và Verwer](https://www.cs.cmu.edu/~mheule/publications/DFA_ICGI.pdf). Không nhận novelty cho tô màu hay DRD. Đóng góp đang kiểm là dùng phân hoạch chung để chuyển bằng chứng cho quyết định phục hồi và giữ bất định về tập cha. Khi chuyển khác nhóm, sharing có thể gây sai mạnh.

### 5. Công thức và thuật toán
Giả định writer j trong môi trường e có dạng y=θ_ej(π_j(x_S)). Tìm tất cả S có 1–2 biến thỏa việc hai dòng cùng môi trường có y khác phải khác ít nhất một cột trong S. Nối cạnh giữa x_S và x'_S khi y khác trong cùng nhóm. Giữ mọi phép tô màu chính tắc ≤3 màu. Khóa màu bằng log đích, mỗi màu chưa biết có một giá trị dùng chung qua các xuất hiện. Với một miền không rỗng, hai ô được gộp an toàn theo giả định nếu không tồn tại tô màu hợp lệ tách chúng. Khi mọi assignment trong miền cho cùng patch thì kiểm quyền và cap. Nếu lớp thật không thuộc miền, chứng nhận không còn bảo đảm. Conditional prior đều trên cấu trúc hợp lệ và giá trị chưa quan sát, không hiệu chuẩn xác suất. Giới hạn tính toán với d cột, p cha và L dòng có O(Σ C(d,i), i≤p) tập cột, so cặp O(L²p) mỗi tập, tìm phân hoạch có thể lên tới K^(3^p) trước pruning, replay tăng theo số tổ hợp assignment. Không có tuyên bố scale.

### 6. Kết quả
[Khóa trước](codex_recovery/representation13/lock.md), [số liệu](codex_recovery/representation13/fresh.txt). 300 seed mới, mỗi seed có 3 writer gồm writer môi trường biến đổi tiếp trạng thái gốc. Mỗi writer dùng 6 log nguồn ×14 tuple và 3 tuple đích, tối đa 2 lượt đọc chung, 3 trường ghi. Mọi phương pháp cùng Exact DRD, cùng trần nhưng lượng đọc thực tế có thể khác.

| Biểu diễn ổn định | Chứng nhận | Sai trong đó | Đúng cuối | Ô sai | Ghi | Đọc |
|---|---:|---:|---:|---:|---:|---:|
| Tất cả cột, bảng thô |0|0|169|170|0|0|
| Học cha, chưa gộp ngữ cảnh |122|0|187|150|20|20|
| Bỏ lag |69|0|196|135|35|17|
| Phân hoạch đầu tiên |227|4|246|72|101|41|
| Tất cả phân hoạch hợp lệ |231|0|250|68|102|46|
| Oracle biết cấu trúc |236|0|252|65|105|46|

Endpoint khóa là chứng nhận đúng so học cha, 109 thắng, 191 hòa, 0 thua, +36,33 điểm, McNemar exact hai phía khoảng 3,08 × 10^-33 ở seed độc lập cùng họ. Không chứng minh hiệu quả hơn theo chi phí. Trong 131 ca ban đầu có hư hại, đúng có chứng nhận 81 so 18. 150/231 chứng nhận của lớp học chung là không cần sửa. 169/300 episode gốc đã đúng. Tập cha duy nhất đúng 892/900, 900/900 chứa tập thật trong các ứng viên. Trong 217/300 episode có dùng lag, không suy ra đã giải quyết trạng thái ẩn.

### 7. Ảnh hưởng tới quyết định
[Kiểm tra](codex_recovery/representation13/verify.txt) trên 231 episode đã chứng nhận, can thiệp từng cột ngoài/lag xuyên cả factual và phản thực với cùng bảng. Trong 924 cặp cột–episode, 668 có quan hệ cấu trúc khả thi, 506 trong số đó không thể đổi patch. Còn 162 có thể đổi, gồm 105 có phép đổi bắt buộc đổi patch qua mọi mô hình, 57 chưa xác định. Chấm độc lập bằng tham số thật cho 142 thực sự đổi, không bỏ sót trên nhóm này. Đây là chẩn đoán sau lựa chọn, chưa dùng nhãn trong policy.

### 8. Không giả định sửa gốc đúng
Chỉ xóa hành động lỗi ở đầu rồi tính lại writer gốc môi trường. Nếu ghi đè bằng giá trị trước action thì sai đích ô gốc ở 202/300, giữ live sai 55/300. Nhận dạng được riêng đích gốc 278/300, commit cả kế hoạch 231, trong đó có 35/55 ca cần ghi gốc. Che giá trị trước action và chỉ biết nó khác giá trị lỗi, gốc còn xác định được ở 222, full patch còn 147/300. Không sửa một phần khi phần còn lại không rõ. Đây là giả lập, không chứng minh quyền ghi cluster.

### 9. Thất bại và refinement
Drift đổi phân hoạch writer cuối, giữ tập cha. Lớp chuyển giao có 19/164 xác nhận sai. Cho phép một writer bất kỳ có bảng tùy ý trên scope học được, giữ nguyên các writer còn lại và dùng hợp các miền trước DRD. Giảm còn 0/162 sai, 40/136 ca có thiệt hại được phục hồi đúng so 17 của scope. Trong 85 ca lớp cũ mâu thuẫn hoặc rỗng, hợp miền vẫn chứng nhận 59. Với môi trường ổn định, số chứng nhận giảm còn 122. Không thể dùng kiểm tra consistency đơn thuần vì một số trường hợp drift vẫn khớp factual. Khi thay đổi bộ nhớ ẩn phá đích cuối nhưng không đổi dữ liệu quan sát thì lớp gốc sai 231/231 và hợp miền sai 122/122. Không bảo đảm khi thiếu biến hoặc cơ chế thật ngoài miền.

### 10. Transfer
Đã kiểm lại 91 file upstream snapshot, loader RollbackTool, contract test và 9 fixture Kubernetes offline. Docker socket bị từ chối, thiếu kind, kubectl không có context, shell không phân giải github.com. Không có episode thật. Bước kiểm chứng là đối chiếu trường có thể thu từ GET/watch với các cột cần cho chứng nhận ở controller thực, đặc biệt version, lag, nhóm môi trường cùng cơ chế và phân biệt root overwrite hợp lệ. Không cho agent receipt ẩn.

# Codex #0014 — Khi nào được phép liên kết giả thuyết của nhiều writer?

## 1. Executive summary

**Xác nhận có điều kiện, chỉ trên simulator.** Khi một cụm writer cùng quay lại cơ chế đã gặp, giữ mối liên hệ giữa chúng tăng 8,33 điểm phần trăm chứng nhận đúng so với phối hợp độc lập. **Thăm dò.** Dùng cùng giả định trong triển khai xen kẽ gây 46 chứng nhận sai. **Chưa kiểm chứng.** Chưa biết có thể thu đủ bằng chứng để áp dụng trong STRATUS. Chưa đạt điều kiện trả tiền API.

## 2. Current architecture

C16 Robust giữ một kế hoạch chung cho các thế giới tương thích. Nhánh thực nghiệm này xét patch tĩnh sau một lượt writer, deadline không cho dựa vào tự hội tụ. Vì vậy xác định hành động tương đương xác định đích. Không xem đây là minh chứng lợi thế action identifiability so với state identifiability. Exact DRD giữ nguyên mã từ ident12. [DRD của Javdani và cộng sự](https://proceedings.mlr.press/v33/javdani14.html) là nền tảng xác định vùng quyết định. DP hữu hạn trong dự án tối ưu xác suất chứng nhận rồi giảm số đọc kỳ vọng theo trọng số nội bộ.

## 3. Root-cause analysis

Đọc lại fresh.jsonl, generate.py, learn.py và dựng lại dữ liệu cục bộ bằng diagnostic.py. Trong 300 ca drift #0013, trục phụ thuộc giữ nguyên nhưng đẳng thức giữa đầu vào của writer cuối thay đổi. 85 ca bác bỏ toàn bộ kho cuối chỉ bằng ba hàng, 51 ca còn khớp nhưng từ chối, 145 chứng nhận đúng, 19 sai một ô. 8/19 patch rỗng, 7 ghi một ô, 1 ghi hai, 3 ghi ba. Ba ca ban đầu đúng bị làm sai. Có thể kiểm tra mọi writer mà không biết vị trí drift. Khớp lịch sử không bảo đảm đẳng thức trên nhánh phản thực.

Hidden #0013 đổi duy nhất ô đích cuối mà giữ nguyên toàn bộ đáp án có thể hỏi. Cả 231 chứng nhận sai do thiết kế cặp không phân biệt được. Với hai thế giới cùng transcript cho mọi chính sách hỏi và tập patch đúng rời nhau, mọi quyết định chắc chắn đúng phải từ chối. Tăng chiều lịch sử chỉ hữu ích nếu trạng thái ẩn để lại dấu vết, chẳng hạn cửa sổ recommendation có thể dựng lại từ đầu. Probe chỉ hữu ích nếu tách được cặp còn xung đột và có quyền thử an toàn. Không có dấu vết như vậy trong test này.

Trên normal, 186/300 ca có đúng một cấu trúc mỗi writer. All so với first thắng 5, hòa 294, thua 1 về trạng thái cuối, ghi 102 so với 101. 246 lên 250 ca đúng không tách nhân quả chi phí. Tác dụng lớn hơn là tránh 4 chứng nhận sai. Không dùng nhóm này để khóa tiêu chí mới.

## 4. Proposed methodological improvement

Học từ hai cửa sổ không có nhãn họ, mỗi cửa sổ 100 hàng mỗi writer. Định danh writer và biên thời gian vẫn biết trước. Tìm mọi tập cột nhỏ nhất giải thích đầu ra trong một cửa sổ. Học quan hệ bằng nhau từ phản hồi quan sát. Chỉ chuyển quan hệ này sang môi trường đích, học lại giá trị từng lớp. Nếu cùng lớp ở nguồn nhưng bị tách ở đích, giả định thất bại. Hàm signature không khóa hai trục hay ba lớp, khóa miền đáp án đích ba giá trị trong conditional. Kiểm thử ba trục bốn lớp chỉ ở tầng học.

Giả thuyết là đồng bộ phiên bản loại được tổ hợp giả tạo làm đổi patch. DEV affine 40 ca mỗi chế độ. Recur joint 33 đúng so với independent 26. Mixed joint sai 6/26 chứng nhận. Vì thế sửa trực tiếp bằng cách chỉ buộc đồng phiên bản trong nhóm có bằng chứng. Nếu chỉ biết mỗi writer thuộc thư viện thì dùng nhóm đơn. Nếu không xác thực được phạm vi hoặc trạng thái, adapter từ chối. Nhãn nhóm trong test là đặc quyền, chưa học từ Kubernetes. Không giả sử biết tên phiên bản đang hoạt động.

## 5. Mathematical formulation and algorithm

Với log L của writer j trong cửa sổ e, tìm S nhỏ nhất sao cho mọi cặp khác đầu ra khác ít nhất một cột thuộc S. Đặt π trên khóa x_S bằng nhãn phản hồi đã quan sát, mỗi khóa khuyết một lớp riêng. Ở đích y_j = θ_j(π_{j,e}(x_S)), θ chưa biết, có thể nhiều lớp chung đáp án. Với phân nhóm P, miền khả thi là hợp trên mọi ánh xạ z từ nhóm sang cửa sổ của tích các giả thuyết j thuộc cửa sổ z(P(j)) khớp dữ liệu hiện tại. Hai nhóm khác nhau vẫn có thể chọn cùng cửa sổ.

~~~text
fit every epoch and writer independently
for every assignment of epochs to attested blocks
    filter each writer by current logged responses
    replay jointly with a single assignment per context for target and queries
    accumulate (target, answers) and multiplicities
Exact DRD reads at most b indexed labels
execute only a common authorized patch within cap, else abstain
~~~

Nếu thế giới thật thuộc miền và replay đúng, mỗi câu trả lời giữ lại nó, nên patch chung đúng. Sai mô hình vẫn vô hại nếu thế giới thêm vào chấp nhận cùng patch. Phản ví dụ quyết định là một thế giới khớp transcript nhưng bác bỏ patch. DRD chỉ cần tách các thế giới không chung hành động. Nếu tất cả hoán vị trễ được phép, không thể dùng metadata để suy ra hội tụ. Miền rỗng phải từ chối. Các nhánh trùng được cộng trọng số, không diễn giải thành xác suất đã hiệu chuẩn.

Chi phí học xấu nhất O(E J 2^d n d), E cửa sổ, J writer, d cột, n hàng. Có E^|P| gán, mỗi gán tối đa tích số cấu trúc từng writer nhân 3^(J+Q) cho Q đáp án truy vấn và đường đích. Bộ nhớ bảng tỷ lệ số chữ ký phân biệt nhân độ dài chữ ký, thêm cache DP. Với M chữ ký, b lượt đọc, tối đa tổng (3Q)^i với i từ 0 tới b trạng thái cây trước memoization, mỗi trạng thái quét vùng và bitset chia nhánh. Không có bằng chứng mở rộng tốt cho nhiều nhóm độc lập.

## 6. Architecture comparison

~~~mermaid
flowchart LR
 H[Attributed history] --> O[Single epoch #0013]
 H --> E[Epoch response equivalences]
 E --> I[Independent product]
 E --> B[Union of products by evidenced groups]
 O --> R[Joint replay and query responses]
 I --> R
 B --> R
 R --> D[Exact DRD]
 D --> A[Common patch or abstain]
~~~

Giữ backbone, ActionStack, replay, ngân sách và solver. Thay ràng buộc cấu trúc trước replay. Không thêm prompt. Không còn cần nhãn họ cho từng log nhưng cần các cửa sổ ổn định. Nhánh độc lập và joint có cùng dữ liệu gốc. Block dùng thêm chứng cứ đồng phiên bản, independent có thể bỏ qua nó. Không quy phần tăng từ thông tin này cho solver.

## 7. Experimental results

[Protocol](codex_recovery/transfer14/protocol.md), [raw](codex_recovery/transfer14/held.jsonl), [bảng](codex_recovery/transfer14/held.txt). DEV tuyến tính modulo 3. Xác nhận 60 thư viện mới phi affine, 4 episode mỗi thư viện mỗi chế độ. Thư viện phục vụ học tại chỗ, chưa phải tổng quát sang cơ chế chưa thấy. Cùng 9 hàng hiện tại, 5 chỉ mục hỏi, b=2, cap=3. Đọc chỉ tính nhãn bổ sung, ghi tính ô đổi. Lỗi chứng nhận có mẫu số là số chứng nhận. Hại là đổi sai ít nhất một ô vốn đúng. Cột cuối đúng kể cả từ chối tình cờ đúng.

|Chế độ / biểu diễn|Chứng nhận|Sai|Hại|Sửa ca hỏng|Đọc / ghi|Đúng cuối /240|
|---|---:|---:|---:|---:|---:|---:|
|Mới nhất / #0013|194|0|0|80/117|49 / 95|203|
|Mới nhất / joint|188|0|0|76/117|81 / 90|199|
|Quay lại / chỉ trục|50|0|0|10/105|49 / 10|145|
|Quay lại / first hoặc #0013 mới nhất|51|27|13|1/105|13 / 18|127|
|Quay lại / #0013 gộp|0|0|0|0/105|0 / 0|135|
|Quay lại / độc lập|175|0|0|62/105|105 / 75|197|
|Quay lại / joint|195|0|0|71/105|81 / 85|206|
|Quay lại / oracle đích|240|0|0|105/105|0 / 128|240|
|Xen kẽ / joint|160|46|15|29/106|74 / 59|151|
|Xen kẽ / độc lập|171|0|0|67/106|105 / 81|201|
|Xen kẽ / block có nhãn|179|0|0|69/106|100 / 84|203|
|Hoàn toàn mới / joint|93|45|17|5/105|40 / 31|128|
|Hidden / joint|188|188|10|0/231|81 / 90|1|

Chỉ tiêu chính đạt trên recur, chênh chứng nhận đúng joint trừ độc lập là +8,33 điểm, bootstrap cặp 5.000 lần theo 60 thư viện, KTC 95% [+5,00, +12,08], thắng/hòa/thua 20/220/0. Chênh đúng cuối +9/240 là chỉ tiêu khác. Không kết luận rủi ro bằng 0. Fit gộp các nhánh 0,625 ms/thư viện, biên dịch cộng giải recur joint 0,072 ms/ca so với 0,115 ms độc lập. RSS đỉnh tiến trình khoảng 31,3 MB, không tách từng nhánh.

## 8. Ablation study

Recur, số chứng nhận đúng và chi phí đọc/ghi. Không hỏi, joint 143 (0/47), độc lập 103 (0/33). Cap một ô, joint 182 (79/58), độc lập 163 (103/50). Joint cap một đạt 193 đúng cuối, thấp hơn 197 của độc lập cap ba dù hơn về chứng nhận. Đường chi phí cho thấy trội về chứng nhận tại một điểm, không trội trên mọi mục tiêu. Các đường dùng trần trước khi giải. Trên 360 cửa sổ-writer, phân hoạch học bằng signature và infer #0013 tương đương hoàn toàn. Ghép #0013 theo cùng nhóm tái tạo biểu diễn trên panel này. Không có cải thiện riêng đã chứng minh cho bộ học khóa.

## 9. Generalization and robustness

**Thăm dò**, [bridge](codex_recovery/transfer14/bridge.txt) dùng lại 240 ca recur với root X bị ghi sai, ABC tồn lưu, D đổi độc lập trong 120 ca. Nạp source gốc qua stub, chặn apply rồi mô phỏng ghi toàn bộ data theo payload. Cùng tối đa một giao dịch, bốn ô thay đổi, hai nhãn. Mọi ca hỏng X. Đúng cuối / giữ D / ca gây hại / ô ghi lần lượt là original và checked 8/0/227/850, root wait và three-way 135/120/0/240, version 0/120/0/0, joint 195/120/0/280. Joint thực hiện 195 giao dịch, 81 đọc bổ sung, từ chối 45. Không vi phạm miền XABC. Version từ chối do revision luôn đổi, không có lỗi exit trong panel. So sánh chỉ có nghĩa với ngữ nghĩa ghi giả lập và lịch sử được cung cấp, không đại diện server-side apply.

[Stress vận hành](codex_recovery/transfer14/workload.txt) độc lập, 500 lịch cho mỗi n=2,8,24, mỗi lịch 10n tick, worker chọn ngẫu nhiên, follower nhớ một bước, đỉnh không thể đảo, thiếu quan sát, từ chối quyền, cập nhật ngoài. Cột là đúng cuối, giữ cập nhật, đỉnh sai, root đúng nhưng follower sai, ô ghi, tổng khoảng cách Hamming. n=8 root wait 59/500, strict 0/500 vì không xác thực được thư viện, oracle chép đích tại thời điểm sửa dưới ràng buộc 211/500, không phải tối ưu động. Đây là stress lấy cảm hứng vận hành, chưa có workload hiệu chỉnh từ trace thật. Không đo suy luận DRD với 24 writer. Không có invariant nghiệp vụ được xác nhận.

## 10. Remaining limitations

Kiểm toán độc lập về cách tính, cùng người thực hiện. check.py đối chiếu 300 bài nhỏ bằng liệt kê chính sách, audit14.py kiểm 1.200 episode bằng miền tham số tương thích, 720 ca support, 240 cặp ẩn. Kiểm tương thích không chứng minh duy nhất ground truth. Solver chỉ nhận belief, live và callback, oracle tách khỏi learner. Block nhận nhãn từ generator. Đã thử stale RV và quyền ghi rỗng, chưa có mutation suite đầy đủ. Kết quả cũ không đổi. Chi phí thu thập 600 hàng, attribution, thay đổi ngữ nghĩa trong cửa sổ và ngẫu nhiên nội tại chưa giải quyết. Không gán lợi thế chung khi môi trường ổn định hoặc hoàn toàn mới.

## 11. STRATUS integration readiness

|Thông tin simulator|Nguồn thực và phần còn thiếu|
|---|---|
|Writer ID, đồng phiên bản|Audit principal, ownerReferences, managedFields, deployment digest và log reconcile là ứng viên. Không chứng minh ai đọc gì hay cùng luật. Nhãn block hiện đặc quyền.|
|Thứ tự, ranh giới cửa sổ|ActionStack chỉ ghi hành động agent. Cần join audit, watch, UID/RV và epoch triển khai. Không mặc định có tổng thứ tự giữa tài nguyên.|
|Cột phụ thuộc, root|Schema, diff, snapshot trước/sau hành động, metric và trace. Hiện tập cột ứng viên đầy đủ và giá trị trước lỗi được cung cấp.|
|Họ và nhóm lịch sử|Thư viện và hai cửa sổ đồng bộ là giả định. Cần chứng thực cấu hình, rollout và tính ổn định trong cửa sổ.|
|Lag, trạng thái ẩn|Lịch sử telemetry có thể thiếu. Cột lag trong panel chính chỉ là biến ngẫu nhiên. Bộ nhớ controller có thể không xuất ra ngoài.|
|Trường ghi được, tác dụng tồn lưu|RBAC, admission dry-run, UID/RV, kiểm tra readback. Cần quyền từng trường và định nghĩa tác dụng không đảo được.|
|Hội tụ|generation, observedGeneration, ready, tỷ lệ replica, event và deadline. Không chứng minh hội tụ tương lai.|
|Chuyển trạng thái, câu trả lời, đích|Hàng đầy đủ và nhãn truy vấn đúng là đặc quyền nếu thiếu trace. Đích chỉ cho scorer và oracle, cần paired replay cô lập, không có trong production.|

Đã đọc lại RollbackTool, đường tạo rollback, agent wrappers và usage stats bản lưu. Kiểm 91 checksum. [AIOpsLab](https://github.com/microsoft/AIOpsLab/blob/main/aiopslab/generators/fault/inject_virtual.py) scale 0/1, [Deployment](https://github.com/kubernetes/kubernetes/blob/master/pkg/controller/deployment/sync.go) đồng bộ ReplicaSet, [HPA](https://github.com/kubernetes/kubernetes/blob/master/pkg/controller/podautoscaler/horizontal.go) lưu recommendation và sự kiện. [ITBench](https://github.com/itbench-hub/ITBench/blob/main/scenarios/sre/docs/faults.md) có lỗi HPA và scale về 0, không tải được YAML tác vụ, chỉ kiểm mô tả và wrapper. Không coi lỗi inject là bằng chứng về tần suất. Docker socket bị từ chối, thiếu kind, kubectl chưa có context, DNS GitHub lỗi trong shell, Ollama loopback chưa hoạt động. Chưa chạy STRATUS end-to-end.

## 12. API pilot readiness

**Chưa đạt.** [Runbook](codex_recovery/transfer14/pilot.md) và [cấu hình tắt](codex_recovery/transfer14/pilot.json). [OpenAI GPT-4o](https://developers.openai.com/api/docs/models/gpt-4o) tại lúc tra cứu hiển thị 2,50 USD đầu vào và 10 USD đầu ra mỗi triệu token văn bản. Không tính chiết khấu cache. Scripted dùng 0 token LLM, chưa có usage agent thật. Kịch bản trần 4 lượt, mỗi lượt 6.000 vào, 800 ra, tối đa 0,092 USD/episode. 5/10/20 USD chứa 54/108/217 episode ở trần hoặc 27/54/108 cặp. Chỉ là dự toán, chưa có gateway ép trần. Không chi tiền. Phải định giá lại trước khi chạy.

## 13. Core Methodological Contribution

Miền quyết định thay đổi khi thay tích độc lập bằng hợp các tích có ràng buộc phiên bản. Kế thừa DRD và joint propagation. Giá trị khoa học hiện tại là xác định khi nào ràng buộc này loại được phản ví dụ giả và khi nào nó loại nhầm thế giới thật. Chưa chứng minh tính mới của phép phân rã, chưa có bộ học tự chứng thực phiên bản, chưa vượt STRATUS thật.

## 14. Next research iteration

Dừng mở rộng simulator. Ưu tiên smoke trên kind riêng, xác minh giả định dùng cho từng quyết định từ trace, đối chiếu checked và three-way. Nếu chưa xác định được nhóm nhưng có chứng cứ bao phủ thì giữ tích độc lập. Nếu chưa chứng thực được phạm vi thì từ chối. Chỉ cân nhắc API sau năm cổng thực tế trong runbook.
