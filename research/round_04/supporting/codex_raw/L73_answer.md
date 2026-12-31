## 1. FUT-1 — chưa nên chạy nguyên bản

**[Đã kiểm]** Chưa chạy. Tôi chỉ đọc mã và tiêu chí, không sửa tệp. `solve` và cách dùng chung bộ nhớ giữa năm tương lai đúng với thiết kế. Không thấy lộ trực tiếp nhãn hay sự kiện tương lai cho bộ ghi.

**[Suy luận]** Có năm vấn đề có thể đổi kết luận.

| Vấn đề | Sửa tối thiểu trước khi chạy |
|---|---|
| `split()` đếm từ. Có thể lưu cả 28 báo cáo bằng 28 chuỗi dạng `R123:A:1:X:Y`. CARE60 chưa chắc chịu áp lực dung lượng. | Giữ phép thử lời nhắc, thêm ngân sách token thực và đối chứng mã hóa ngắn theo mẫu. |
| `RULE` đã nhắc việc rút báo cáo cho GOAL. Đối chứng này có thể tự phòng ngừa. | Bỏ phần nhắc rút ở bước ghi GOAL, giữ quy tắc thứ hạng. Giữ nguyên bước đọc. |
| `bm25` thực chất cộng IDF theo hiện diện. Truy hồi một lượt khó tìm nhánh thay thế dài ba chặng. | Thêm LOG tuần tự 3×4, dùng thực thể vừa tìm để truy hồi tiếp. Đo độ phủ chứng cứ vàng. |
| `rev1` luôn cần nhánh phụ dài, `rev3` chỉ đổi cạnh cuối, `pres2` luôn giữ nguyên. Vị trí và loại can thiệp bị trộn. | Hoán đổi vị trí nguồn dự phòng giữa các thế giới. Báo riêng từng chặng. |
| CARE/LOG được tuyên bố đủ bằng điểm ước lượng trên 16 thế giới. Không kiểm tra mất năng lực ở nhóm giữ. | Muốn kết luận tương đương, yêu cầu cận trên của RAW−đối chứng ≤10 ở cả hai nhóm. Nếu thiếu lực thống kê, ghi chưa kết luận. |

**[Đã kiểm]** `build=m` giữ tham chiếu đến bộ đếm tiếp tục tăng khi trả lời. LOG lại thiếu chi phí xây GOAL. Cần tách chi phí ghi, đọc và tra lại.

**[Suy luận]** Bổ sung đối chứng quan trọng nhất là bộ ghi giữ hai ứng viên cao nhất mỗi khóa cùng ID nguồn. Nếu nó giải được bài trong ngân sách, FUT-1 chỉ phát hiện điểm yếu lời nhắc. Khóa bản tiêu chí sửa đổi riêng trước khi chạy.

## 2. GROUND-1 — đạt ngưỡng hẹp, chưa thắng bài toán

**[Đã kiểm]** Từ JSON, JOIN-T1 đạt 45/48, CITE-T1 38/48, FULL-plain 48/48 ở nhóm đủ. Chênh lệch +14,6 điểm [8,3; 20,8] đạt tiêu chí. Sáu lỗi chênh lệch nằm ở homonym, đều trả thêm một sông. Loại điều kiện ấy, chênh lệch còn **1/40 = 2,5 điểm**.

FULL-plain chỉ đúng 1/8 ở conflict. Gộp đều 80 mẫu, JOIN-T1 đúng 77, FULL-plain 73, CITE-T1 70. JOIN dùng trung bình 3.058 token đầu ra so với 129 của FULL-plain.

**[Đã kiểm]** Có ba lỗ hổng mã.

- `score` coi mọi câu không chứa tên sông trong danh sách là từ chối, bỏ qua biến `none` đã tính. Tuy nhiên cả 24 phản hồi FULL-plain thiếu căn cứ đều thực sự biểu thị thiếu thông tin, JOIN/CITE-T1 đều trả NONE.
- `cite` bỏ phần STEPS khi chấm. JOIN cũng không kiểm chứng dòng trích với câu gốc. Chưa đo tính có căn cứ của đáp án đúng.
- `join1` hợp nhất bí danh trước khi lọc phủ định/thời gian. Không thấy bí danh bị phủ định hoặc hết hiệu lực trong T1 Haiku, nên chưa thấy lỗi này đảo kết quả.

**[Suy luận]** Giữ kết luận đã khóa. Thử CITE-T1 với quy tắc phân biệt người trùng tên trước khi xét mâu thuẫn, thêm PLAIN-T1. Chưa thể quy nhân quả cho lời nhắc. **[Chưa xác minh]** Opus và tính đúng của `canon` ngoài phạm vi tệp giao.

## 3. Phản biện và phương pháp đề xuất

