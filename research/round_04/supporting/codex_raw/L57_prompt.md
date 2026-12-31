Bạn là phản biện độc lập. Chỉ đọc trong research/round_04. Không sửa file, không gọi model/GPU, không gọi tác nhân khác, không mở tập xác nhận hay reserve.json.
Kết luận của research/round_04/43_verify_before_accept.md vừa đổi: "lập danh sách mắt xích từ câu hỏi trước khi thấy bằng chứng giúp model 4B phát hiện thiếu 79/83, báo nhầm 22/83; LLM biết CÓ thiếu, BM25 theo cầu nối biết TRA Ở ĐÂU". Dữ liệu: supporting/verify/plan2.py, an_plan2.py, plan2_83.txt, cache_plan2P.jsonl, cache_plan2G.jsonl, plan_gap.py, gate_real.py, queue_gate.sh.
1. Tính lại độc lập các số 83 câu. Phát hiện 79/83 có tầm thường không: ví dụ chỉ vì trạng thái thiếu có ít mảnh hơn, vì kế hoạch luôn dài hơn số mảnh, hoặc vì một luật đếm không cần LLM (số mảnh < số bước, hay < 3) cũng đạt vậy? Chạy đúng các đối chứng tầm thường đó.
2. 83 câu là phần đã xong của 100: có thiên lệch không?
3. gate_real.py có rò nhãn vàng, so sánh sai, hay ghép chính sách không hợp lệ không?
4. Câu nào trong tài liệu vượt bằng chứng?
Nêu lỗi có thể đổi kết luận, cách tái hiện, sửa tối thiểu. Tiếng Việt, dưới 450 từ.
