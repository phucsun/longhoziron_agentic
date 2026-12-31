# Ba hướng ứng viên (bản nháp để phản biện)

## D1. Skill thật sự làm hỏng bao nhiêu task, và bao nhiêu chỉ là nhiễu giữa các lượt chạy?
- Vấn đề: "regression" (đúng khi không có skill, sai khi có) được dùng để kết luận skill gây hại và để lọc/che skill. Khi hai nhánh chạy độc lập, E[regression quan sát] = E_t[p0(1-p1)] > 0 ngay cả khi p1 = p0.
- Đại lượng: tỷ lệ task bị giảm thật δ_ε = P_t(p1 - p0 < -ε); phần Pass^k mất do các task đó, H_k = E_t[(p0^k - p1^k)_+].
- Giả thuyết H-D1: trên phần lớn cấu hình đã công bố, tỷ lệ regression 1-lượt không vượt sàn A/A E[p0(1-p0)]; quyết định "loại/che skill vì regression" phần lớn không tái lập trên lượt chạy mới.
- Tính chất dùng: nếu p1(t) ≥ p0(t) với mọi t thì E[p0(1-p1)] ≤ E[p0(1-p0)]. Vậy vượt sàn A/A là bằng chứng đủ cho tồn tại tác hại; không vượt thì chưa kết luận. Với n lượt mỗi nhánh chỉ nhận dạng được các moment tới bậc n nên δ_ε chỉ bị chặn (bài toán moment, giải LP).
- Đóng góp dự kiến: (i) chặn sắc cho δ_ε và H_k theo số lượt chạy; (ii) kiểm toán lại nhiều bộ dữ liệu công khai; (iii) đo hậu quả lên các quy tắc lọc skill dựa trên flip, và cách phân bổ lượt chạy lại.
- Quan sát thăm dò: SkillsBench experiment_final_selected (skill do người tuyển chọn, 3 lượt/nhánh). gemini-3.5-flash, 86 task: regression 0,093 so với sàn 0,085 (hiệu 0,008, KTC95 [-0,025; 0,041]); Pass@1 +0,089, Pass^3 +0,023 [-0,058; 0,105]. minimax-m3, 74 task: regression 0,059 so với sàn 0,099 (hiệu -0,041 [-0,074; -0,005]). Kiểm định tỷ số hợp lý "không task nào bị hại": p = 0,44 và 0,46.
- Gần nhất đã biết: arXiv 2609.33153 §3.7 (định nghĩa δ_ε, phản ví dụ, gợi ý khoảng tin cậy/hierarchical, nói chưa thấy bài nào báo cáo δ_ε); Regression Tax 2607.22520 (1 lượt/điều kiện); 2604.27405 (reliable change); certify 2611.40028; ASSAY 2606.15390.

## D2. Tương phản thành công–thất bại đóng góp bao nhiêu thông tin nhân quả cho skill?
- Vấn đề: SkillForge/SkillCAT/SkillGen coi điểm phân kỳ giữa lượt đúng và lượt sai cùng task là nguyên nhân. Các lượt chạy vốn phân kỳ rất sớm (2602.07150), nên hai lượt cùng đúng cũng có điểm phân kỳ. SkillForge còn thay đổi temperature và mức suy luận giữa các lượt.
- Giả thuyết H-D2: phần lớn lợi ích của skill tương phản giữ nguyên khi (a) đảo nhãn thành công/thất bại, hoặc (b) đưa cặp cùng kết quả nhưng gắn nhãn trái nhau; phần do thông tin outcome nhỏ. Nhánh đối lập: chỉ những phân kỳ được xác nhận bằng replay từ cùng prefix mới cho skill chuyển được sang task mới.
- Thiết kế: 5 nhánh cùng generator và ngân sách: cặp nhãn đúng / nhãn đảo / cặp cùng kết quả gắn nhãn giả / không nhãn / không trajectory; thêm nhánh chỉ dùng phân kỳ đã replay.
- Bằng chứng: judge đồng thuận 77% vẫn giữ phần lớn lợi ích (SkillForge Fig. 6). Bằng chứng ngược: Demystifying Agent Skills 2608.14036 §5.4 (bỏ nhãn làm giảm mạnh khi pool có thất bại), Trace2Tower 2609.05261 (No Outcome 73,88 so với 87,31).
- Gần nhất: 2608.14036, 2512.13598 (nhãn sai trong prompt optimization), SkillCAT 2606.13317, VERGE-Mem 2612.27839, REFLECT 2606.09071, 2604.20572.

## D3. Tổn thất Pass^k do quyết định giữ skill dưới ngân sách validation hữu hạn
- Vấn đề: quy tắc SkillForge (u_s ≥ 5 và trung bình có điều kiện > 0) dùng bằng chứng từ chính sách tự mở, mục tiêu là trung bình, còn báo cáo Pass^5.
- Giả thuyết H-D3: với cùng ngân sách, chọn thư viện theo ước lượng Pass^k có ràng buộc Pass@1 cho Pass^k ngoài mẫu cao hơn chọn theo trung bình.
- Tách tổn thất thành: thiếu lượt mở, sai mục tiêu, nhiễu ước lượng.
- Mô phỏng riêng (giả định, không phải dữ liệu thật; 10 ứng viên, 15 hoặc 37 task, 5 lượt): chọn ứng viên tốt nhất theo G1 cho Pass^5 thật cao hơn hoặc ngang chọn theo G5 (ví dụ 0,0550 so với 0,0473); nhưng ở quy tắc ngưỡng dấu với dị biệt lớn thì G5 đúng hơn (0,65 so với 0,38).
- Gần nhất: PAWL 2612.38463, COBRA-Skills 2609.11682, PACE 2606.08106, 2611.40028, InfAlign 2412.19792.

Ràng buộc: RTX 5060 Ti 16GB, RAM 32GB, MacBook M4 Pro 24GB, model mở qua Ollama, không có ngân sách API.
