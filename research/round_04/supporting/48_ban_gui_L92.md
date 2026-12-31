# Architecture Research Proposal · Phục hồi hệ thống sau lỗi của agent khi chưa biết hết cơ chế

Ngày 27/12/2026. Bản trước: `supporting/48_ban_truoc_L92.md` (giữ nguyên số liệu EXEC-12 đến EXEC-23).

**Quyết định: giữ hướng, chưa chốt kiến trúc.**
- **Bỏ "thời điểm bù sớm nhất" khỏi vị trí đóng góp chính.** Biết trước thời điểm tốt nhất chỉ gỡ thêm 0,1 điểm phần trăm hư hại trên dữ liệu xác nhận.
- **Phát hiện chính:** khi cơ chế chưa rõ, "sửa gần đích hơn" và "trạng thái sau sửa chắc chắn tồn tại thật" kéo ngược nhau. Quyết định không cần biết trạng thái gỡ thêm 9,2 điểm hư hại, nhưng làm 2,5% số ca vi phạm bất biến. Đòi khả thi với mọi cơ chế thì không còn vi phạm nào được thấy, và lợi thế chỉ còn 0,5 điểm.
- **Đề xuất trước khi khoá không đạt 2 trong 6 tiêu chí** (mục 12.1).
- **Chưa có đóng góp thuật toán đủ cho main track.** Một đối thủ ghép từ kỹ thuật đã công bố giải được bài toán hình thức (mục 11).

## 1. Research question

Agent ghi sai vào một hệ thống, các bên khác đã phản ứng theo. Ta có trạng thái đầu, thứ tự sự kiện, input và mọi ghi, nhưng không có mã của các bên đó.

> Khi nhật ký không xác định được cơ chế, quyết định phục hồi nào vẫn có căn cứ, và khi nào các phần sửa riêng ghép lại thành một trạng thái mà hệ thống thật có thể đạt tới?

## 2. Parent method

