# Phép thử tiền đề cho nhánh kiến trúc · viết trước khi chạy (26/12/2026)
Thăm dò. Chạy SAU khi E2 và nhánh S xong. Không sửa file E2.
**P1 (giao thức truyền):** n = 256 câu E2, giữ nguyên kết quả đọc. Chính: O − B1 (dư địa của việc mở nguồn), Sub_EM và khớp chặt.
- O − B1 ≥ +3 điểm và cận dưới CI95 > 0 → việc mở nguồn có dư địa; khi đó W ngang O (trong 1 điểm) thì cửa sổ cố định là đủ, không cần cơ chế thích nghi.
- Cận trên CI95 của O − B1 < +3 → bỏ hướng "mở rộng nguồn" ở dữ liệu tự nhiên này.
**P2 (hỏi nhiều ứng viên một lượt):** n = 40. Tiền đề của CLB giữ khi b=4 thua b=1 không quá 10 điểm và ứng viên giả bị gán giá trị ≤ 15%. Không đạt → CLB phải hỏi riêng từng ứng viên, lợi thế chi phí mất.
**P3 (dư địa của CLB, đọc tay trên E2):** tỉ lệ TỔNG số câu mà A sai và nguyên nhân là chốt sai thực thể/ứng viên trong khi ứng viên đúng có trong tài liệu. < 3% ở cả hai tập → không đánh giá CLB trên hai tập này; chỉ tiếp tục nếu có một tập công khai khác nơi lỗi này thường gặp.

**Sửa sau Codex lượt 15 và sau khi đọc tay 13 câu sai của E2 (44 câu đầu); chưa chạy phép thử nào:**
- P1: so O − Q và W − Q (cùng bỏ trường answer) thay cho O − B1. Muốn nói W tương đương O phải có CI95 nằm trong ±3 điểm.
- P2: báo số dòng thiếu; kiểm tay nhãn; yêu cầu cận dưới CI95 của (b=4 − b=1) ≥ −10 điểm. Hạ ưu tiên.
- **P4 (ưu tiên 1): agent đọc có giấu mơ hồ không.** 60 câu đầu E2, cùng truy vấn, prompt trả danh sách. Đi tiếp khi recall đoạn vàng tăng ≥ +8 điểm, cận dưới CI95 > 0, và nhiễu tăng không quá 2 lần. Tăng ≤ +3 → bỏ giả thuyết. Đây là đo khâu truyền, CHƯA phải điểm cuối; đạt thì mới chạy end-to-end so với B1.
- Lưu ý: 44 câu đầu đã được đọc nên giả thuyết P4 có thể khớp quá với chúng; báo riêng câu 45–60.

**Sửa sau Codex lượt 16; chưa chạy:** P4 chạy trên câu 60–119 của E2 (chưa ai đọc khi lập giả thuyết; câu 45–60 bỏ). Mỗi mảnh trích gán cho đúng một đoạn; hai nhánh đếm nhiễu cùng đơn vị (đoạn); chịu JSON bị cắt; 1024 token. Nếu đạt: chạy 2×2 (danh sách × tiêu đề nguồn) tới điểm cuối, so với B1f, trên câu mới, có phân tầng theo có/không đối tượng cạnh tranh.

**P5 (thêm 26/12/2026, sau khi xem A của E2 ở 85 câu, TRƯỚC khi có bất kỳ kết quả nhánh B1 nào; không sửa E2/B1/P4):**
- P5a: trên nhánh B1, tỉ lệ câu có ≥2 lượt đứng liên tiếp (định nghĩa trong stall.py), B1f sai, G đúng. < 3% → bỏ hướng "đổi cách đọc khi bế tắc" trên hai tập này. Báo riêng câu 86–256 (chưa đọc).
- P5b: chỉ khi P5a đạt. Câu mới, agent đọc temperature 0,7. Số câu bế tắc giảm hơn một nửa → hiện tượng do cấu hình, bỏ.