**[Đã kiểm]** C1 gặp tiền lệ trực tiếp. Execution Lineage § về phụ thuộc đã giới hạn đầu vào từng nút. Tether theo dõi phiên bản và thu hồi khi đọc. 2612.12564 đã so thu hồi dây chuyền, sàng lọc và tái sinh. DeepRewind thực sự chặn cam kết. π-CoT cung cấp cả ba loại thông tin ở bước cuối ngay cả khi có nghiệm.

**[Suy luận]** C1 còn lỗi sâu hơn. Việc chọn tiền đề, sinh truy vấn và quyết định dừng đều có thể truyền ảnh hưởng nguồn bị rút. Giới hạn ngữ cảnh chỉ bảo đảm phụ thuộc dữ liệu khai báo. Dùng C1 làm điều kiện thực thi.

**[Đã kiểm]** UMA dùng chung tập câu hỏi trên nhiều quỹ đạo nhớ. Memory-R2 chạy lại các thao tác từ cùng trạng thái trước phiên. Supersede đã thưởng giá trị hiện hành và phạt giá trị cũ. Vì vậy C2 thuần túy rất dễ bị hấp thụ thành câu hỏi giả định của UMA.

### Chọn C2 kết hợp L72-1 — nén trạng thái theo chi phí phục hồi

**[Suy luận]** Bỏ dự báo kết quả tìm kiếm. Thay bộ ghi đè của MemAgent bằng bộ chọn các kết quả trung gian có thể tái sử dụng trên DAG dẫn xuất đã quan sát.

\[
\min_{|M|\le B}\;
\mathbb E_F\left[
\min_{P\in\mathcal P(G-F)}
c(P\setminus V_F(M))
\right].
\]

\(V_F(M)\) là phần lưu còn hợp lệ sau can thiệp. Chỉ cho phép tính lại từ dữ liệu còn giữ hoặc nguồn được phép đọc lại có tính phí. Phạt hữu hạn nếu thất bại, ràng buộc độ chính xác khi không can thiệp.

Thuật toán cụ thể:

1. Mỗi đoạn sinh các dẫn xuất thay thế, kèm phiên bản và chi phí.
2. Với mỗi kịch bản rút đơn, tính kế hoạch hợp lệ rẻ nhất trên trạng thái hiện có.
3. Chọn **nhóm nút bổ sung lẫn nhau** để lưu bằng tối ưu nguyên trên các kịch bản, sinh thêm kịch bản vi phạm theo nhu cầu khi dùng minimax.
4. Sau rút, thực thi lại phần thiếu của kế hoạch rẻ nhất.

Điểm khác UMA + Memory-R2 + Tether là phép tối ưu đồng thời **giữ gì và tính lại gì**, chia sẻ chi phí giữa các chứng minh. Không cần gọi LLM lại cho từng nhánh nếu đồ thị đã đủ. Đổi lại, tối ưu tổ hợp có thể đắt. Đường chứng minh rời nhau chưa tính chi phí tái sử dụng.

**[Suy luận — chứng minh được]** Xét chuỗi \(n\) cổng, mỗi cổng bình thường trả 0, khi rút nguồn chính thì trả bit dự phòng \(b_i\). Đáp án là XOR các cổng. Không rút cần 0 bit. Rút tùy ý một nguồn phải trả \(b_i\), nên trạng thái chính xác cần ít nhất \(n\) bit bằng nguyên lý pigeonhole, nếu không đọc lại. Với sai số trung bình \(\epsilon\) trên bit độc lập đều, cận dưới là \(n[1-H_2(\epsilon)]\). Đây là phép quy về INDEX cổ điển. Giá trị mới cần nằm ở cận đánh đổi dung lượng–chi phí phục hồi và thuật toán đạt cận trên lớp đồ thị xác định.

**Đối chứng giết rẻ nhất:** top-2 mỗi khóa + Tether + tính lại lười, cùng ngân sách byte và lượt đọc. Nếu ngang bộ tối ưu trên cả DAG có chia sẻ và chi phí không đều, bỏ hướng này. **[Chưa xác minh]** Tính mới so với nghiên cứu materialized-view selection và checkpointing.

## 4. Tám câu chốt

(a) **[Suy luận]** Giữ nối song song làm thành phần, hạ ưu tiên đóng góp chính.  
(b) **[Chưa xác minh]** Chưa biết lỗi biểu diễn chiếm bao nhiêu trên dữ liệu tự nhiên.  
(c) **[Suy luận]** Có cơ hội nếu đo được chứng minh còn hợp lệ sau rút.  
(d) **[Đã kiểm]** Theo dõi phụ thuộc, thu hồi và học cập nhật đều đã có tiền lệ mạnh.  
(e) **[Suy luận]** Cải tiến trực tiếp bộ ghi đè MemAgent.  
(f) **[Suy luận]** Tối ưu lưu và tính lại trên nhiều kịch bản dùng chung trạng thái.  
(g) **[Chưa xác minh]** Lợi thế dự kiến là giảm chi phí phục hồi khi đọc lại đắt.  
(h) **[Suy luận]** Chọn C2 + L72-1, thử đối chứng top-2 trước khi đầu tư huấn luyện.