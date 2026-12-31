# Architecture Research Proposal · Phục hồi hệ thống sau lỗi của agent khi chưa biết hết cơ chế

Ngày 27/12/2026. Bản trước: `supporting/48_ban_truoc_L92.md` (giữ nguyên số liệu EXEC-12 đến EXEC-23).

**Quyết định: giữ hướng, chưa chốt kiến trúc.**
- **Bỏ "thời điểm bù sớm nhất" khỏi vị trí đóng góp chính.** Biết trước thời điểm tốt nhất chỉ gỡ thêm 0,1 điểm phần trăm hư hại trên dữ liệu xác nhận.
- **Phát hiện chính:** khi cơ chế chưa rõ, quan sát thấy đánh đổi giữa "sửa gần đích hơn" và "trạng thái sau sửa chắc chắn tồn tại thật". Quyết định không cần biết trạng thái gỡ thêm 9,2 điểm hư hại, nhưng làm 2,5% số ca vi phạm bất biến. Bản chỉ hành động khi mọi cơ chế mẫu nhất trí về cả nhóm thì không còn vi phạm nào được thấy, và lợi thế chỉ còn 0,5 điểm.
- **Đề xuất trước khi khoá không đạt 2 trong 6 tiêu chí** (mục 12.1).
- **Chưa có đóng góp thuật toán đủ cho main track.** Một đối thủ ghép từ kỹ thuật đã công bố giải được bài toán tối ưu đã đặc tả (mục 11).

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
2. **Đúng từng phần không cho một toàn thể có thật.** Sửa theo thành phần cho trạng thái không khớp thực thi nào có *một* thời điểm bù chung, xét trên các nhóm đã sửa, ở 101/240 ca (42%). Số này gồm cả ca sửa sai giá trị, nên là cận trên cho lỗi do ghép. Nối nhóm qua phép đọc chỉ hạ còn 87/240 (36%), dù không ca nào vi phạm bất biến ta đo.
3. **Khả thi phụ thuộc vào cơ chế.** Trạng thái đạt tới được theo cơ chế giả định h không chắc đạt tới được trong hệ thật. Muốn chắc khi *ghi thẳng* một trạng thái, trạng thái đó phải đạt tới được theo *mọi* h còn khớp.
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

**7.3 Ghép.** Bản ghép H* lấy lịch sử của mỗi thành phần C từ một lần chạy riêng `R(τ_C)`. **Điều kiện K:** H* dùng cùng trạng thái đầu, cùng input và một lịch can thiệp hợp lệ; và mỗi lần bên ghi chạy trong H*, bộ (bên ghi, input, giá trị đọc, giá trị ghi) đã có trong một lần chạy được chứng nhận.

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

**Hạn chế phải nêu:** V là **mẫu hữu hạn** (120 mẫu ngẫu nhiên, cộng tối đa 400 nhân chứng mỗi bên ghi), nên "trội" nghĩa là trội trên mẫu. Cơ chế thật có thể nằm ngoài mẫu. Bộ suy luận `f5c` thì bao ngoài và đúng trong lớp H, nhưng rộng hơn cần thiết. Chưa có thuật toán vừa chặt vừa có chứng nhận.

Phụ thuộc đọc và ghi trong thí nghiệm được khai báo sẵn cho mọi phương pháp cùng nhóm.

## 9. Theoretical properties and assumptions

Kiểm vét cạn: `supporting/stratus/phanvidu2.py`.

**P1. Khi nào "sớm nhất" tối ưu.** Trong một tập thời điểm khả thi cố định, sớm nhất tối ưu với mọi trọng số không âm khi và chỉ khi tập ô lệch của nó nằm trong tập ô lệch của mọi thời điểm còn lại. Muốn điều này đúng với *mọi* tập thời điểm khả thi thì tập ô lệch phải tăng theo bao hàm khi trì hoãn. Tính tất định, dấu chân ghi hay khả năng nhận dạng đều không suy ra nó.