[STRATUS](https://arxiv.org/abs/2506.02009) (NeurIPS 2025) chụp trạng thái, cho agent làm, kiểm sức khoẻ hệ thống, và hoàn tác nếu xấu đi. Tính chất "không làm tệ hơn" (TNR) dựa trên hai giả định: agent ghi độc quyền trong giao dịch, và hoàn tác trả lại **đúng** trạng thái trước.

## 3. Architectural limitation

STRATUS có đúng một đích là trạng thái trước hành động. Đích này chỉ hợp lý khi không ai khác ghi xen vào. Khi có ghi xen, quay về đó xoá luôn cập nhật hợp lệ: trên dữ liệu phát triển, số ô lệch tăng thêm hơn 5 lần mức hư hại ban đầu. Đây là **ngoài giả định** của STRATUS, không phải phản chứng định lý của họ.

## 4. Root cause

Kiến trúc gộp ba câu hỏi làm một:

| Câu hỏi | Tên | Trả lời bằng |
|---|---|---|
| Mọi cơ chế khớp nhật ký có cho cùng giá trị không? | Identifiability | Tập cơ chế |
| Có hành động nào đạt được đích không? | Recoverability | Quyền ghi, hiệu ứng đã ra ngoài |
| Trạng thái đạt được cách đích bao xa? | Fidelity | Đích cố định: agent chưa từng ghi, gọi là R(0) |
| Có thực thi nào sinh ra trạng thái đó? | Consistency | Phép ghép ở mục 7.3 |
| Cập nhật hợp lệ nào còn giữ? | Preservation | Chính sách nghiệp vụ |
| Tốn bao nhiêu? | Cost | Số ghi, số lần chạy lại |

Bản trước chọn đích dễ xác định hơn khi đích đúng khó xác định, nên đã trộn identifiability vào fidelity. Bản này giữ R(0) cố định cho mọi phương pháp.

## 5. Fundamental scientific insight

1. **Không cần biết giá trị đúng mới được sửa.** Đủ là biết việc sửa không tệ hơn giữ nguyên trong *mọi* cơ chế còn khớp. Với sai số đếm ô, điều này có dạng rất gọn: một ô được phép đổi, bất kể trọng số, khi và chỉ khi giá trị hiện tại **chắc chắn sai** (mục 9, P2).
2. **Đúng từng phần không cho một toàn thể có thật.** Ở 74% số ca (EXEC-26), trạng thái ghép theo thành phần không thuộc một lịch sử duy nhất, dù không vi phạm bất biến nào ta đo.
3. **Khả thi phụ thuộc vào cơ chế.** Trạng thái đạt tới được theo cơ chế giả định h không chắc đạt tới được trong hệ thật. Muốn chắc, cùng một trạng thái phải đạt tới được theo *mọi* h còn khớp.
4. **Nhật ký thụ động đặt trần cho cả ba.** Phần hư hại còn lại chủ yếu do bằng chứng không có, không do chọn sai thời điểm.

## 6. Proposed architecture

```
nhật ký ──► tập cơ chế khớp nhật ký V
              │
              ├─► phản thực Z_h = R_h(0) cho từng cơ chế h ∈ V
              │
nhóm ô nối nhau qua GHI hoặc ĐỌC
              │
              └─► mỗi nhóm: chọn hành động không tệ hơn "không sửa" với MỌI h
                       không có → bù ở thời điểm sớm nhất mà nhóm xác định được
                       vẫn không có → giữ nguyên
ghi mọi nhóm trong một giao dịch
```

**Trạng thái của kiến trúc này:** sơ đồ trên là bản đã khoá và đem xác nhận. Nó không đạt tiêu chí an toàn, nên chưa được chốt. Bản chỉ hành động khi cả nhóm nhất trí giữ được an toàn nhưng gần như mất lợi ích.

Khác STRATUS ở chỗ thay đích cố định bằng một quyết định trên tập đích. Khác bản trước ở hai chỗ: quyết định dựa vào hành động thay vì đòi biết trạng thái, và nhóm nối cả qua phép đọc.

## 7. Mathematical formulation

**7.1 Thực thi.** `s_{n+1} = put(s_n, M_w(s_n, input_n))`, với `M_w` tất định và chưa biết. `R_h(τ)` là trạng thái cuối theo cơ chế h khi ghi sai của agent được bù ở thời điểm τ. `V` là tập cơ chế khớp nhật ký.

**7.2 Quyết định.** Với mất mát L và hiện trạng c:

- *Trội so với hiện trạng:* `L(x, Z_h) ≤ L(c, Z_h)` với mọi `h ∈ V`. Hai vế dùng **cùng một h**.
- *Minimax regret:* `min_x max_h [L(x, Z_h) − min_a L(a, Z_h)]`.

Nhận dạng trạng thái (`Z_h` như nhau với mọi h) suy ra có hành động trội. Chiều ngược lại sai.

**7.3 Ghép.** Bản ghép H* lấy lịch sử của mỗi thành phần C từ một lần chạy riêng `R(τ_C)`. **Điều kiện K:** mỗi lần bên ghi chạy trong H*, cặp (giá trị đọc, giá trị ghi) đã có trong một lần chạy được chứng nhận.

Năm mức khác nhau, mức sau không tự có từ mức trước:

| Mức | Nghĩa |
|---|---|
| Đúng giá trị | Từng ô bằng phần của nó trong một `R(τ)` nào đó |
| Nhất quán nhóm | Các ô cùng nhóm lấy từ cùng một τ |
| Khả thi toàn cục | Cả trạng thái là kết quả của một thực thi |
| Cùng tồn tại trong phản thực | Thực thi đó dùng một can thiệp chung và một cơ chế chung |
| Bất biến ngữ nghĩa | Đúng quy tắc nghiệp vụ, kể cả quy tắc chưa từng được ghi ở đâu |

Khả thi toàn cục kéo theo mọi bất biến mà *mọi* thực thi đều giữ. Nó không kéo theo mong muốn nghiệp vụ mà hệ thống vốn không bảo đảm.

## 8. Algorithm and pseudocode

```
V ← lấy mẫu cơ chế cụ thể (ngưỡng + tối đa một ngoại lệ mỗi bên), chỉ giữ cái chạy lại đúng nhật ký
    ưu tiên mẫu tạo ra kết quả khác nhau ở đơn vị phản thực
G ← gom ô: chung dấu chân ghi, hoặc được cùng một đơn vị đọc và ghi
VỚI mỗi nhóm g:
    Z ← {R_h(0) thu về g : h ∈ V}
    nếu Z có giá trị ⊤: x ← bù sớm nhất xác định được
    nếu không: X ← {c, bù sớm nhất, mọi z ∈ Z}; giữ x có L(x,z) ≤ L(c,z) ∀z ∈ Z; lấy x có mất mát trung bình nhỏ nhất
```

**Hạn chế phải nêu:** V là **mẫu hữu hạn** (tối đa 400 nhân chứng và 120 mẫu ngẫu nhiên), nên "trội" nghĩa là trội trên mẫu. Cơ chế thật có thể nằm ngoài mẫu. Bộ suy luận `f5c` thì bao ngoài và đúng trong lớp H, nhưng rộng hơn cần thiết. Chưa có thuật toán vừa chặt vừa có chứng nhận.

Phụ thuộc đọc và ghi trong thí nghiệm được khai báo sẵn cho mọi phương pháp cùng nhóm.

## 9. Theoretical properties and assumptions

Kiểm vét cạn: `supporting/stratus/phanvidu2.py`.

**P1. Khi nào "sớm nhất" tối ưu.** Nếu tập ô lệch đích chỉ tăng theo bao hàm khi trì hoãn, thì trong các thời điểm khả thi, sớm nhất tối ưu với mọi trọng số không âm. Muốn tối ưu với *mọi* trọng số thì điều kiện này cũng cần. Tính tất định, dấu chân ghi hay khả năng nhận dạng đều không suy ra nó.

**P2. Đặc trưng của "trội" với sai số đếm ô.** x trội c với mọi trọng số không âm khi và chỉ khi với mỗi ô k bị đổi, `c_k ∉ {Z_h[k] : h ∈ V}`. *Chứng minh:* dồn trọng số vào ô k. Nếu có h với `Z_h[k] = c_k` thì đổi k làm mất mát tăng từ 0 lên 1. Ngược lại hiện trạng đã sai ở k trong mọi h, nên đổi k không thể tệ hơn. Khớp 10.512/10.512 bài vét cạn.

*Hệ quả bất lợi cho chính phương pháp:* sai số đếm ô coi đổi một số sai thành số sai khác là miễn phí. Hiện tại 6, đích là 5 hoặc 7, ghi 100 vẫn "trội". Kết luận về an toàn phải kèm một mất mát có ý nghĩa nghiệp vụ.

**P3. Ghép.** K là điều kiện *đủ* để H* là một thực thi thật (quy nạp theo thứ tự sự kiện). Khi chỉ biết các lần chạy đã chứng nhận và cơ chế có thể là hàm bất kỳ khớp với chúng, K cũng là điều kiện *cần*: nếu một đơn vị nhận đầu vào chưa từng chứng nhận, luôn có cơ chế khớp mọi quan sát mà cho đầu ra khác. Trên 30.425 bản ghép ngẫu nhiên: 0 ca thoả K mà không phải thực thi; cả 1.794 ca là thực thi dù không thoả K đều dựng được cơ chế phản chứng. Nếu lớp cơ chế bị giới hạn như H, K không còn cần.

**P4. Bất khả từ nhật ký thụ động.** Đại lượng nào khác nhau giữa hai cơ chế cùng sinh ra nhật ký thì không thuật toán nào xác định được từ nhật ký đó. Áp cho cả giá trị phản thực, phụ thuộc ngữ nghĩa và bất biến. Thêm LLM hay prompt không đổi được điều này.

**Giả định:** bên ghi tất định; nhật ký đủ mọi ghi và input; tập đọc khai báo bao tập đọc thật; không có biến ẩn thay đổi theo can thiệp; trong thí nghiệm, ba ghi sai của agent đứng liền nhau và dùng chung một τ.

**P5. Trội không kéo theo khả thi.** Có x trội hiện trạng với mọi h mà vẫn không phải trạng thái đạt tới được trong hệ thật. Lấy x bằng phản thực của một h trong V: x khả thi theo h đó, không chắc theo cơ chế thật. Muốn khả thi mà không biết cơ chế thật là cái nào, cần: với *mọi* h ∈ V có một can thiệp i sao cho `R_h(i) = x`. Nếu dùng cùng một can thiệp cho mọi h thì điều kiện này **chính là** trạng thái xác định được tại can thiệp đó.

*Hệ quả:* khi bất biến không biết trước, đòi an toàn đưa bài toán quay lại nhận dạng trạng thái, trừ trường hợp các cơ chế khác nhau đạt cùng một trạng thái bằng các can thiệp khác nhau.

P1–P5 đều chứng minh ngắn. Chúng làm rõ khái niệm, chưa phải định lý sâu.

## 10. Strongest counterexamples

| Điều dễ tin | Phản ví dụ (chạy được) |
|---|---|
| Bù sớm luôn gần đích hơn | `u = x`, `y = u XOR x`: ba thời điểm cho 0, 1, 0. Có 4/16 hàm Boolean như vậy. Ca thật (cơ chế 1311, vết 3): sớm nhất lệch 4 ô, bù ngay bây giờ lệch 3 |
| Chưa xác định thì nên lùi sang đích chắc chắn | Đích sớm là 0 hoặc 1, đích muộn chắc chắn là 4. Ghi thẳng 0 sai tối đa 1, bù muộn sai 3–4 |
| Hai đích cùng xác định thì như nhau | Một ô điều khiển được 5 đơn sau chép lại: sửa ô đó còn lệch 2, sửa hai ô lưu trữ thì về sau lệch 6 |
| Sửa nhiều ô hơn thì tốt hơn | Cùng ví dụ trên: sửa hai ô hại hơn sửa một ô |
| Đồng ghi đủ để giữ nhất quán | `a = 10x`, rồi `b = a`: ghép (50, 90) không thể đạt tới |
| Đọc luôn tạo phụ thuộc ngữ nghĩa | Đọc `a` để tính `a − a` |
| Trội nghĩa là an toàn | Ví dụ ghi 100 ở P2; và 6/240 ca thật ở EXEC-26 vi phạm bất biến |

## 11. Difference from closest prior work

| Công trình | Đích phục hồi | Đơn vị | Khi nào chọn đích | Cần biết trước | Cơ chế | Bất định | Đúng khi | Áp dụng thẳng được? |
|---|---|---|---|---|---|---|---|---|
| STRATUS | Trạng thái trước | Giao dịch của agent | Cố định | Lệnh hoàn tác | Không mô hình | Không | Ghi độc quyền | Có, nhưng xoá cập nhật hợp lệ |
| [DART](https://arxiv.org/abs/2605.23311) | Checkpoint muộn nhất còn hợp lệ | Việc con | Khi hỏng | Phụ thuộc khai báo | Agent chạy lại được | Không | Không phá việc đã cam kết | Không: bên khác không chạy lại được |
| [RETRO](https://people.csail.mit.edu/nickolai/papers/kim-retro.pdf) | Như chưa có hành động xấu | Đối tượng × hành động | Cố định | Đồ thị hành động | Có: chạy lại chương trình thật | Hỏi người dùng, bù bên ngoài | Chạy lại đúng, so tương đương đầu vào | Chỉ phần chép lại khi đầu vào không đổi |
| [Ultraverse](https://arxiv.org/abs/2211.05327) | Lịch sử có truy vấn đã đổi | Truy vấn, giao dịch ứng dụng | Cho trước | Mã ứng dụng | Có: dịch mã sang SQL | Hộp đen thì gọi thật hoặc người dùng nhập | Dịch đúng | Không có mã |
| [Recovery line](https://www.cs.rice.edu/~dbj/pubs/csur-rollback.pdf) | Tập checkpoint nhất quán gần nhất | Tiến trình | Khi hỏng | Checkpoint, thông điệp | Chỉ bản dựa log mới cần chạy lại | Không | Không thông điệp mồ côi | Cho ý lát cắt; không xử lý phản thực đổi giá trị đọc |
| [CPR](https://doi.org/10.1145/3453483.3454051), sửa chương trình | Chương trình thoả đặc tả | Bản vá | Tìm kiếm | Mã, đặc tả | Có lỗ hổng tham số | Có: tập bản vá | Theo đặc tả | Cho cách giữ tập, không phục hồi trạng thái |
| Certain answers | Câu trả lời đúng ở mọi thế giới | Bộ dữ liệu | Không có | Ràng buộc | Không có thời gian | Có | Theo ràng buộc | Cho phần "nhất trí" |
| [Robust baseline regret](https://arxiv.org/abs/1607.03842) (Petrik và cộng sự) | Không kém chính sách hiện có | Chính sách | Tối ưu | Tập bất định | MDP | Có: **cùng một mô hình ở hai vế** | Mô hình thật thuộc tập | **Có. Đây chính là luật trội, với "không sửa" là chính sách nền** |
| [Quyết định khi nhận dạng một phần](https://arxiv.org/abs/2312.17623) | Hành động hợp lý | Lựa chọn | Tối ưu | Tập nhận dạng | Thống kê | Có | Theo tiêu chí | Có, ở mức nguyên lý |
| [Value equivalence](https://arxiv.org/abs/2011.03506) | Kế hoạch đúng | Mô hình | Khi học | Hàm giá trị, chính sách | Học | Gộp mô hình tương đương | Theo tập đã chọn | Cho ý "không cần biết hết mô hình" |

**Đối thủ mạnh nhất tự ghép:** chép và chạy lại chọn lọc (RETRO, Ultraverse) + tập chương trình khớp nhật ký + lát cắt nhất quán + tối thiểu regret so với hiện trạng. Với miền hữu hạn và tài nguyên không giới hạn, **nó giải trọn bài toán hình thức**. Vì vậy:

- Luật trội, minimax và ý "không cần biết trạng thái" **không mới**.
- Chưa thấy bài nào ghép các phần này cho phục hồi sau lỗi agent. Đó là khác biệt về bài toán, không đủ để nhận mới về thuật toán.
- Phần có thể mới còn lại là *tính hiệu quả có chứng nhận* khi nhiều bước dùng chung một luật chưa biết. Phần này **chưa có**.

Mức đọc: STRATUS, DART, Robust baseline regret, RETRO, Ultraverse, recovery line: đọc các mục phương pháp liên quan. CPR: trích đoạn ở vòng trước. Nhận dạng một phần: phần mở đầu và phát biểu định lý. Certain answers, value equivalence: tóm tắt. Không kết luận "chưa ai làm".

## 12. Experimental evidence

### 12.1 Xác nhận EXEC-26

Tiêu chí và hash khoá trước khi sinh dữ liệu (`supporting/stratus/CRITERIA_EXEC26.md`). 12 cơ chế mới, cùng họ luật với lúc phát triển. Mọi phương pháp chấm theo cùng đích R(0). Khoảng tin cậy lấy mẫu lại theo **cơ chế**.

| Phương pháp | Hư hại gỡ được % | Sửa sai % | Phá ô đúng (% hư hại gốc) | Nhóm bị hại | Ca vi phạm bất biến % | Ca ghép không cùng một thực thi % | Hư hại gỡ được sau 30 sự kiện % |
|---|---|---|---|---|---|---|---|
| Trạng thái trước (đích của STRATUS) | −569 [−670; −488] | 94,3 | 609 | 3.260 | 85,0 | 0 | −396 |
| Phản thực cố định, một nghiệm | 57,0 [42,9; 72,6] | 1,9 | 0,4 | 3 | 13,8 | 0 | 71,0 |
| Từng ô | 41,3 [33,5; 49,0] | 0,1 | 0,0 | 1 | 27,1 | không áp dụng | 59,6 |
| Nhóm đồng ghi | 32,6 [25,2; 40,1] | 0,0 | 0,0 | 0 | 0 | 74,6 | 53,8 |
| Nhóm đọc–ghi, sớm nhất | 36,5 [28,8; 44,2] | 2,1 | 0,1 | 1 | 0 | 0 | 55,8 |
| Theo thành phần, sớm nhất | 39,1 [30,9; 46,9] | 2,3 | 0,2 | 2 | 0 | 74,2 | 56,6 |
| Theo thành phần, muộn nhất | 16,7 [14,6; 19,3] | 0,0 | 0,0 | 0 | 0 | 0 | 43,2 |
| Theo thành phần, thời điểm ngẫu nhiên khả thi | 26,5 [22,0; 30,7] | 2,9 | 0,1 | 2 | 0 | 58,8 | 48,3 |
| Theo thành phần, thời điểm tiên tri | 39,2 [31,0; 47,0] | 1,9 | 0,1 | 0 | 0 | 74,2 | 56,6 |
| Một nghiệm, cùng cổng, nhóm đọc–ghi | 45,2 [33,7; 56,0] | 4,2 | 1,2 | 13 | 1,7 | 0 | 61,8 |
| Đa số, nhóm đọc–ghi | 46,3 [34,0; 57,6] | 2,3 | 0,3 | 3 | 0,8 | 0 | 62,5 |
| **Trội, nhóm đọc–ghi (đề xuất đã khoá)** | **45,7 [33,8; 56,9]** | 2,4 | 0,2 | 2 | **2,5** | 0 | 62,2 |
| Nhất trí, nhóm đọc–ghi (*thăm dò, sau khi xem*) | 37,0 [29,2; 44,9] | 2,1 | 0,1 | 1 | 0 | 0 | 56,1 |
| Tiên tri R(0) | 100 | 0 | 0 | 0 | 0 | 0 | 100 |

"Đích của STRATUS" chỉ là điểm chụp, không phải toàn hệ STRATUS; ghi xen nằm ngoài giả định của họ. Cột "ghép không cùng một thực thi" bằng 0 ở các hàng đọc–ghi do cách xây dựng, và chỉ xét mặt ghép giữa các nhóm. Hàng ngẫu nhiên không tái lập đúng từng số. Chi phí tính toán chưa đo có đối chứng.

| Tiêu chí khoá | Kết quả |
|---|---|
| H1. Gỡ nhiều hơn "đọc–ghi, sớm nhất" | **Đạt:** +9,2 [3,8; 14,9]; 8 cơ chế hơn, 0 kém |
| H2. Không phá thêm quá 1 điểm ô đúng | **Đạt:** +0,1 [0,0; 0,3] |
| H3. Phá ít hơn một nghiệm ở cùng cổng | **Đạt:** −0,9 [−1,9; −0,1]; hư hại gỡ được không khác, +0,5 [−0,4; 1,6] |
| H4. Hơn luật đa số | **Không đạt:** gỡ −0,6 [−1,0; −0,2], phá −0,1 [−0,3; 0,1] |
| H5. Chọn thời điểm bù hết dư địa | **Đạt:** tiên tri chỉ hơn 0,1 [0,0; 0,3] |
| H6. Ghép sai thực thi ≥ 50% ở bản theo thành phần, 0 ở nhóm đọc–ghi, và đề xuất vi phạm bất biến ≤ 1% | **Không đạt:** hai vế đầu đạt (74,2% và 0), vế cuối là 2,5% (6/240) |

**Vì sao H6 hỏng?** Trong cả 6 ca, một phần cơ chế mẫu khớp nhật ký nhưng phản thực của nó tự vi phạm bất biến (3 đến 91 trên 135–175 mẫu). Ví dụ ngoại lệ giả định ghi tổng tiền khác 0 cho đơn bị từ chối. Luật trội chọn đúng một phản thực như vậy vì nó vẫn ít ô lệch hơn hiện trạng. Đây là P5, không phải lỗi mã.

**Phép kiểm dự đoán (thăm dò):** nếu lời giải thích đúng thì chỉ hành động khi cả nhóm nhất trí phải hết vi phạm. Kết quả: 0/240 vi phạm, và lợi thế so với bản sớm nhất giảm từ 9,2 còn 0,5 [0,0; 1,6] điểm.

### 12.2 Kết quả trước đó còn giữ

EXEC-23 (khoá): sửa từng ô vi phạm bất biến ở 44/240 ca; phục hồi theo thành phần 0/240. Không vi phạm trên mẫu không có nghĩa rủi ro bằng không. Các kết quả âm của EXEC-12 và EXEC-15 giữ nguyên trong bản trước.

## 13. Ablation and causal attribution

### 13.1 Vì sao 51,9% thành 40,8%?

Hai số đo trên **cùng 240 ca, cùng cách ghi**; chỉ bộ suy luận khác. Bản cũ (`mien`) chọn giải thích đơn giản nhất nên nhận cả ô chưa đủ bằng chứng. Bản sửa (`f5c`) giữ mọi giải thích trong lớp H.

| Nguyên nhân làm bản sửa phải từ chối | Điểm mất |
|---|---|
| Bên nhận đơn: ngưỡng và ngoại lệ cùng khớp nhật ký | 4,3 |
| Lan từ thành phần khác | 2,8 |
| Bên nhập hàng: ngưỡng và ngoại lệ cùng khớp | 1,9 |
| Bên ghi nằm ngoài lớp H (nhận đơn 1,5; nhập hàng 1,1) | 2,6 |
| Bên nhận đơn, riêng ngoại lệ | 1,0 |
| Bên đặt giá, riêng ngoại lệ | 0,4 |
| Loại khác | 0,5 |
| Bù lại: chốt được sớm hơn | −2,5 |
| **Chênh lệch** | **11,0** |

### 13.2 Mỗi thành phần đóng góp gì?

| Thành phần | Cách tách | Ảnh hưởng (240 ca EXEC-23) |
|---|---|---|
| Phiên bản suy luận | `f5c` thay `mien`, giữ mọi thứ khác | −11,0 điểm gỡ |
| Nhóm phục hồi | Từng ô so với theo thành phần, `f5c` | Từng ô: 47/240 ca vi phạm; theo thành phần: 0 |
| Thời điểm bù | Thêm các thời điểm ở giữa vào nhóm đồng ghi | +8,9 điểm |
| Chọn thời điểm nào | Sớm nhất so với tiên tri | +0,1 điểm |
| Giữ tập | So một nghiệm ở cùng cổng từ chối | Sửa sai −0,3 điểm |
| Tương tác | Thời điểm bù × suy luận: `mien` +6,4; `f5c` +8,9 | Suy luận càng chặt thì bù muộn càng có ích |

Phần hư hại chưa gỡ (59,2% ở EXEC-23): khoảng 27 điểm do nhiều cơ chế trong H cùng khớp, 25 điểm do bên ghi nằm ngoài H, 7 điểm do phản thực đi vào vùng chưa từng thấy.

### 13.3 Lợi ích thật sự đến từ đâu?

Đếm theo **ô** (EXEC-26, 2.874 ô hư hại):

| Loại ô theo mẫu V | Đọc–ghi sớm nhất: đổi / đúng | Đề xuất: đổi / đúng / phá | Một nghiệm: đổi / đúng / phá |
|---|---|---|---|
| Mọi cơ chế nhất trí | 1.021 / 1.007 | 1.178 / 1.164 / 2 | 1.178 / 1.164 / 2 |
| Chắc sai, chưa rõ giá trị | 51 / 43 | 136 / 124 / 2 | 136 / 125 / 2 |
| Có thể đang đúng | 4 / 3 | 39 / 32 / 3 | 77 / 44 / 30 |

- Quá nửa số ô sửa đúng thêm (157 trên 267) là ô mà từng ô đã nhất trí.
- Nhưng tính theo **nhóm** thì hầu hết lợi ích (8,7 trên 9,2 điểm) nằm ở nhóm *chưa* nhất trí trọn vẹn. Biết gần hết một nhóm mà thiếu một ô là đủ để cách phục hồi an toàn phải từ chối cả nhóm.
- "Phá" ở hai hàng đầu là do cơ chế thật nằm ngoài mẫu V. Luật trội trên mẫu không loại được lỗi này.
- Giữ tập thay vì một nghiệm tránh phá 27 ô đang đúng ở loại cuối. Đây là phần lợi rõ nhất của việc giữ tập, và luật đa số cũng có gần hết phần lợi đó.

Trên dữ liệu phát triển, bản nhất trí hơn bản sớm nhất 5,2 điểm; trên dữ liệu xác nhận chỉ 0,5. Mức cải thiện nhờ suy luận chặt hơn vì vậy không ổn định giữa các cơ chế.

## 14. Generalization and failure conditions

| Hỏng khi | Hậu quả |
|---|---|
| Cơ chế ngoài H | Có thể sửa sai mà không biết; hiện chặn bằng kiểm chạy lại nhật ký |
| Bên ghi ngẫu nhiên hoặc có biến ẩn | Mất cả phép chép lẫn P3 |
| Tập đọc khai báo thiếu | Nhóm tách nhầm |
| Tiền đã chuyển, thư đã gửi | Không khôi phục được bằng ghi trạng thái |
| Đơn hợp lệ chỉ tồn tại nhờ lỗi agent | Dữ liệu không quyết được, cần chính sách |
| Hệ kết nối chặt | Nhóm đọc–ghi phình thành cả hệ, còn một τ chung |

Mọi bằng chứng nằm trong **một môi trường tự dựng**, với họ luật do ta viết. Chưa có tổng quát hoá ra ngoài.

## 15. Remaining research challenges

**Câu hỏi chính sau EXEC-26:** làm sao sửa được nhóm chưa nhất trí mà vẫn chắc trạng thái tồn tại thật? P4 và P5 cho biết suy luận khéo hơn trên cùng nhật ký chỉ có ích tới mức nhật ký cho phép. Còn hai lối:

| Lối | Nội dung | Rủi ro |
|---|---|---|
| **A. Suy luận chặt có chứng nhận** | Tính chính xác cận regret khi một luật chưa biết lặp lại ở nhiều bước; Codex đề xuất khử biến trên hiệu mất mát | Bộ giải tổng quát có thể tự đạt được; lợi ích trên dữ liệu xác nhận có thể chỉ khoảng 0,5 điểm nếu vẫn đòi khả thi với mọi cơ chế |
| **B. Chủ động lấy bằng chứng** | Agent thử một thao tác đảo ngược được để phân biệt đúng những cơ chế đang làm nhóm không nhất trí | Gần thiết kế thực nghiệm và giá trị thông tin; chưa rà novelty; phép thử có thể có tác dụng phụ |

**Đề xuất: ưu tiên B.** Đó là lối duy nhất trong hai lối vượt được P4, và là chỗ hành động của agent trở nên thiết yếu.
- *Phép bác bỏ rẻ nhất:* dùng 24 + 12 cơ chế đã có, cho phép k = 1, 2, 3 phép thử lý tưởng trong bản sao cô lập. Đo phần hư hại của nhóm chưa nhất trí được mở khoá, so với phép thử chọn ngẫu nhiên.
- *Dừng khi:* chọn phép thử theo quyết định không hơn chọn theo giảm số cơ chế, tức cách đã có trong thiết kế thực nghiệm.

**Vai trò của LLM và agent:**

| Câu hỏi | Trả lời hiện tại |
|---|---|
| Bỏ LLM thì còn gì? | Toàn bộ mục 7–9. LLM chỉ viết khung chương trình ban đầu |
| LLM có thiết yếu không? | Chưa chứng minh. Có thể thay bằng tổng hợp chương trình |
| Vì sao agent cần? | Agent ghi vào hệ thống nhiều bên mà không có mã của họ; đây là lý do về bối cảnh |
| Vòng kín có tốt lên không? | **Chưa đo.** Mới có phép thay thế: chạy tiếp 30 sự kiện không có agent |
| Thuộc ngành nào? | Hiện nghiêng về cơ sở dữ liệu, hệ thống và ngôn ngữ lập trình |

Nó chỉ thành bài agentic AI khi chính sách làm tiếp nhiệm vụ làm đổi quyết định phục hồi tối ưu và điều đó thấy được trong vòng kín.

## 16. Core methodological contribution

- **Học được gì:** chọn thời điểm bù gần như hết dư địa trong họ luật này. Khi cơ chế chưa rõ, giảm sai lệch và bảo đảm khả thi là hai mục tiêu xung đột: lợi thế 9,2 điểm gần như mất hết khi đòi khả thi với mọi cơ chế.
- **Hạn chế kiến trúc:** STRATUS có một đích cố định; bản trước của ta đổi đích theo khả năng xác định.
- **Cơ chế đã phát triển:** quyết định trên tập đích với hiện trạng làm nền (không đạt tiêu chí an toàn); ghép qua phép đọc với điều kiện K.
- **Khác công trình gần nhất:** luật quyết định trùng Robust baseline regret. Phần khác là đối tượng (lịch sử nhiều bên ghi chưa biết mã) và điều kiện ghép.
- **Khoa học hay engineering:** tiến bộ về cách đặt bài toán và chẩn đoán. **Chưa có đóng góp thuật toán mới được xác lập.**

## 17. Independent reviewer assessment

@@REVIEW
