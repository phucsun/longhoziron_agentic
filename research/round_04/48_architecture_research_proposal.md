> **Đã đóng 27/12/2026.** Tài liệu phương pháp chính từ nay là [METHOD.md](METHOD.md). Các điểm sau trong bản này đã bị sửa hoặc bác (Codex 95 và phép kiểm mới):
> - Các số "nhất trí" ở mục 1 là ước lượng từ 200 mẫu. Kiểm toàn tập: đúng họ 98,9%, họ rộng 97,2%. Số ca mơ hồ là cận dưới.
> - Bảng 1.2 là chênh lệch ròng, không phải phân rã nguyên nhân. "Chỉ đổi lớp" là sai: còn đổi cả suy luận, prior và luật quyết định.
> - "76% không thể xác định" bị rút: đó chỉ là hiệu năng của phép tra bảng.
> - Mục 8: hai kết quả nổi bật của C đến từ việc trì hoãn toàn bộ. Khi cấm chừa hết, lợi thế nhỏ hơn (`supporting/stratus/arch/abc_tungphan.txt`).
> - T3 quá mạnh (có phản chứng); T6 chỉ nói không nhận dạng chính xác được *nói chung*.
> - Nguyên nhân chính bị bỏ sót: vết hiện tại không được đưa lại cho LLM. Xem METHOD.md mục 2.

# Architecture Research Proposal · Phục hồi sau lỗi agent: đánh giá lại kiến trúc

Ngày 27/12/2026. Bản trước (17 mục, EXEC-26): `supporting/48_ban_truoc_L95.md`.

**Khuyến nghị: REFORMULATE.**

- **Giả thuyết "thông tin phục hồi đã bị mất trước khi lỗi được phát hiện" không giải thích được thất bại vừa qua.** Cùng nhật ký đó, nếu biết đúng dạng luật, suy luận tối ưu gỡ 99,5% hư hại. Phương pháp của ta gỡ 45,7%.
- **Nút thắt là không gian giả thuyết.** Nó thiếu dạng luật thật và lại thừa những dạng không cần thiết.
- **Hành động làm mất thông tin là hiện tượng có thật**, chứng minh được bằng ví dụ nhỏ. Nhưng nó hiếm trong môi trường của ta, nên môi trường này không thể phân xử kiến trúc nhận biết phục hồi (C).
- **Chưa có đóng góp phương pháp mới được xác lập.**

## 1. Root-cause analysis of previous failures

### 1.1 Đo trần: thuật toán hay thông tin?

Tôi dựng bộ suy luận chính xác cho bốn mức giả định, chạy trên cùng 240 ca EXEC-26, chỉ dùng nhật ký. Ba mức có dấu † dùng **thông tin đặc quyền** về dạng luật. Chúng là thước đo, không phải phương pháp.

| Giả định về bên ghi | Hư hại gỡ được | Ca khôi phục đúng hoàn toàn |
|---|---|---|
| Hàm bất kỳ (chỉ tra lại đầu vào đã thấy) | 23,8% [21,3; 27,0] | 17/240 |
| Phương pháp EXEC-26 đã khoá | 45,7% [33,8; 56,9] | chưa tính |
| Một chương trình LLM, không kiểm bất định | 57,0% [42,9; 72,6] | chưa tính |
| † Họ luật nới rộng, chỉ sửa ô mọi cơ chế nhất trí | 98,6% [98,2; 99,0] | 220/240 |
| † Đúng họ luật, chỉ sửa ô nhất trí | 99,4% [99,2; 99,7] | 230/240 |
| † Đúng họ luật, tối ưu Bayes | 99,5% [99,1; 99,8] | 233/240 |

"Họ nới rộng" gồm mọi tổ hợp và thứ tự của ba điều kiện từ chối, ngưỡng, mức giảm và phí tự do trên khoảng rộng, và nhập hàng có thể cùng lúc có tối thiểu, trần và chặn giá. Từ vựng điều kiện vẫn do người biết đáp án chọn.

Hai bộ khác cho cùng kết quả với đúng họ luật: EXEC-15 đạt 99,7%, EXEC-23 đạt 99,5%.