**P2. Đặc trưng của "trội" với sai số đếm ô.** x trội c với mọi trọng số không âm khi và chỉ khi với mỗi ô k bị đổi, `c_k ∉ {Z_h[k] : h ∈ V}`. *Chứng minh:* dồn trọng số vào ô k. Nếu có h với `Z_h[k] = c_k` thì đổi k làm mất mát tăng từ 0 lên 1. Ngược lại hiện trạng đã sai ở k trong mọi h, nên đổi k không thể tệ hơn. Khớp 10.512/10.512 bài vét cạn.

*Hệ quả bất lợi cho chính phương pháp:* sai số đếm ô coi đổi một số sai thành số sai khác là miễn phí. Hiện tại 6, đích là 5 hoặc 7, ghi 100 vẫn "trội". Kết luận về an toàn phải kèm một mất mát có ý nghĩa nghiệp vụ.

**P3. Ghép.** K là điều kiện *đủ* để H* là một thực thi thật (quy nạp theo thứ tự sự kiện). Giả định giá trị đọc khớp trạng thái ngay trước sự kiện và hiệu ứng ghi được mô tả đủ. Nếu cơ chế có thể là hàm tất định bất kỳ khớp với các lần chạy đã chứng nhận, và mỗi đầu vào chưa chứng nhận có ít nhất hai đầu ra hợp lệ, K cũng *cần* để **chính lịch sử H\*** đúng với mọi cơ chế như vậy: một đầu vào chưa từng chứng nhận luôn có thể cho đầu ra khác. Trên 30.425 bản ghép ngẫu nhiên không có ca trái với hai chiều này.

Ba giới hạn (Codex 92):
- Nếu chỉ cần *trạng thái cuối* tồn tại thì K không cần: giá trị chưa chắc có thể bị một ghi sau đè mất.
- Lịch can thiệp phải hợp lệ. Nếu hai ghi của agent buộc dùng chung τ, ghép hai lần chạy với hai τ khác nhau vẫn có thể qua mọi kiểm tra ở từng bên ghi.
- Phép vét cạn chưa phủ một luật lặp nhiều lần. Với lớp H bị giới hạn, K không còn cần.

**P4. Bất khả từ nhật ký thụ động.** Đại lượng nào khác nhau giữa hai cơ chế cùng sinh ra nhật ký thì không thuật toán nào xác định được từ nhật ký đó. Áp cho cả giá trị phản thực, phụ thuộc ngữ nghĩa và bất biến. Thêm LLM hay prompt không đổi được điều này.

**Giả định:** bên ghi tất định; nhật ký đủ mọi ghi và input; tập đọc khai báo bao tập đọc thật; không có biến ẩn thay đổi theo can thiệp; trong thí nghiệm, ba ghi sai của agent đứng liền nhau và dùng chung một τ.

**P5. Trội không kéo theo khả thi.** Có x trội hiện trạng với mọi h mà vẫn không đạt tới được trong hệ thật, vì x lấy từ phản thực của một h giả định. Khi **ghi thẳng một trạng thái cố định** x, muốn chắc khả thi cần với *mọi* h ∈ V có một can thiệp i sao cho `R_h(i) = x`. Nếu dùng cùng một i cho mọi h thì đó chính là trạng thái xác định được tại i. Bảo đảm này chỉ chuyển sang hệ thật khi cơ chế thật thuộc V.

