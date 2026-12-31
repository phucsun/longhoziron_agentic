Bạn là phản biện độc lập, kiểm lại phần sửa. Chỉ đọc trong research/round_04. Không sửa file, không gọi model/GPU, không gọi tác nhân khác, không mở tập xác nhận hay reserve.json. Được chạy script không gọi model.
Lượt trước bạn nêu các lỗi trong codex_raw/L55_answer.md. Kiểm phần đã sửa:
1. supporting/close/an_dev1.py (hàm cover), supporting/verify/an_dev2.py (cover, policy R1/R1s, route, kiểm hợp lệ), CRITERIA_DEV2.md bản 3, queue_dev2.sh, actions/loop.py (nhánh T5-last), actions/an_ax.py. Tự tạo ca giả để tìm lỗi còn lại, nhất là: độ phủ khi looked['at']=0, khi first=null, quy tắc route mâu thuẫn, T5-last khi đáp án dự kiến rỗng hoặc dài.
2. research/round_04/43_verify_before_accept.md: đối chiếu số với supporting/verify/simple.txt, dense.txt, cues.txt, prov.txt, name_gap*.json, plan_gap*.json, arch_pilot P4. Câu nào vẫn vượt bằng chứng?
Chỉ nêu lỗi có thể đổi kết luận, kèm cách tái hiện và sửa tối thiểu. Nếu không thấy thì nói rõ đã kiểm gì. Trả lời tiếng Việt, dưới 400 từ.