### 1.2 Dư địa nằm ở đâu?

Phương pháp EXEC-26 còn để lại 1.561 trên 2.874 ô hư hại:

| Phần | Số ô | Tỉ lệ phần còn lại |
|---|---|---|
| Lấy lại được từ cùng nhật ký, nếu có không gian giả thuyết đúng từ vựng | 1.521 | 97,4% |
| Thêm nhờ thu hẹp về đúng họ và đoán theo xác suất | 25 | 1,6% |
| Tối ưu Bayes vẫn sai | 15 | 1,0% |

**Tỉ lệ này phụ thuộc giả định.** Nếu không giả định gì về bên ghi, 76% hư hại không thể xác định từ nhật ký. Vì vậy "thông tin có đủ không" không phải tính chất của riêng nhật ký, mà của *nhật ký cộng với giả định*. Con số 1% cũng không chuyển sang môi trường khác được.

### 1.3 Phân loại theo tám nguồn

| Nguồn | Bằng chứng | Mức ảnh hưởng ở EXEC-9 đến 26 |
|---|---|---|
| Năng lực model | EXEC-11: LLM viết sai phụ thuộc, ngưỡng, làm tròn. Chưa có phép tách riêng | Chưa định lượng |
| Lỗi cài đặt | Loại mất luật thật, bỏ trường chuỗi, sót dòng đọc, sai ký hiệu trong script chẩn đoán. Đã sửa | Đổi số lớn (51,9 so với 40,8), không đổi kết luận về trần |
| **Lớp giả thuyết thiếu** | Trần tăng từ 45,7 lên 98,6 khi chỉ đổi lớp | **Chính** |
| Thiếu quan sát | Bộ chỉ có lịch sử, không có vết hiện tại: tối ưu Bayes 78,4% | Có, nhưng vết hiện tại bù gần hết |
| Phản thực không nhận dạng được | 15/240 ca EXEC-26, 32/240 EXEC-15, 40/240 EXEC-23 còn hơn một R(0) khả dĩ | Nhỏ |
| Luật quyết định | Chọn thời điểm bù: 0,1 điểm. Trội so với đa số: 0,6 điểm | Rất nhỏ |
| Kiến trúc thực thi | Có nhân chứng hành động che nhánh luật (hạt 1106) | Có thật, hiếm ở đây |
| Môi trường đánh giá | Một họ luật tự viết, cả ba ghi sai đứng liền nhau, bên ghi không đổi theo thời gian, không có hiệu ứng ra ngoài | **Lớn:** môi trường không thể cho thấy lợi ích của C |

**Lỗi mà thuật toán tối ưu cũng không giải được:** các ca còn hơn một R(0) khả dĩ. Codex độc lập tìm ít nhất 12/240 ca như vậy trên EXEC-15 bằng cách đổi từng tham số; phép tính đầy đủ cho 32.

**Bằng chứng cho phía đối lập:** Codex dựng một ca có hai cơ chế sinh nhật ký giống hệt nhau, nhưng đơn R39 phải là 235 hoặc 210. Một truy vấn *sau* lỗi phân biệt được chúng. Vậy cả khi mất thông tin, kiến trúc B có thể đủ.

### 1.4 Đính chính kết luận EXEC-26

Bản trước nói có đánh đổi giữa "gần đích hơn" và "trạng thái chắc chắn tồn tại". Đánh đổi đó có thật *trong lớp giả thuyết đang dùng*. Với lớp đúng từ vựng, chỉ sửa ô nhất trí đã đạt 98,6%, nên **không được coi nó là giới hạn nền tảng**.

## 2. Fundamental architectural limitations

1. **Không gian giả thuyết bị đóng quá sớm.** LLM viết một chương trình từ một vết, rồi mọi bước sau chỉ được đổi ngưỡng và thêm một ngoại lệ tuỳ ý. Dạng luật không có trong chương trình đầu thì không bao giờ được xét. Trong khi đó ngoại lệ tuỳ ý tạo ra bất định giả.
2. **Không có đường phản hồi từ bất định về nơi sinh giả thuyết.** Khi suy luận nói "chưa biết", kiến trúc từ chối, thay vì hỏi "thiếu dạng luật hay thiếu quan sát".
3. **Quyền tác động chỉ được xét sau lỗi.** Đây là giới hạn bạn nêu. Nó có thật về nguyên lý khi thông tin dễ hỏng, nhưng chưa có bằng chứng thực tế về tần suất.