*Hệ quả này không áp dụng cho việc thực thi một can thiệp.* Nếu ta để chính hệ thống chạy, kết quả khác nhau theo cơ chế nhưng luôn là trạng thái thật, nên giữ mọi bất biến mà hệ vốn giữ, dù ta không biết trước kết quả. Ví dụ của Codex 92: hai cơ chế cho (1,1) và (2,2), cùng giữ `a = b`. Trong tập hành động đã đặc tả ở đây, can thiệp luôn thực thi được kiểu này là bù ngay bây giờ rồi để các bên chạy tiếp; bù trong quá khứ cần viết lại lịch sử.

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
| Certain answers, truy vấn nhất quán | Câu trả lời đúng ở mọi thế giới hoặc mọi cách sửa | Bộ dữ liệu | Không chọn đích | Ràng buộc | Không mô hình bên ghi | Có | Theo ràng buộc | Cho phần "nhất trí" |
| [Decision Region Determination](https://arxiv.org/abs/1402.5886) (AISTATS 2014) | Không phục hồi; chọn phép thử tới khi một quyết định đúng với mọi giả thuyết còn lại | Phép thử | Tuần tự | Tập giả thuyết, vùng quyết định, phép thử | Bảng kết quả phép thử | Có, vùng quyết định chồng lấn | Mọi giả thuyết còn lại nằm trong một vùng | Có, cho lối B ở mục 15 |
| [Robust baseline regret](https://arxiv.org/abs/1607.03842) (Petrik và cộng sự) | Không kém chính sách hiện có | Chính sách | Tối ưu | Tập bất định | MDP | Có: **cùng một mô hình ở hai vế** | Mô hình thật thuộc tập | **Có. Cùng nguyên lý với luật trội, "không sửa" là chính sách nền; họ tối đa mức cải thiện xấu nhất, ta lọc rồi lấy trung bình** |
| [Quyết định khi nhận dạng một phần](https://arxiv.org/abs/2312.17623) | Hành động hợp lý | Lựa chọn | Tối ưu | Tập nhận dạng | Thống kê | Có | Theo tiêu chí | Có, ở mức nguyên lý |
| [Value equivalence](https://arxiv.org/abs/2011.03506) | Kế hoạch đúng | Mô hình | Khi học | Hàm giá trị, chính sách | Học | Gộp mô hình tương đương | Theo tập đã chọn | Cho ý "không cần biết hết mô hình" |

**Đối thủ mạnh nhất tự ghép:** chép và chạy lại chọn lọc (RETRO, Ultraverse) + tập chương trình khớp nhật ký + lát cắt nhất quán + tối thiểu regret so với hiện trạng. Với miền hữu hạn và tài nguyên không giới hạn, **nó giải trọn bài toán tối ưu đã đặc tả**, khi biết lớp cơ chế, tập can thiệp và hàm mất mát. Nó không vượt được P4 và không tự tìm ra bất biến ẩn. Vì vậy:

- Luật trội, minimax và ý "không cần biết trạng thái" **không mới**.
- Chưa thấy bài nào ghép các phần này cho phục hồi sau lỗi agent. Đó là khác biệt về bài toán, không đủ để nhận mới về thuật toán.
- Phần có thể mới còn lại là *tính hiệu quả có chứng nhận* khi nhiều bước dùng chung một luật chưa biết. Phần này **chưa có**.

Mức đọc: STRATUS, DART, Robust baseline regret, RETRO, Ultraverse, recovery line, Decision Region Determination: đọc các mục phương pháp liên quan. CPR: trích đoạn ở vòng trước. Nhận dạng một phần: phần mở đầu và phát biểu định lý. Certain answers, value equivalence: tóm tắt. Không kết luận "chưa ai làm".

## 12. Experimental evidence

### 12.1 Xác nhận EXEC-26

Tiêu chí và hash khoá trước khi sinh dữ liệu (`supporting/stratus/CRITERIA_EXEC26.md`). 12 cơ chế mới, cùng họ luật với lúc phát triển. Mọi phương pháp chấm theo cùng đích R(0). Khoảng tin cậy lấy mẫu lại theo **cơ chế**.

| Phương pháp | Hư hại gỡ được % | Sửa sai % | Phá ô đúng (% hư hại gốc) | Nhóm bị hại | Ca vi phạm bất biến % | Xung đột giá trị bên nhận đơn đọc % | Hư hại gỡ được sau 30 sự kiện % |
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

"Đích của STRATUS" chỉ là điểm chụp, không phải toàn hệ STRATUS; ghi xen nằm ngoài giả định của họ. Cột "xung đột" chỉ so giá trị mà bên nhận đơn đọc giữa các nhóm có τ khác nhau. Nó **không** đo khả thi của trạng thái cuối; phép đo đó ở ngay dưới. Hàng ngẫu nhiên không tái lập đúng từng số. Chi phí tính toán chưa đo có đối chứng.

| Tiêu chí khoá | Kết quả |
|---|---|
| H1. Gỡ nhiều hơn "đọc–ghi, sớm nhất" | **Đạt:** +9,2 [3,8; 14,9]; 8 cơ chế hơn, 0 kém |
| H2. Không phá thêm quá 1 điểm ô đúng | **Đạt:** +0,1 [0,0; 0,3] |
| H3. Phá ít hơn một nghiệm ở cùng cổng | **Đạt:** −0,9 [−1,9; −0,1]; chưa phát hiện khác biệt về hư hại gỡ được, +0,5 [−0,4; 1,6] |
| H4. Hơn luật đa số | **Không đạt:** gỡ −0,6 [−1,0; −0,2], phá −0,1 [−0,3; 0,1] |
| H5. Chọn thời điểm bù hết dư địa | **Đạt:** tiên tri chỉ hơn 0,1 [0,0; 0,3] |
| H6. Xung đột giá trị đọc ≥ 50% ở bản theo thành phần, 0 ở nhóm đọc–ghi, và đề xuất vi phạm bất biến ≤ 1% | **Không đạt:** hai vế đầu đạt (74,2% và 0), vế cuối là 2,5% (6/240) |

**Vì sao H6 hỏng?** Ở cả 6 ca, chỉ thay riêng nhóm được chọn vào trạng thái đúng R(0) đã đủ gây một vi phạm. Truy nhân chứng cho *cả nhóm*: mọi thế giới mẫu cho đúng giá trị nhóm đó (1 đến 68 mẫu mỗi ca) đều có vi phạm bất biến. Luật trội vẫn chọn vì nó ít ô lệch hơn hiện trạng. Điều này khớp với P5; chưa tách được từng vi phạm do bên trong nhóm hay do biên giữa nhóm và phần còn lại.

**Phép kiểm dự đoán (thăm dò):** nếu lời giải thích đúng thì chỉ hành động khi cả nhóm nhất trí phải hết vi phạm. Kết quả: 0/240 vi phạm, và lợi thế so với bản sớm nhất giảm từ 9,2 còn 0,5 [0,0; 1,6] điểm. Đây là một chính sách cụ thể dựa trên mẫu, có phương án dự phòng. Nó không chứng minh mọi phương pháp an toàn đều mất chừng đó.

### 12.2 Kiểm toán sau xác nhận (thăm dò)

| Kiểm tra | Kết quả | Hệ quả |
|---|---|---|
| Trạng thái cuối của các nhóm đã sửa có bằng R(t) thật cho một t chung không? | Không bằng: theo thành phần 101/240; đồng ghi 77; đọc–ghi sớm nhất 87; đề xuất 83 | Nối nhóm qua phép đọc **không** bảo đảm cùng một can thiệp. Số này gồm cả ca sửa sai giá trị |
| Hoán vị ngẫu nhiên thứ tự mẫu, một lần | H1 9,2 và H4 −0,6 không đổi. **H3 còn −0,2 [−0,6; 0,1]** | "Một nghiệm" lấy mẫu đầu tiên, và mã xếp nhân chứng dựng có chủ đích trước mẫu ngẫu nhiên. H3 đạt về hình thức nhưng **không vững** |
| Chỉ dùng 120 mẫu ngẫu nhiên, như câu chữ khi khoá | H1 10,2 [4,2; 16,3]; H3 −0,6 [−1,4; −0,1]; H4 −0,6 [−0,9; −0,3]; đề xuất vi phạm 5 ca | Văn bản khoá ghi 120, mã khoá còn thêm nhân chứng. H1, H3 vẫn đạt; H4 và phần vi phạm của H6 vẫn không đạt. H2 chưa tính lại |
| Ký hiệu "chưa biết" | Mã chấm đúng; script chẩn đoán của mục 13.3 sai, đã sửa và chạy lại | Bảng 13.3 là số mới |

### 12.3 Kết quả trước đó còn giữ

EXEC-23 (khoá): sửa từng ô vi phạm bất biến ở 44/240 ca; phục hồi theo thành phần 0/240. Không vi phạm trên mẫu không có nghĩa rủi ro bằng không. Các kết quả âm của EXEC-12 và EXEC-15 giữ nguyên trong bản trước.

## 13. Ablation and causal attribution

### 13.1 Vì sao 51,9% thành 40,8%?

Quy nguyên nhân theo lý do từ chối đầu tiên gặp; các nguyên nhân có thể chồng nhau. Hai số đo trên **cùng 240 ca, cùng cách ghi**; chỉ bộ suy luận khác. Bản cũ (`mien`) chọn giải thích đơn giản nhất nên nhận cả ô chưa đủ bằng chứng. Bản sửa (`f5c`) giữ mọi giải thích trong lớp H.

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
| Tương tác | Thời điểm bù × suy luận: `mien` +6,4; `f5c` +8,9 | Hai cấu hình, chưa đủ để kết luận xu hướng |

Phần hư hại chưa gỡ (59,2% ở EXEC-23): khoảng 27 điểm do nhiều cơ chế trong H cùng khớp, 25 điểm do bên ghi nằm ngoài H, 7 điểm do phản thực đi vào vùng chưa từng thấy.

### 13.3 Lợi ích thật sự đến từ đâu?

Đếm theo **ô** (EXEC-26, 2.874 ô hư hại):

| Loại ô theo mẫu V | Đọc–ghi sớm nhất: đổi / đúng | Đề xuất: đổi / đúng / phá | Một nghiệm: đổi / đúng / phá |
|---|---|---|---|
| Mọi cơ chế nhất trí | 936 / 936 | 1.093 / 1.093 / 0 | 1.093 / 1.093 / 0 |
| Chắc sai, chưa rõ giá trị | 10 / 7 | 95 / 88 / 0 | 95 / 89 / 0 |
| Có thể đang đúng | 1 / 1 | 36 / 30 / 3 | 74 / 42 / 30 |
| Có cơ chế trả về "chưa biết" (dùng phương án dự phòng) | 129 / 109 | 129 / 109 / 4 | 129 / 109 / 4 |

- Hiệu số ô đúng giữa hai cách là 267, trong đó 157 là ô mà từng ô đã nhất trí. Đây là hiệu hai tổng, chưa phải đếm chuyển đổi từng cặp.
- Tính theo **nhóm** thì 8,7 trên 9,2 điểm nằm ở nhóm *chưa* nhất trí trọn vẹn, vì đề xuất và bản nhất trí chỉ khác nhau ở các nhóm đó. Biết gần hết một nhóm mà thiếu một ô là đủ để cách an toàn phải từ chối cả nhóm.
- Chênh 27 ô phá giữa hai cách ở hàng "có thể đang đúng" phụ thuộc thứ tự mẫu (mục 12.2), nên không dùng làm bằng chứng chính cho việc giữ tập.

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

**Câu hỏi chính sau EXEC-26:** làm sao sửa được nhóm chưa nhất trí mà vẫn chắc trạng thái tồn tại thật?

| Lối | Nội dung | Phản đối mạnh nhất |
|---|---|---|
| **A. Suy luận chặt có chứng nhận** | Tính chính xác cận regret khi một luật chưa biết lặp lại ở nhiều bước | Bộ giải tổng quát có thể tự đạt được; P4 vẫn chặn |
| **B. Chủ động lấy bằng chứng** | Thử một thao tác đảo ngược được để phân biệt cơ chế | Decision Region Determination đã giải cách chọn phép thử. Nếu có bản sao gọi được bên ghi thật thì chạy lại chọn lọc có thể là đủ |
| **C. Thực thi can thiệp thay vì ghi trạng thái** | Chọn hành động bù mà *mọi* kết quả có thể xảy ra đều chấp nhận được, rồi quan sát và quyết định tiếp | [Strong planning under partial observability](https://doi.org/10.1016/j.artint.2006.01.004) đã có đúng dạng bài này. Bù ngay bây giờ gỡ ít: 16,7% lúc đó, 43,2% sau 30 sự kiện, so với 62,2% của đề xuất |

**Đề xuất: làm một phép đo trần cho C trước khi thiết kế kiến trúc.** C tránh được đánh đổi ở P5 mà không cần biết trạng thái, và thay đúng cơ chế của STRATUS: phục hồi thành một chuỗi hành động có phản hồi, không phải một lần ghi. Nhưng **C chưa phải đóng góp**: cách đặt bài đã có. Phần còn phải tìm là cấu trúc riêng của lịch sử nhiều bên ghi, nơi một luật chưa biết lặp lại, giúp lập kế hoạch mà phương pháp chung không làm được.

Trước tiên phải đặc tả tập hành động ngoài "bù ngay": bù từng ô điều khiển riêng, chọn thứ tự, chờ bên khác chạy rồi mới bù tiếp, gọi lại một bên ghi. Nếu chỉ có "bù ngay" thì không có bài toán chính sách.

**Phép bác bỏ rẻ nhất, khoá trước khi chạy:** trên miền nhỏ hữu hạn, vét cạn mọi chính sách sâu 1–3 bước để biết trần. So với bù ngay, phương án đọc–ghi sớm nhất, strong planning, Decision Region Determination, giảm entropy và chạy lại chọn lọc, cùng quyền truy cập và chi phí.
- *Tiến khi:* chính sách tối ưu có dư địa rõ so với mọi đối chứng, và không vi phạm bất biến.
- *Dừng khi:* ngay cả chính sách tối ưu cũng không còn dư địa, hoặc một đối chứng đạt ngang.
- 36 cơ chế đã xem chỉ được dùng để phát triển.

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

- **Học được gì:** chọn thời điểm bù gần như hết dư địa trong họ luật này. Khi cơ chế chưa rõ, có đánh đổi giữa giảm sai lệch và giữ trạng thái khả thi, quan sát được giữa hai chính sách đã thử: lợi thế 9,2 điểm gần như mất hết khi chỉ hành động lúc mọi cơ chế mẫu nhất trí.
- **Hạn chế kiến trúc:** STRATUS có một đích cố định; bản trước của ta đổi đích theo khả năng xác định.
- **Cơ chế đã phát triển:** quyết định trên tập đích với hiện trạng làm nền (không đạt tiêu chí an toàn); ghép qua phép đọc với điều kiện K.
- **Khác công trình gần nhất:** luật quyết định cùng nguyên lý với Robust baseline regret. Phần khác là đối tượng (lịch sử nhiều bên ghi chưa biết mã) và điều kiện ghép.
- **Khoa học hay engineering:** tiến bộ về cách đặt bài toán và chẩn đoán. **Chưa có đóng góp thuật toán mới được xác lập.**

## 17. Independent reviewer assessment

Codex viết ở lượt phản biện 92 (phiên mới, không thấy trao đổi nội bộ), trước khi có các sửa đổi ở mục 9, 12.2, 13.3 và 15. Đây là mô phỏng phản biện, không phải bằng chứng về khả năng được nhận.

> Bài toán phục hồi nhiều bên ghi với cơ chế chưa biết có giá trị và được đặt rõ hơn khi cố định R(0). Kết quả xác nhận cho thấy lợi ích của việc mở rộng quyết định, nhưng chưa chứng minh ưu thế của luật trội. Chỉ số xung đột hiện tại chưa đo được khả thi toàn cục. P3 cần giới hạn phạm vi, còn hệ quả P5 bỏ sót can thiệp an toàn có kết quả chưa xác định. Sai khác về TOP và quy mô mẫu cần được kiểm toán trước khi dùng kết quả xác nhận. Đóng góp hiện tại chủ yếu là formulation và chẩn đoán thực nghiệm trong một môi trường tự dựng. Tôi chưa đề nghị nhận ở main track khi chưa có cơ chế mới vượt đối thủ quyết định dưới bất định và thiết kế thực nghiệm chủ động.

**Claude xử lý:** nhận và sửa P1, P3, P5, cột xung đột, bảng công trình gần nhất, hướng tiếp theo. Mã chấm không sai ký hiệu như nghi ngờ; script chẩn đoán thì có. Kiểm thêm theo gợi ý về thứ tự mẫu cho thấy H3 không vững. Lượt 93 kiểm phần sửa: số khớp; các câu quá mức về nguyên nhân H6, P3, P5 và lối C đã hạ.
