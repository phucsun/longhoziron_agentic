## 1. Kiểm số liệu

Đã đối chiếu các bảng của file 29 và 30 với nguồn được giao. **Không phát hiện sai số điểm chính sau làm tròn.** Các phép tính suy ra từ MHM T3 cũng đúng. Có các lỗi diễn giải sau:

| Vị trí | Lỗi và câu sửa tối thiểu |
|---|---|
| 29 §1, MemDuet | T3, §3.3.3: bỏ Stage II vẫn giữ Stage III huấn luyện chung. Sửa thành “Bỏ giai đoạn RL riêng của System 2 còn 29,7”. |
| 29 §1, CoEM | T7: 7,6% là tỷ lệ bản ghi chờ bị loại trên số bản ghi được nhận vào, trong kiểm thử mật độ nguồn cao. Ghi rõ mẫu số. |
| 29 §2a, MHM | T3 đo sự xuất hiện chuỗi đáp án. Sửa “chưa từng ghi được đáp án” thành “không phát hiện chuỗi đáp án trong memory”. Chưa chứng minh đây đều là lỗi ghi. |
| 29 §2d | PGM T3 chỉ đo oracle của reader cụ thể tại 112K/224K. Không đủ kết luận HotpotQA gần trần. |
| 30 bảng đầu | CoEM T2 có bản không RL đạt 67,5. Sửa “Cần huấn luyện để sửa: Có” thành “Cần RL để tái lập mức điểm cao đã công bố”. |

Các tuyên bố về hội nghị, checkpoint công khai và tiền lệ LongAgent/EMBER/XpandA chưa xác minh đầy đủ được trong phạm vi nguồn giao.

## 2. Code PARSER — file 29 §4

- **Mục 1, 3, 4 đúng về logic.** `prompt.py:24–32`, `subagent_sp.py:91–104,161–190`. Con số 219 chỉ là ước lượng danh nghĩa vì `preprocess_eval_data.py:47–57` ghép nguyên đoạn.
- **Mục 2 thiếu chính xác.** `subagent_sp.py:112–114,178` giữ ID agent và đôi khi cả `raw_response`. Sửa thành “Có ID nguồn nhưng thiếu ngữ cảnh định danh thực thể”.
- **Mục 5 nói quá chắc.** `subagent_sp.py:49–55,72–74` có bốn chuỗi dừng, chỉ trực tiếp loại kết quả khi server trả `matched_stop` tương ứng. Sửa thành “Có nguy cơ cắt hoặc loại trích dẫn hợp lệ”.

## 3. Ba thay đổi và tiêu chí thử nghiệm

| Vị trí file 30 | Lỗi thật và sửa tối thiểu |
|---|---|
| [1] Neo danh tính | Một chunk chứa nhiều đoạn. Gắn tiêu đề của **đúng đoạn chứa quote**, lưu vị trí và xử lý trường hợp quote xuất hiện nhiều nơi. |
| [2] Đối chất | PARSER F.2, Hình 10: agent_152 chứa bằng chứng đúng về Archil nhưng trường `answer` lại là **Solomon II**. Đối chất giữa các đáp án hiện có có thể vẫn thiếu đáp án đúng. Cho phép trích xuất lại đáp án mới từ bằng chứng và kiểm tra cả trường hợp chỉ có một đáp án. |
| [2] Đối chứng | Nếu hỏi lại toàn bộ \(m\) chunk đã trả lời, lấy ngẫu nhiên \(m\) từ chính tập đó vẫn là cùng tập. Dùng cùng chunk, cùng ngân sách, chỉ thay prompt đối chất bằng prompt đọc lại thông thường. |
| [3] Thu hẹp | Có kết quả sai vẫn ngăn fallback, đặc biệt với Elene/Helene/Elena. Mở rộng khi thiếu bằng chứng xác nhận danh tính. Đo riêng bản gốc +3. |
| Bước 0 | Ngưỡng 1/3 không khớp mục tiêu. Sai 13% thì sửa hoàn hảo 1/3 cũng chỉ tăng 4,33 điểm. Chẩn đoán trên chính MuSiQue và tính tỷ lệ câu có thể cứu trên tổng số câu. Không dùng ngưỡng này để loại hướng tiết kiệm token. |
| Bước 1 | 400 câu chưa bảo đảm đủ lực thống kê, phụ thuộc tỷ lệ cặp bất đồng. Nhánh tiết kiệm cần cận dưới CI95 của chênh lệch accuracy ≥ −2 điểm. Đo thêm thời gian thực, VRAM và token prefill sau cache. |

## 4. Phân xử PARSER và MHM-LRU

**Bỏ sót quan trọng nhất là MHM Appendix C.1, T6–7.** Giữ nguyên tổng memory 4.096 token:

| Độ dài | 4 ngăn | 8 ngăn | 16 ngăn |
|---|---:|---:|---:|
| 112K | 50,26 | 58,59 | **61,72** |
| 896K | 49,74 | **55,47** | 51,56 |

Tại 112K, 16 ngăn đạt MRR 100%. Đây là đối chứng bắt buộc trước khi thử “ghi thử rồi kiểm tra mất dữ kiện”. Cơ chế kiểm mất dữ kiện chủ yếu chữa lỗi giữ, khó cứu thông tin chưa từng ghi.

PARSER cũng có rủi ro phần cứng thực sự. Thí nghiệm tốc độ của bài dùng H100 cho subagent và RTX 3090 cho lead, tận dụng KV-cache xuyên vòng (§4, E.4). Chưa có căn cứ suy ra tốc độ tương tự trên máy 16 GB.

**Phán quyết:** chọn **PARSER** làm hướng chính, ưu tiên sửa [1] và [2] thành kiểm tra định danh kết hợp trích xuất lại đáp án từ bằng chứng. Giữ [3] thành nhánh tối ưu chi phí độc lập. Nếu chọn MHM, phải lấy 8/16 ngăn làm đối chứng mạnh.

Chưa có số liệu chứng minh một sửa đổi mới nào chắc chắn vượt PARSER-RL. Điểm yếu lớn nhất của bản hiện tại là suy rộng từ một ca F.2 thành nút thắt chính của toàn hệ thống. Cần kiểm chứng giả thuyết này trước khi đầu tư chạy lớn.