**Sửa P5 sau Codex lượt 18 (E2 ở 91 câu; B1 CHƯA bắt đầu; ngưỡng 3% giữ nguyên):**
- P5a: "lượt" = truy vấn. Câu chưa xem là từ 92 trở đi, không phải 86. Báo riêng phần này, từng tập, cả Sub_EM và strict, kèm CI95 Wilson. Nhãn kiểm mù, điểm chính thức vẫn báo.
- P5b: chạy temperature 0 và 0,7 trên CÙNG các câu mới, nhiều seed; chốt n trước khi chạy; so tỉ lệ kèm CI và số câu cứu ròng. Giảm hơn một nửa → hiện tượng phần lớn do cấu hình; ngừng ưu tiên S, chưa coi là bằng chứng không có lợi ích.

**P6 (thêm 26/12/2026 khi E2 ở 98 câu, B1 chưa bắt đầu; CPU):** trên B1, tỉ lệ câu B1f sai, G đúng, và có khuyết tật P-1 sửa được (câu trích không mang từ nào của tên chủ thể và truy vấn cũng không nhắc; hoặc trigger.py báo tên cùng khớp chưa xuất hiện). < 3% → bỏ P-1 trên hai tập này. Báo CI95 Wilson, từng tập, riêng câu 99–256.

**Ghi chú P6 sau Codex lượt 20 (E2 ở khoảng 102 câu, B1 chưa bắt đầu):** ngưỡng 3% giữ nguyên nhưng kết quả chỉ dùng để HẠ ưu tiên P-1, không bác bỏ, vì P6 không thấy câu G sai. Báo thêm tỉ lệ báo nhầm: khuyết tật xuất hiện ở câu B1f đúng.

**Phép can thiệp nhỏ (micro.py, viết khi E2 ở ~112 câu, trước B1 và P4; thăm dò, không đổi thứ tự khoá):** chạy sau P4. M1 phân biệt lỗi do truy vấn, do giao thức đọc hay do khả năng agent đọc trên 4 ca. M2 đo gắn chủ thể so với gốc và so với tiền tố trung tính trên mọi câu có câu trích mất chủ thể (36 câu trong 100 câu đầu), báo cả thắng và thua. Các câu này đã được xem: kết quả chỉ dùng để chọn cơ chế, không dùng làm bằng chứng hiệu quả.

**P7 (viết 26/12/2026, E2 ở ~124 câu, chưa chạy; sau micro.py): PARSER đã sửa lỗi unknown ở 112K, 24 câu 2Wiki khác câu E2 (seed 7), tối đa 4 giờ.** Đây là tập test của bài nên chỉ dùng thăm dò. Phát lại: mỗi truy vấn chỉ đọc top-k% chunk theo BM25, đếm lượt trích đoạn vàng còn giữ.
- BM25 đọc 25% mà giữ ≥ 98% → truy hồi đơn giản đã đủ; "phân bổ lượt đọc" KHÔNG có đóng góp phương pháp trên dữ liệu này, chỉ là baseline phải thắng; muốn theo C/D phải có tập mà khớp từ không đủ.
- BM25 đọc 50% mà giữ < 95%, và im lặng ≥ 70% → có dư địa cho dự đoán giá trị lượt đọc; làm tiếp C/D.
- Ở giữa, hoặc dưới 30 lượt trích vàng → chưa kết luận.
Giới hạn: phát lại giữ nguyên truy vấn, không biết lead sẽ hỏi gì nếu thiếu bằng chứng; báo CI theo câu.

