# Phản biện độc lập bản 47

**Kết luận:** Tôi đồng ý chưa đầu tư lớn. Không tìm thấy lỗi mã làm đảo ngược kết luận chính trong ba phép thử. Tuy nhiên, SIM-R tính sai đại lượng đã khóa, FUT-1 chưa đủ điều kiện loại hướng huấn luyện bộ nhớ, và mục 8 cần đổi bài toán nghiên cứu trước khi triển khai.

## 1. Kiểm toán mã và tái tính

**[Đã kiểm] SIM-R.** `simr.txt:1–2` ghi đúng như sau.

| Ngân sách | TOP2 | COST | GREEDY |
|---|---:|---:|---:|
| 25% | +62% | +46% | +1% |
| 50% | +41% | +21% | +0% |

Do đó **21–46% đúng của luật tốt nhất trong hai luật**, tức COST. Nếu gọi đó là khoảng của cả TOP2/COST thì sai.

`simr.py:105` tính tỷ số tổng chi phí, trong khi tiêu chí yêu cầu trung bình tỷ số từng đồ thị. Tôi tái dựng độc lập với 150 đồ thị mỗi chế độ, khớp các số COST/GREEDY đã công bố.

| Ngân sách | COST theo tiêu chí | GREEDY theo tiêu chí |
|---|---:|---:|
| 25% | 70,51% | 2,43% |
| 50% | 36,42% | 0,25% |

Quyết định vẫn giữ. **[Chưa xác minh]** Số đồ thị thực chạy vì tệp kết quả không ghi `n`.

Hai thiên lệch đáng sửa:

- Dòng 65–71 bỏ tương lai không còn nghiệm, cho mọi chính sách tập ứng viên biết trước các tương lai.
- Dòng 86–95 khiến TOP2 và COST đều ưu tiên lưu nút đáp án luôn mất hiệu lực khi rút nguồn đang dùng. Cần đối chứng loại nút chắc chắn vô dụng trước khi kết luận luật rẻ yếu.

**[Đã kiểm] SIM-V.** Tái tính độc lập 400 mẫu mỗi chế độ bằng vét cạn tập kiểm.

| Tiền đề, bước | Chi phí lớn | Biết p | Nhiễu ×3 |
|---|---|---:|---:|
| 6, 8 | Không | 0,555% | 16,369% |
| 6, 8 | Có | 0,047% | 9,541% |
| 9, 14 | Không | 0,179% | 14,333% |
| 9, 14 | Có | 0,019% | 7,738% |

**8–16% đúng sau làm tròn.** Dòng 17 chọn ngẫu nhiên chia ba, giữ nguyên hoặc nhân ba, có chặn trên. Dòng 3 đổi seed theo nhiễu nên đây chưa phải so sánh ghép cặp. Dòng 5 chỉ nhân chi phí 15 lần, chưa mô hình hóa hành động thực sự bất khả đảo ngược.

**[Đã kiểm] FUT-1.** GOAL đạt 18/24 = 75%, 7/48 = 14,58%, 46/72 = 63,89%. CARE120 đạt 29/48 = 60,42%. RAW và SEQLOG đều 120/120. Không thấy lỗi đổi nhãn sau sửa.

- `fut1.py:69` là tổng IDF nhị phân, thiếu thành phần chuẩn hóa BM25.
- Dòng 67,79 yêu cầu tên cảng ngay cả khi hỏi người và kho.
- Dòng 96 chỉ kiểm hai tên cùng xuất hiện. `fut1_haiku.txt:18` ghi 51/72 quan hệ thay thế trực tiếp và 21/72 quan hệ nối tiếp nhánh thay thế. Bản 47:48 dễ gây hiểu sai.

## 2. Những tuyên bố vượt bằng chứng

**[Đã kiểm]**

