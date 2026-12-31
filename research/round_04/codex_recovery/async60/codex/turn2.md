Đánh giá tĩnh từ các file được giao; tôi không chạy mã. **Không thấy lỗi đúng đắn cốt lõi** ở IHS hay SCR, nhưng có vài giới hạn và một chỗ diễn đạt chưa chính xác.

1. **`obs60.py`: mã hóa và IHS — đúng dưới giả định allow là singleton.**  
   [`obs60.py:15–22`]( /home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async60/obs60.py:15 ) đặt ít nhất một và nhiều nhất một lựa chọn cho mỗi nút trong mỗi bản sao; cùng selector nối factual với phản thực bên trong bản sao, selector của hai bản sao độc lập. Với `allow={v}`, [`:28–29`]( /home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async60/obs60.py:28 ) cũng mã hóa đúng Safe và ¬Safe.

   Mô hình SAT tùy ý **không làm mất tối ưu**: mỗi `D` thu được là một ràng buộc cần thiết cho mọi tập log hợp lệ. Khi SAT trả UNSAT, tập hitting set nhỏ nhất của các `D` đã gặp vừa hợp lệ vừa có kích thước tối ưu. Mỗi `D` mới rời tập `S` hiện tại nên khác mọi `D` cũ; hữu hạn tập con của `cand` bảo đảm dừng. `D=∅` đúng là chứng chỉ không tập con nào của `cand` phân biệt được cặp Safe/Unsafe đó. Căn cứ: [`obs60.py:37–47`]( /home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async60/obs60.py:37 ).

   **Giới hạn hợp đồng:** nếu `allow` có nhiều phần tử, dòng 28 lỗi unpack và dòng 29 chỉ lấy một phần tử tùy ý. Sửa tối thiểu: assert singleton hoặc mã hóa đầy đủ phủ định của phép thuộc tập.

2. **`brute_min` — đúng và độc lập với mã SAT.**  
   [`obs60.py:48–60`]( /home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async60/obs60.py:48 ) vét mọi vector lựa chọn, chạy factual và phản thực với cùng vector, gán nhãn từ giá trị phản thực rồi nhóm theo `tuple(y[h] for h in S)`. `setdefault` phát hiện đúng khi một khóa factual có cả hai nhãn. Đây là oracle độc lập với `encode`/IHS.

   Trường hợp `W` rỗng cho kết quả 0 do tính chất đúng-vacuously; vòng kiểm thử đã loại trường hợp đó ở dòng 67. Nếu hàm được gọi độc lập, sửa tối thiểu là trả sentinel “không có thế giới nhất quán” hoặc ghi rõ quy ước vacuous.

3. **`act60.py`: nới lỏng và lá — lập luận đúng; câu “U=Z” cần chính xác hơn.**  
   [`act60.py:20–33`]( /home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async60/act60.py:20 ) dùng miền `F` là siêu tập các giá trị khả dĩ. Nếu mọi tổ hợp trong miền cha lớn hơn đều cho cùng giá trị, thì mọi tổ hợp khả thi thật cũng vậy. Tương quan bị bỏ qua chỉ có thể làm nới lỏng rộng hơn, không thể tạo forced value sai.

   Lá đúng khi mọi nút `Z` **đã được gán hoặc suy ra forced**, rồi các lựa chọn tương thích với giá trị factual đầy đủ tạo thành tích Descartes. Nhưng `len(sigma)` ở dòng 49 chỉ đếm gán nhánh tường minh; nó có thể nhỏ hơn `|Z|`. Ví dụ `p∈{0,1}`, `h` chọn giữa `copy(p)` và `0`, quan sát `q=copy(h)=0`: sau nhánh `p=0`, `h=0` bị forced, nên `Z={p,h}` nhưng chỉ một nút nằm trong `sigma`. Sửa tối thiểu: trong THEORY60 dòng 16 đổi “U=Z” thành “mọi nút Z được gán hoặc forced”; báo riêng số forced và số gán nhánh. Căn cứ phần kiểm tra lá: [`act60.py:49–57`]( /home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async60/act60.py:49 ).

4. **`scale60.py`: so sánh công bằng ở mức cùng instance, chưa đủ để khái quát hiệu năng.**  
   Mỗi vòng dùng cùng `C,Cp,obs,req` cho hai phương pháp; thời gian tính gồm `solve` và mã hóa SAT, so với `scr` gồm `prep`/AC, nới lỏng và inner solver. Sinh dữ liệu nằm ngoài hai vùng đo. Tuy vậy benchmark dùng DAG ngẫu nhiên thưa, fan-in nhỏ, chỉ 30–60 nút; SAT có thể quá dễ. Thêm nữa SCR được biết `fam` để dùng `karr` hoặc `bounds`, còn SAT tổng quát: bất cân xứng này có lợi cho SCR. Mã không có log kết quả đính kèm, phân phối thời gian, timeout hay phân tích theo Safe/Unsafe, nên các con số trong [`THEORY60.md:18–19`]( /home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async60/THEORY60.md:18 ) chưa thể kiểm chứng độc lập từ phần được giao.

   Kết luận có thể đảo trong miền **nhiều truy vấn Safe, SAT phải chứng minh UNSAT khó, còn SCR chứng nhận ở gốc** nhờ miền affine/monotone chính xác; cần benchmark riêng để xác nhận. Kết luận hiện tại chỉ đứng cho phân phối đã mã hóa trong [`scale60.py:9–20`]( /home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async60/scale60.py:9 ).

5. **Tính mới — chưa đủ căn cứ để tuyên bố mới.**  
   MINLOG là chọn tập thuộc tính phân biệt mọi cặp đối tượng trái nhãn, tức dạng test cover/hitting set với vũ trụ cặp thế giới được biểu diễn ngầm; IHS là lược đồ giải hitting set ngầm quen thuộc. Chọn cảm biến để phân biệt chạy lỗi/bình thường và diagnosability của DES gần về mục tiêu quan sát, còn probe chủ động khác vì nó can thiệp/chọn thí nghiệm. Sampath et al. (1995) được nêu nhưng không có nội dung hay bibliography trong tài liệu được giao, nên tôi không xác nhận được công trình đó đã giải bài toán chọn tập cảm biến tối thiểu hay chưa.

   Với biểu diễn mạch hiện tại, phát biểu quyết định “tồn tại `S` cỡ ≤k sao cho với mọi cặp thế giới…” cho **membership Σ₂P**; chưa có hardness trong THEORY60. Tài liệu được giao không đủ để xác nhận có kết quả Σ₂-completeness tương tự. Giới hạn quan sát thụ động ở dòng [`THEORY60.md:44–47`]( /home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async60/THEORY60.md:44 ) gần như hệ quả định nghĩa: cặp trái nhãn nhưng giống nhau trên mọi `cand` chứng minh không log thụ động nào phân biệt được. Nên trình bày nó như chứng chỉ bất khả cho từng instance; tính mới cần dựa vào hardness, đặc trưng cấu trúc hoặc lợi ích thực nghiệm, không dựa riêng vào nhận xét này.

Không tạo nhật ký Markdown vì yêu cầu lượt này cấm sửa file.
rc 0