**P7 bổ sung (khai báo 26/12/2026, trước khi P7 chạy; KHÔNG thay tiêu chí P7 ở trên, chỉ thăm dò).** `p7_supp.py p7` và `norag.py p7`: ngân sách 1/5/10/25/50/75/100% (đọc thực ⌈f·n⌉); BM25 chunk, BM25 đoạn, phần dư, ngẫu nhiên, oracle, và ngưỡng thích nghi. Báo cả đường cong, không chọn một điểm để tuyên bố. Chỉ số: lượt trích vàng, đoạn vàng duy nhất, đoạn vàng bắc cầu (tiêu đề không nằm trong câu hỏi), số câu đủ bằng chứng, prefill lạnh và ấm. Diễn giải tiêu chí khoá "BM25 25% giữ ≥98%": chỉ nói đọc hết là thừa và BM25 là baseline mạnh; không tự nó chứng minh C/D hết đóng góp.

**P8 (khai báo 26/12/2026, chưa chạy; xếp sau P7).** Vòng khép kín, cùng lead/prompt/seed với B1, chỉ đổi thứ công cụ trả về. R5 = không reader, đưa thẳng 5 đoạn BM25. RA = chỉ đọc chunk có đoạn chưa gửi ≥0,7 điểm đầu + sổ nguồn. k=5 và 0,7 chốt khi đã xem trace của 140 câu đầu; tập xác nhận là các câu E2 thứ 141–256 (116 câu), mọi câu chỉ để tham khảo. Đích chính: chênh Sub_EM ghép cặp với B1, CI95 bootstrap; báo kèm strict và từng tập.
- R5 có cận dưới CI > −5 → trên HQA/2Wiki reader không cần thiết; C và D KHÔNG được đánh giá hay tuyên bố trên hai tập này nữa.
- R5 kém ≥5 điểm và cận trên CI < 0 → reader có giá trị ngoài độ phủ; RA là ứng viên thật của C.
- RA chỉ được giữ nếu cận dưới CI so B1 > −5 VÀ hơn R5 về độ đúng (chênh > 0, p<0,05 dấu). RA ngang B1 nhưng không hơn R5 → bỏ RA.
- Còn lại → chưa kết luận (116 câu, sai số ~±8 điểm; biết trước là yếu).

**P8, sửa trước khi chạy (26/12/2026, theo Codex lượt 25; ngưỡng không đổi).** R5 trả đúng 5 đoạn chưa đưa (bản đầu có thể trả 10). Báo thêm: điểm chỉ dùng thẻ answer (bộ chấm gốc dùng đáp án vàng để chọn giữa hai câu trả lời), số câu được cứu như vậy, context_full, kiểm định dấu RA–R5, từng tập. Nếu đổi cách chấm làm đảo quyết định → chưa kết luận. Phải đủ 116 câu xác nhận. Kết luận chỉ áp dụng cho hỗn hợp HQA+2Wiki đã thử.

**Sửa mã sau audit (26/12/2026, trước khi P4, micro, P7, P8 chạy; KHÔNG đổi ngưỡng, prompt hay cấu hình sinh).** p7_supp.py: chế độ P7 tách sai kho đoạn (607 thay vì 19.200), đã sửa. common.gen: thử lại khi mất kết nối, ghi số token thật vào calls_meta.jsonl. p7_long.py: lưu thêm trace. p8: khoá đúng 116 câu, chặn phán quyết khi thiếu mẫu, chấm bằng cách tách đáp án của mã gốc, báo thêm điểm "không trả lời = sai". P4 báo thêm bản gán đoạn chặt (`audit/p4_recheck.py`); nếu hai cách gán cho quyết định khác nhau → chưa kết luận.

**Ràng buộc diễn giải P8 (26/12/2026, trước khi P8 chạy; ngưỡng không đổi).** Mọi nhánh chạy với presence_penalty 1,5 của Ollama và reader temperature 0, khác bài gốc. Nếu phép thử độ nhạy đạt S1 (reader phủ cao hơn ≥3 điểm ở cấu hình gốc) thì P8 không được dùng để kết luận reader không cần thiết; phải chạy B1 và R5 ở cấu hình gốc trên câu xác nhận trước.
