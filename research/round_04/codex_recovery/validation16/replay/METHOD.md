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
