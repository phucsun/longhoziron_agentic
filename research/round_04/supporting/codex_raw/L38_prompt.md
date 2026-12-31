Bạn là người soát mã độc lập. Không sửa file, không gọi tác nhân khác, không gọi Ollama hay chạy lệnh cần GPU (một thí nghiệm khác đang chạy). Trả lời tiếng Việt, ngắn.
Nhiệm vụ: soát BẢN HIỆN TẠI của hai thí nghiệm sắp chạy, tập trung vào các sửa đổi sau lần soát trước (lượt 36), trong research/round_04/supporting/:
- cfgx/cfgx.py, cfgx/CRITERIA.md, cfgx/test_cfgx.py (X1: tương tác phương pháp × cấu hình, nhiễu nền, đảo hạng)
- recov/recov.py, recov/CRITERIA.md, recov/test_recov.py (X2: sáu hành động tra cứu cùng số đoạn, dư địa, chính sách ngoài mẫu, lưu thứ tự đầy đủ)
- queue_x.sh (chờ P9, chạy X2 rồi X1, không phân tích khi bước trước hỏng)
- p9/p9.py: cách X2 dùng scores, items, parse_sub, sub_prompt; bản vá tên có dấu trong khâu chấm P9
- audit/truncation_e2.py, audit/fidelity_e2.py, runtime_manifests/make_manifest.py
Câu hỏi: (1) còn lỗi nào đổi được kết luận, làm hỏng lượt chạy, hay lệch CRITERIA.md? (2) rò rỉ đáp án vàng vào lựa chọn chính sách? (3) phán quyết có thể in ra khi dữ liệu thiếu? (4) test có thực sự bắt được lỗi hay chỉ lặp lại mã? 
Mỗi lỗi: mức CRITICAL/MAJOR/MINOR, file:dòng, cách tái hiện, sửa tối thiểu. Nói rõ "chưa thấy lỗi" nếu có căn cứ. Ghi điều bạn chưa kiểm được.
