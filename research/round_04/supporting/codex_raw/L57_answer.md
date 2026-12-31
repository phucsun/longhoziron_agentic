## Kết luận phản biện

**Số liệu đúng, nhưng kết luận “LLM biết CÓ thiếu” chưa đứng vững.** Một luật đếm không cần LLM đạt kết quả tổng thể tốt hơn rõ rệt.

### 1. Đối chứng trên cùng 83 câu

Tôi tính lại từ hai cache, không gọi model. J = tỷ lệ phát hiện trừ tỷ lệ báo nhầm.

| Phương pháp | Phát hiện | Báo nhầm | J |
|---|---:|---:|---:|
| P — kế hoạch 4B rồi điền | 79 | 22 | 68,7% |
| G — kế hoạch vàng rồi điền | 82 | 32 | 60,2% |
| Số mảnh < số bước P | 69 | 2 | 80,7% |
| **Số mảnh < 3** | **78** | **0** | **94,0%** |
| Số mảnh < 4 | 83 | 69 | 16,9% |

Kế hoạch P đúng độ dài 57/83, không luôn dài hơn số mảnh. So với luật `<3`, P cứu được 4 ca nhưng bỏ thêm 3 ca và báo nhầm thêm 22.

Có tín hiệu ngoài phép đếm. Khi cùng có **3 mảnh**, P báo 4/5 trạng thái thiếu và 20/69 trạng thái đủ. Tuy nhiên mẫu thiếu quá nhỏ, còn khác số chặng vàng.

Tái hiện bằng `an_plan2.py`, trên giao ID hai cache, thay quyết định bằng `k < t` và `n < t`, với `t` lần lượt là `len(plan)`, 3, 4.

### 2. Thiên lệch 83 câu

Có lệch thành phần. Câu 4 chặng chiếm 14/83 đầu (17%), nhưng 8/17 cuối (47%). BM25-last đạt 81/83 đầu, chỉ 14/17 cuối. Chưa biết chiều lệch của P. Đáng chú ý, luật `<3` đạt **95/100, báo nhầm 0/100** trên toàn bộ thiết kế.

### 3. `gate_real.py`

- Không thấy rò nhãn vàng vào quyết định DEV/E2. Q dùng mảnh vàng có chủ đích.
- E2 chấm theo đáp án đúng/sai, chưa so với nhãn thiếu của Codex như mô tả.
- DEV ghép hai kết quả ngoại tuyến. `an_dev2.py` cho phép chỉ 95/100 tiền tố trùng, chưa kiểm tra thời điểm xem lại và đáp án dự kiến. Cần kiểm từng ID trước khi diễn giải thành chính sách thực thi. Chưa có file T5-last để kiểm thực nghiệm.

### 4. Sửa tài liệu

Hạ mức khẳng định ở dòng 8–9, 65 và 164. Chưa tách được tác dụng thứ tự khỏi prompt, định dạng và chọn mẫu. **81/83 là truy vấn lai 3+2 với cầu nối vàng**; BM25 thuần cầu nối đạt 80/83. Giữ 3b như ứng viên, bổ sung đối chứng cùng số mảnh và đánh giá quỹ đạo thật trước khi KEEP.