- **47:7,32,145.** Haiku chênh 7/48, bỏ homonym còn 1/40. Opus đạt trần cả hai nhánh. Hai model chưa đủ quy nguyên nhân cho năng lực model. Khẳng định hiện tượng phổ biến ngoài đời cũng vượt mẫu.
- **47:72.** Đọc thẳng không thắng toàn diện GROUND-1. FULL-plain xử lý mâu thuẫn đúng 1/8 và 6/8, JOIN-T1 đúng 8/8 cả hai.
- **47:110–115.** π-CoT Bảng 12 và 19 xác nhận 37,4% và 34%. Con số sau là lỗi tồn tại vị từ có điều kiện, không phải tỷ lệ sai đáp án. Prompt dòng 1392–1396 yêu cầu sao chép nghiệm có sẵn. Cần phân biệt quyền sinh đầu ra với quyền tự do quyết định.
- **47:128.** UMA đã hỗ trợ cập nhật, xóa, truy hồi thô và Ledger-QA theo dõi thay đổi tích lũy (2602.18493:26–27,175–178,287). Giả định bằng chứng cũ bất biến quá mạnh.
- **47:129,157.** DeepRewind đã có chính sách utility, phương trình 18–21, dòng 924–951. Ước lượng hoàn hảo vẫn chưa giải bài toán chọn phép kiểm công cụ vì hệ chỉ điều khiển cam kết nhận thức (118–126).

**[Chưa xác minh]** MemAgent, Tether, SUP-1, P7 và các tuyên bố tính mới ngoài sáu bài được giao.

## 3. Mục 8 — đề nghị thay lõi

**[Suy luận]** Điểm yếu chí mạng là vết chạy quan sát không cho biết `p` thật, hậu quả nếu kiểm sớm, hoặc công việc tương lai chưa thực hiện. Tiền đề được kiểm có thiên lệch lựa chọn. Ngưỡng 10% nhiệm vụ còn bỏ sót lỗi hiếm nhưng cực đắt.

**Dạng mạnh nhất:** học **giá trị nhân quả của việc kiểm ngay so với trì hoãn**. Tại cùng trạng thái agent, phân nhánh kiểm ngay và tiếp tục, đo chênh lệch tổng chi phí đến khi hoàn thành với chất lượng tương đương. Học dự báo chênh lệch từ tiền tố vết chạy, kể cả khả năng lỗi tự lộ và nhiều tiền đề chung hậu quả.

Bài gần nhất là RippleCP (2610.09088:12–24), đã phân nhánh checkpoint/skip. Zhao và cộng sự, Định lý 6 (2610.02488:756–763), giải kiểm định kỳ với lỗi độc lập và verifier hoàn hảo.

**Thử đầu tiên:** [Nebius SWE-agent-trajectories](https://huggingface.co/datasets/nebius/SWE-agent-trajectories), 80.036 vết có hành động, quan sát, patch và kết quả kiểm thử. Lấy ngẫu nhiên 200 nhiệm vụ, gán nhãn độc lập tiền đề sai, lúc có thể kiểm, phần làm lại. Sau đó dựng lại 30 trạng thái khả thi để chạy ghép cặp.

**Đối chứng giết hướng:** kiểm rẻ trước lần sửa đầu tiên và trước khi mở rộng sang tệp thứ hai, cộng điểm tự tin hiệu chuẩn. Dừng nếu chính sách học không tiết kiệm ≥10% chi phí ở cùng tỷ lệ giải thành công trên repository chưa thấy.

Xác suất chủ quan thành paper top: mục 8 hiện tại **5–10%**, bản nhân quả **15–20%**.

## 4. Ý bị loại quá sớm

**[Suy luận]** Giữ FUT-1 ở HOLD. Điều kiện hợp lệ thất bại, chưa huấn luyện, SEQLOG biết khuôn, và nhật ký chỉ có 28 báo cáo. Đáng thử lại khi chi phí truy hồi tăng theo lịch sử, nhiều lần rút bằng chứng và ngân sách cố định. Tôi vẫn bỏ nối bằng mã như đóng góp độc lập.