## 3. Comparison of competing architectures

| | A. Thụ động | B. Tương tác sau lỗi | C. Nhận biết phục hồi khi thực thi |
|---|---|---|---|
| Được chọn gì | Cách khôi phục | Truy vấn và khôi phục | Kế hoạch, truy vấn và khôi phục |
| Tối ưu khi | Nhật ký cộng giả định đã đủ | Truy vấn sau lỗi được và đủ rẻ | Thông tin hoặc quyền tác động dễ hỏng, và lỗi không quá hiếm |
| Trả giá khi không có lỗi | Không | Không | Có |
| Hỏng khi | Nhiều phản thực cùng khớp | Đầu vào không tái tạo được | Không biết trước cái gì sẽ cần |

Tập chính sách lồng nhau, nên C tối ưu không bao giờ kém B, và B không kém A. Điều đó hiển nhiên và không phải bằng chứng cho C. Câu hỏi có nghĩa là khoảng cách có dương **sau khi trừ chi phí** hay không.

## 4. Detailed analysis of closest existing methods

| Công trình | Cơ chế quyết định | Giả định | Phần đã giải | Hạn chế với bài toán này |
|---|---|---|---|---|
| [Safe Exploration in MDPs](https://arxiv.org/abs/1205.4810) (Moldovan và Abbeel) | Chỉ xét chính sách mà từ mọi thời điểm dừng vẫn quay về được trạng thái nhà với xác suất ≥ δ, tính trên niềm tin về động lực | Biết trạng thái nhà; có niềm tin về mô hình | **Gần C nhất:** bảo toàn khả năng quay về khi chưa biết động lực. Bài toán là NP-khó | Đích là một trạng thái đã biết. Ở đây đích phụ thuộc cơ chế chưa biết |
| [Reversibility-Aware RL](https://arxiv.org/abs/2106.04480) (NeurIPS 2021) | Học thứ tự thời gian để ước lượng hành động có đảo được không, rồi phạt hoặc loại | Đảo được nghĩa là quay lại đúng trạng thái cũ | Ước lượng không cần mô hình | Đảo được trạng thái khác với biết phải khôi phục về đâu |
| [Relative reachability](https://arxiv.org/abs/1806.01186), [AUP](https://arxiv.org/abs/1902.09725) | Phạt khi khả năng tới các trạng thái, hoặc đạt mục tiêu phụ, giảm so với đường nền "không làm gì" | Tính được khả năng tới | Có sẵn đường nền phản thực | Đo khả năng *tới*, không đo khả năng *biết* |
| [Leave no Trace](https://arxiv.org/abs/1711.06782) | Học chính sách đặt lại; dừng sớm khi giá trị đặt lại thấp | Có trạng thái đặt lại | Ước lượng khả năng phục hồi trước khi làm | Cần nhiều lần thử; đích cố định |
| [Evidence-Guided Recovery](https://arxiv.org/abs/2610.41453) (preprint 2026) | Giữ mọi trạng thái còn khớp; chọn hỏi, chờ, thử lại hay bù | **Mô hình chuyển cho trước** | **Gần B nhất** cho agent dùng công cụ | Bất định về kết quả gọi, không phải về luật của bên khác; không tối ưu bước trước lỗi |
| [Decision Region Determination](https://arxiv.org/abs/1402.5886) | Hỏi tới khi mọi giả thuyết còn lại cùng một vùng quyết định | Bảng kết quả phép thử | Chọn phép thử theo quyết định | Phép thử không làm thay đổi thế giới |
| [Strong planning](https://doi.org/10.1016/j.artint.2006.01.004), POMDP thích nghi Bayes | Lập kế hoạch trên trạng thái niềm tin | Mô hình hoặc prior | Bao cả A, B, C về hình thức | Chi phí tính toán |
| [GoEx](https://arxiv.org/abs/2404.06921) | Hoàn tác, hoặc giới hạn phạm vi hư hại | Có lệnh hoàn tác | Giới hạn trước khi chạy | Không có mô hình bất định |
| [DART](https://arxiv.org/abs/2605.23311), STRATUS | Lùi về checkpoint hợp lệ | Phụ thuộc khai báo; ghi độc quyền | Lùi an toàn | Bên khác không chạy lại được |
| [Hypothesis Search](https://arxiv.org/abs/2309.05660) (ICLR 2024) | LLM sinh giả thuyết bằng lời, đổi thành chương trình, lọc theo ví dụ | Có ví dụ để kiểm | Mở rộng không gian giả thuyết bằng LLM | Chọn một chương trình đúng, không giữ tập và không nói khi nào chưa đủ |

**Nhận biết phục hồi khi thực thi đã được giải đến đâu?** Ý "trước khi làm, hãy giữ đường về" có từ 2012. Khoảng trống còn lại là: các bài này hỏi *có tới được đích không*, còn ở đây phải hỏi thêm *có biết đích không*. Khoảng trống này có thể được mã hoá vào POMDP, nên tự nó chưa phải đóng góp thuật toán.

Mức đọc: Safe Exploration, Reversibility-Aware RL, Evidence-Guided Recovery và Decision Region Determination: đọc định nghĩa và phần phương pháp. Relative reachability, Leave no Trace: định nghĩa chính. AUP, GoEx, Hypothesis Search: tóm tắt và trích đoạn. DART, STRATUS: vòng trước. Chưa đọc: AgentRewind, UndoBench, LIMBO, Atomix. Không kết luận "chưa ai làm".

## 5. Theoretical feasibility and impossibility conditions

**T1. Thông tin cần và đủ** (Codex 94). Với tập thế giới hữu hạn và yêu cầu chắc chắn: sau quan sát l, phục hồi được khi và chỉ khi có một chính sách phục hồi thành công ở *mọi* thế giới còn khớp với l. Không cần biết cơ chế, chỉ cần một chính sách chung.

**T2. Khi nào hỏi trước không bao giờ có lợi.** Nếu mọi điều hỏi được trước lỗi cũng hỏi được sau lỗi, cho cùng câu trả lời, giá không cao hơn, và việc chờ không gây thêm hại, thì hỏi sau không kém hỏi trước. *Lý do:* chính sách sau lỗi mô phỏng lại đúng chuỗi hỏi đó, nhưng chỉ trả giá khi có lỗi. Kiểm trên 1.089 môi trường thoả điều kiện: 0 ngoại lệ.

**T3. Khi nào C có lợi.** Cần ít nhất một trong ba: quan sát dễ hỏng; mất quyền tác động (hậu quả không đảo được); hỏi sau đắt hơn. Khi đó C có lợi nếu `p · (mất mát tránh được) > chi phí trả trước`, với p là xác suất lỗi.

**T4. Hai hành động cùng kết quả, khác khả năng phục hồi.** Bên khác chỉ chạy một lần và tính `y = f(x)`. Đặt x trước hoặc sau lần chạy đó đều hoàn thành nhiệm vụ. Đặt sau thì nhật ký có `f` tại giá trị cũ, đặt trước thì không bao giờ biết nữa. Có trường hợp trạng thái cuối giống hệt nhau.

**T5. Đảo được và biết đích là hai chuyện độc lập.** Ghi được mọi ô mà không biết ghi gì; hoặc biết rõ đích nhưng thư đã gửi.

**T6. Bất khả.** Không có giả định nào về động lực, không thể ước lượng trước khả năng phục hồi: hai môi trường giống hệt nhau trên mọi quan sát cũ vẫn có thể khác nhau ở đúng đầu vào sẽ cần.

T1–T6 đều chứng minh ngắn. T2 là lập luận quen thuộc về giá trị thông tin.

### Trả lời mười câu hỏi

| Câu | Trả lời |
|---|---|
| 1. Giữ được khả năng phục hồi bằng quyết định thực thi? | Có, khi có điều kiện T3 |
| 2. Hành động có thể phá thông tin cần thiết? | Có (T4). Hiếm trong dữ liệu của ta |
| 3. Cùng kết quả, khác khả năng phục hồi? | Khi hành động đổi đầu vào của một lần chạy không lặp lại được |
| 4. Ước lượng khi chưa biết động lực? | Chỉ tương đối với một lớp giả định (T6) |
| 5. Hỏi trước hơn hỏi sau khi nào? | T2, T3 |
| 6. C hơn phục hồi hậu kiểm mạnh, cùng tổng ngân sách? | Trong 44% môi trường ngẫu nhiên; chỉ 9% khi không có gì dễ hỏng và không có bất khả đảo |
| 7. Thông tin cần và đủ? | T1 |
| 8. Tách ba loại hành động? | Được, theo hai trục của T5: tới được đích, và biết đích |
| 9. Đánh đổi hiệu quả và khả năng phục hồi? | Không tất yếu: 42% môi trường thì A, B, C ngang nhau. Khi có, là chi phí trả ở mọi lần chạy |
| 10. Phần riêng của LLM agent và long-horizon? | Khoảng cách `lúc quyết định < cơ hội cuối để biết < lúc phát hiện lỗi`. Lý thuyết chưa cần LLM |

## 6. Independent proposals from Claude and Codex

Hai bên viết xong trước khi đọc nhau.

| | Claude (`supporting/claude_L94_doc_lap.md`) | Codex (`supporting/codex_raw/L94_answer.md`) |
|---|---|---|
| Ý | **Nợ thông tin dễ hỏng:** liệt kê những lần gọi bên ghi mà phản thực cần nhưng nhật ký sẽ không có; trừ phần đã xác định và phần hỏi lại được; trả trước cho phần còn lại nếu đáng | **Tập thế giới xung đột:** tìm nhóm thế giới nhỏ nhất không có cách phục hồi chung; truy ngược bước khiến chúng hết phân biệt được; đưa thành ràng buộc cho bộ lập kế hoạch |
| Mạnh | Rẻ, tính trước khi làm | Đúng và đủ trong miền hữu hạn |
| Về thất bại cũ | Nút thắt là lớp giả thuyết | Nhiều nguồn; B có thể đủ |
| Khuyến nghị | Hoãn C | GO nghiên cứu, HOLD kiến trúc C |

## 7. Counterexamples against each proposal

**Nợ thông tin dễ hỏng**
- Thử trên 4.000 môi trường: chi phí 0,225, *kém* cách tối ưu chỉ gồm "làm từng phần" (0,193) và cách tối ưu đầy đủ (0,185).
- Trường hợp chỉ hỏi được trước: nó trả 0,60 trong khi chừa lại vài đơn vị chỉ tốn 0,15. Nó tính từng truy vấn riêng, nên bỏ qua việc một hành động vừa cho thông tin vừa giảm hư hại.
- Ước lượng xác suất lỗi cao gấp 5 lần thì chi phí tăng từ 0,225 lên 0,266.

**Tập thế giới xung đột**
- Khi có bản sao chạy lại trung thực, B phá mọi xung đột sau lỗi và rẻ hơn.
- Ràng buộc chỉ cấm đúng kế hoạch vừa hỏng thì thành vét cạn.
- Decision Region Determination cộng strong planning tái tạo khá trực tiếp phần tổng quát.
- Yêu cầu "chắc chắn ở mọi thế giới" phụ thuộc hoàn toàn vào lớp giả thuyết. Mục 1 cho thấy đó đúng là chỗ yếu nhất.

## 8. Experimental evidence and oracle analysis

### 8.1 Môi trường nhỏ giải chính xác

Ba đơn vị, một luật ẩn, tối đa ba truy vấn. Xác suất lỗi, giá, thiệt hại, tính tái tạo được và tính đảo được đều lấy ngẫu nhiên trên khoảng rộng. Chi phí gồm cả phần trả trước lỗi. Mọi kiến trúc dùng cùng prior đúng và cùng luật khôi phục.

| Tình huống (chi phí kỳ vọng) | A | B | C chỉ hỏi trước | C đầy đủ |
|---|---|---|---|---|
| Nhật ký đã đủ | 0 | 0 | 0 | 0 |
| Thiếu, hỏi được sau lỗi | 1,00 | 0,06 | 0,06 | 0,06 |
| Chỉ hỏi được trước | 1,00 | 1,00 | 0,60 | 0,15 |
| Bị che khuất nhưng luật dùng chung giữa các đơn vị | 0 | 0 | 0 | 0 |
| Hai cách làm cùng kết quả, một cách gần miễn phí | 1,00 | 1,00 | 1,00 | 0,003 |
| Thông tin đắt hơn lợi ích | 1,00 | 1,00 | 1,00 | 1,00 |
| Lỗi hiếm (0,5%) | 0,05 | 0,05 | 0,05 | 0,05 |
| Không đảo được | 1,00 | 1,00 | 1,00 | 0,77 |

| Trên 4.000 môi trường ngẫu nhiên | Tổng chi phí | Chi phí khi không có lỗi | Quan sát thêm | Ô sai còn lại khi có lỗi | Ô đúng bị phá khi có lỗi | Khôi phục trọn khi có lỗi |
|---|---|---|---|---|---|---|
| A | 0,652 | 0 | 0 | 0,99 | 0,20 | 43% |
| B | 0,454 | 0 | 0,04 | 0,67 | 0,09 | 54% |
| Luôn hỏi hết trước | 0,525 | 0,256 | 1,05 | 0,40 | 0,00 | 67% |
| Luôn chừa lại một đơn vị | 0,410 | 0,107 | 0,02 | 0,45 | 0,04 | 64% |
| C chỉ hỏi trước | 0,313 | 0,026 | 0,21 | 0,45 | 0,02 | 64% |
| C chỉ chừa lại, che thông tin | 0,307 | 0,024 | 0,03 | 0,44 | 0,06 | 69% |
| C chỉ chừa lại | 0,193 | 0,031 | 0,02 | 0,28 | 0,01 | 78% |
| C đầy đủ | 0,185 | 0,028 | 0,09 | 0,26 | 0,00 | 79% |

Mọi hàng dùng khôi phục Bayes, nên trạng thái không khớp cơ chế nào là 0%. Nhiệm vụ luôn hoàn thành khi không có lỗi; mô hình chưa có thất bại nhiệm vụ do chờ đợi.

**Lợi ích của C đến từ đâu?**

| Nhóm môi trường | Chi phí B | Chi phí C | C hơn B quá 1% |
|---|---|---|---|
| Không có gì dễ hỏng, mọi thứ đảo được | 0,010 | 0,006 | 9% số môi trường |
| Có thông tin dễ hỏng, đảo được | 0,490 | 0,042 | 53% |
| Không dễ hỏng, có bất khả đảo | 0,539 | 0,352 | 53% |
| Cả hai | 0,867 | 0,354 | 66% |

- Hơn nửa lợi ích của "chừa lại" (0,147 trên 0,261) còn nguyên khi *che* thông tin thu được. Đó chỉ là giảm phạm vi hư hại, tức triển khai từng phần quen thuộc.
- C đầy đủ chỉ hơn "chừa lại" tối ưu 0,008. Đối thủ đơn giản này rất mạnh.
- Các tỉ lệ phụ thuộc phân phối tham số tôi chọn. Chúng cho biết *điều kiện*, không cho biết tần suất ngoài đời.

Bản thử đầu cho phép phát hiện lỗi khi chưa làm gì, có lợi sai cho C. Tôi đã sửa trước khi chạy 4.000 môi trường và giữ bản lỗi.

### 8.2 Vì sao luật đa số thắng ở EXEC-26?

Xét 153 nhóm mà các cơ chế mẫu không nhất trí:

| Cách chọn | Đúng cả nhóm |
|---|---|
| Bốc đều trên các *kết quả khác nhau* | 33,1% |
| Sớm nhất | 41,2% |
| Chương trình LLM gốc | 88,9% |
| Luật trội | 89,5% |
| Luật đa số | 95,4% |

- **Đa số khai thác prior của bộ sinh giả thuyết.** Trung bình 191 mẫu chỉ cho 4,6 kết quả khác nhau, và kết quả đông nhất chiếm 90% số phiếu. Bỏ trọng số phiếu thì độ đúng rơi còn 33%.
- **Prior đó phần lớn đến từ chương trình LLM.** Đa số trùng nó ở 88% số nhóm.
- **Các mẫu không độc lập.** Chúng là biến thể quanh một chương trình, nên 191 phiếu không phải 191 bằng chứng.
- **Không do thứ tự hay do nhân chứng:** chỉ dùng nhân chứng hoặc chỉ dùng 120 mẫu ngẫu nhiên đều cho 96,1%. Khi hoán vị thứ tự, hiệu số ở H4 không đổi.
- **Luật trội thua vì bỏ qua xác suất.** Một cơ chế hiếm trong mẫu đủ quyền phủ quyết. Có 10 nhóm đa số đúng mà trội sai, chỉ 1 nhóm ngược lại.
- **Không loại được khả năng** đa số chỉ mạnh vì họ luật của môi trường gần với luật mà LLM hay viết.

Năm khái niệm cần tách khi đọc bảng: đúng giá trị (đa số 95,4% số nhóm); thoả bất biến (đa số vi phạm 2/240 ca, trội 6/240); khớp phản thực R(0) (tỉ lệ gỡ 46,3 và 45,7%); cùng tồn tại (83/240 trạng thái của bản trội không khớp một thời điểm bù chung); và hoàn thành nhiệm vụ sau phục hồi (**chưa đo**).

### 8.3 Hoàn tất H2 với đúng 120 mẫu

| Tiêu chí | Mã đã khoá | Đúng 120 mẫu |
|---|---|---|
| H1 | +9,2 [3,8; 14,9], đạt | +10,2 [4,2; 16,3], đạt |
| **H2** | +0,10 [0,00; 0,26], đạt | **+0,10 [0,00; 0,26], đạt** |
| H3 | −0,9 [−1,9; −0,1], đạt, không vững khi hoán vị | −0,6 [−1,4; −0,1], đạt |
| H4 | −0,6 [−1,0; −0,2], không đạt | −0,6 [−0,9; −0,3], không đạt |
| H5 | +0,10 [0,00; 0,27], đạt | Như cũ, không dùng mẫu |
| H6 | 6/240 vi phạm, không đạt | 5/240, không đạt |

Quyết định cũ giữ nguyên. Sai khác là do văn bản ghi "tối đa 120", còn mã thêm nhân chứng dựng có chủ đích trước 120 mẫu ngẫu nhiên.

## 9. Proposed architectural modification

**Chưa đề xuất kiến trúc cuối cùng.** Bằng chứng chỉ vào hai thay đổi, theo thứ tự ưu tiên.

**9.1 Mở không gian giả thuyết theo quyết định phục hồi.** Thay "LLM viết một chương trình, sau đó chỉnh ngưỡng" bằng vòng lặp:

```
F ← họ luật có tham số do LLM đề xuất từ nhật ký
lặp:
    V ← mọi cơ chế trong F khớp nhật ký (tính chính xác)
    nếu mọi cơ chế trong V nhất trí về nhóm cần sửa → sửa
    nếu không: tìm hai cơ chế cùng khớp nhưng khác quyết định
        khác nhau do dạng luật vô lý → thu hẹp F, có lý do kiểm được
        khác nhau do thiếu quan sát  → hỏi sau lỗi (B)
    nếu V rỗng → F thiếu dạng luật, mở rộng F
```

LLM giữ vai trò mà bộ suy luận chính xác không có: cung cấp *dạng* luật hợp lý. Đây là chỗ LLM có thể thiết yếu, nhưng **chưa có bằng chứng** là nó làm được. Trần 98,6% dùng từ vựng do người biết đáp án chọn.

**9.2 C chỉ là lựa chọn có điều kiện.** Chỉ xét khi có quan sát dễ hỏng hoặc hậu quả không đảo được. Đối thủ bắt buộc là triển khai từng phần.

## 10. Core methodological contribution

- **Học được gì:** đủ thông tin hay không là tính chất của nhật ký *cùng với* không gian giả thuyết. Ở đây, đổi không gian giả thuyết có giá trị gấp nhiều lần đổi luật quyết định.
- **Hạn chế kiến trúc:** không gian giả thuyết bị đóng từ chương trình đầu tiên, và bất định không được phản hồi về nơi sinh giả thuyết.
- **Cơ chế đã phát triển:** thước đo tách phần do thông tin và phần do giả thuyết; điều kiện để hỏi trước có lợi. Chưa có phương pháp mới.
- **Khác công trình gần nhất:** các bài về đảo được hỏi "có tới được đích không"; ở đây thêm "có biết đích không".
- **Khoa học hay engineering:** tiến bộ về chẩn đoán. Kết quả này cũng cho thấy nhiều vòng tối ưu luật quyết định trước đây đặt sai chỗ.

**Bỏ hết chi tiết cài đặt thì còn nguyên lý nào mới?** Hiện chưa có nguyên lý nào đủ để nhận là mới.

## 11. Novelty assessment

| Ý | Người có đủ kỹ thuật hiện có tái tạo được hiển nhiên không? |
|---|---|
| Luật trội, đa số, chọn thời điểm bù | Có |
| Hỏi trước hay hỏi sau (T2, T3) | Có, từ giá trị thông tin |
| C dưới dạng POMDP với đích phản thực | Có về hình thức; chi phí tính toán là câu hỏi mở |
| Tập thế giới xung đột | Phần tổng quát: có. Truy ngược và tái dùng ràng buộc khi luật ẩn lặp lại: chưa rõ |
| LLM đề xuất họ luật, suy luận chính xác phản hồi lại | Phần lớn có, từ tổng hợp chương trình và Hypothesis Search. Phản hồi *theo quyết định phục hồi* chưa rà đủ |

## 12. Remaining risks

- Trần 98,6–99,5% dùng họ luật có chứa đáp án. LLM có thể không đề xuất được họ đó, và mức tăng thật có thể nhỏ.
- Mọi số trên dữ liệu thực nghiệm đến từ một môi trường tự viết, luật tất định, không đổi theo thời gian.
- Lối 9.1 có thể chỉ là tổng hợp chương trình áp vào bài toán mới.
- Chưa biết giao diện thật có bao nhiêu quan sát dễ hỏng. Nếu rất ít, C không đáng làm.
- Môi trường nhỏ dùng prior đúng. Khi prior sai, lợi ích của C giảm; mới thử một phần.
- Chưa có vòng kín với agent.

## 13. Recommendation

| Đối tượng | Quyết định |
|---|---|
| Hướng tổng thể | **REFORMULATE** |
| Chọn thời điểm bù, luật trội, làm đóng góp chính | **REJECT** |
| Kiến trúc C | **HOLD** cho tới khi có bằng chứng về tần suất thực tế |
| Kiến trúc B | Giữ làm thành phần hỏi sau lỗi và làm đối chứng bắt buộc cho C |
| Mở không gian giả thuyết theo quyết định (9.1) | **REFINE** bằng một phép bác bỏ nhỏ |

**Hai phép phân xử tiếp theo, khoá tiêu chí trước khi chạy:**

1. **LLM có cung cấp được dạng luật không?** Cho LLM cùng nhật ký như trước, yêu cầu một *họ* luật có tham số thay vì một chương trình. Dùng 12 cơ chế mới, một lượt gọi mỗi cơ chế. *Dừng 9.1 nếu* luật thật nằm trong họ ở dưới nửa số cơ chế, hoặc không hơn cách mở rộng cơ học không dùng LLM.
2. **Quan sát dễ hỏng có phổ biến không?** Lấy bộ nhiệm vụ agent đã công bố, đếm nhiệm vụ có hai cách làm hợp lệ, khác khả năng phục hồi, và thông tin không lấy lại được sau lỗi. Hai người chấm độc lập. *Bỏ C nếu* tỉ lệ rất thấp hoặc triển khai từng phần đã xử lý gần hết.
