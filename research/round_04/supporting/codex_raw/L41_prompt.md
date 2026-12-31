Bạn là cộng tác viên độc lập. Không sửa file, không gọi tác nhân khác, không Ollama/GPU. Tiếng Việt, tối đa ~900 từ. TUYỆT ĐỐI không đọc hay tính gì trên câu E2 thứ 140 trở đi (tập xác nhận chưa mở); chỉ dùng research/round_04/supporting/belief/obs_0_140.json.
Bối cảnh: agent QA nhiều bước, 3–5 chunk/câu. Mỗi vòng agent ra một truy vấn; log có kết cục đọc MỌI chunk. Một thuật toán giữ xác suất vị trí bằng chứng qua các vòng (belief) có lợi lớn trên dữ liệu giả có mục tiêu đứng yên, nhưng trung tính trên log thật khi chọn chunk ở vòng ≥2. Mã: carry2.py, obs_e2.py, test_carry2.py trong cùng thư mục; mô tả: research/round_04/38_belief_search_algorithm.md mục 3, 4, 6.
Trường CH: id,t,c, miss (vòng còn thiếu đoạn vàng), y (chunk c chứa đoạn còn thiếu), det (đọc c trích được đoạn còn thiếu), non (chunk trả lời khác Unknown), bm/loc (điểm BM25 chuẩn hoá, bỏ đoạn đã có trong sổ), sil/hist (số lần im lặng/có tin trước đó), q. Trường G: từng đoạn vàng theo vòng.
Các giả thuyết cần phân biệt: H1 lịch sử không có thông tin; H2 biểu diễn kém; H3 mục tiêu đổi; H4 reader bỏ sót nên quan sát âm yếu; H5 tính hữu ích đổi; H6 BM25 đã đủ, hết dư địa; H7 chỉ có ích ở một số kiểu chuyển truy vấn; H8 hàm chọn không khai thác; H9 phép đo kém nhạy; H10 quan sát tương quan bị coi là độc lập.
Hãy tự viết và chạy phân tích CPU (dưới 1 phút, trong bộ nhớ) và nêu:
1. Giải thích mạnh nhất cho kết quả trung tính, có số. Dư địa tối đa (oracle) cho thứ tự đọc và cho quyết định dừng là bao nhiêu?
2. Bằng chứng mạnh nhất rằng ý tưởng đúng một phần; có kiểu chuyển truy vấn nào mà lịch sử có thông tin, nhận ra được lúc chạy?
3. Bằng chứng mạnh nhất chống lại giả thuyết gốc (vai phản biện: cố bác bỏ).
4. Sửa nhỏ nhất đáng thử, dự đoán có số, lỗi mới có thể sinh ra.
5. Phép thử phân biệt rẻ nhất, gồm dự đoán cho kho ~28 chunk (112K).
Tách dữ kiện, suy luận và phỏng đoán.
