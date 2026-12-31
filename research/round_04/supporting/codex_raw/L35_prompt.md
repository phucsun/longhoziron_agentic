Bạn là người phản biện độc lập, phiên mới. Chỉ đọc file. Không sửa, không gọi tác nhân khác, không gọi server Ollama (đang chạy thí nghiệm). Có thể chạy python đọc-chỉ nếu sandbox cho phép.
Thư mục: research/round_04/supporting/. Bối cảnh: các thí nghiệm E2, B1, P4, P7, P8, sensitivity, P9 đã khoá, KHÔNG được đề nghị sửa chúng. Ta thêm hai thí nghiệm bổ sung CHƯA CHẠY, chạy sau P9.
Đọc trực tiếp mã: cfgx/{CRITERIA.md,cfgx.py,test_cfgx.py}, recov/{CRITERIA.md,recov.py,test_recov.py}, runtime_manifests/{make_manifest.py,E2.json,sensitivity.json}, cùng các file chúng import (sensitivity/sens.py, arch_pilot/p8_closed.py, p9/p9.py, parser_pilot/run.py).
Tìm lỗi CÓ THỂ ĐỔI KẾT LUẬN, kèm file:dòng, cách tái hiện, sửa tối thiểu:
1. cfgx: hiệu ứng chính/tương tác tính đúng chưa; so khớp PARSER c0,c1 lần 1 (từ sensitivity) với lần 2 ở đây có thật cùng cấu hình, cùng luồng không; R5 ở đây có khớp p8_closed; mục "nhiễu nền" có dùng đúng không; 24 câu nói được gì.
2. recov: có rò đáp án vàng vào lựa chọn không; nhóm khi chia phần; so sánh có cùng ngân sách không; hoà điểm; oracle; điều kiện "chỉ truy vấn BM25 top-5 hụt" có làm thiên lệch chống B không và có cần báo cả mẫu; kiểm dense 80%; dùng qwen3-embedding qua /api/embed đúng cách chưa (chỉ dẫn, truncate).
3. Tiêu chí phán quyết có lỗ hổng nào khiến ta kết luận "chẩn đoán vô ích" hay "có ích" sai không?
4. Manifest: điều nào ghi như sự thật mà chưa kiểm được?
Xếp CRITICAL/MAJOR/MINOR. Cho phép nói không thấy lỗi nếu có căn cứ. Trả lời tiếng Việt, gọn.
