# 17 · Lộ trình thực nghiệm

Nguyên tắc: chạy phép thử có khả năng **giết** hướng trước, rẻ trước đắt. Các ngưỡng là lựa chọn của chúng tôi, phải khoá trước khi chạy.

> **Trạng thái:** T0 đã loại cơ chế probe bác bỏ, nên **T2 và T3 không còn được khuyến nghị**. T1 vẫn có giá trị như một phép đo độc lập về lỗi do nén. Việc nên làm trước là T0b.

## T0 · Kill-test tổng hợp (đã làm, không đạt)
Kết quả ở [16](16_main_track_readiness_assessment.md).

## T0b · Lịch sử đầy đủ có thật là teacher kém? (nên làm kế tiếp)
- **Lặp lại** T0 với gemma3:12b, và với lịch sử mới (seed khác).
- **Đối chứng định dạng:** lịch sử gốc; lịch sử xáo thứ tự; bảng đếm chính xác; summary.
- **Đại lượng chính:** P(đúng) của summary trừ lịch sử đầy đủ, ghép cặp theo lịch sử, bootstrap.
- **Đóng câu hỏi** nếu cận dưới 95% ≤ 0 ở gemma3:12b, hoặc nếu bảng đếm xoá hết khoảng cách (khi đó chỉ là khó cộng dồn bằng chứng).

## T1 · Lỗi do nén quyết định outcome ở đâu?
Phép thử này phân xử giữa Slipstream và Discovery 4.

- **Can thiệp "khôi phục muộn":** nén tại bước t, chạy tiếp, rồi trả lại lịch sử đầy đủ sau k bước, k ∈ {1, 3, 6, lần nén kế tiếp}. Nếu trả lại ở k=3 vẫn cứu được outcome, lỗi quyết định đến muộn. Nếu chỉ k=1 cứu được, Slipstream đúng cả ở mức outcome.
- **Giai đoạn A, sàng lọc:** 60 điểm nén × 2 nhánh (đầy đủ, summary) × 8 lần lặp = 960 lượt.
- **Giai đoạn B, xác nhận:** 20 điểm hại nhất × 6 nhánh (2 nhánh gốc và 4 mốc k) × 8 lần lặp **mới** = 960 lượt. Lặp mới để tránh regression to the mean.
- **Đại lượng chính:** L₃ = (V_khôi phục@3 − V_summary) / (V_đầy đủ − V_summary), gộp trên các điểm; bootstrap theo task.
- **Dừng hướng** nếu cận dưới 95% của L₃ ≤ 0,15 hoặc ước lượng điểm < 0,3.
- **Chi phí ước tính:** 1.920 lượt × khoảng 15 bước = 28.800 lần gọi. Giả định 2–5 giây mỗi lần gọi trên máy local thì mất 16–40 giờ. Cần đo lại bằng 20 lượt thử.
- **Môi trường:** cần khôi phục trạng thái chính xác. Ưu tiên môi trường văn bản tất định như ALFWorld hoặc ScienceWorld; coding cần snapshot container.

## T2 · Tín hiệu có thêm giá trị không?
Chỉ mở lại nếu T1 qua **và** T0 đảo kết quả trên model lớn hơn. Chọn 1 trong 4 summary theo từng điểm số, **cùng ngân sách forward pass**:

| Nhánh | Vai trò |
|---|---|
| Ngẫu nhiên, độ dài khớp | sàn |
| Cửa sổ thật L=3, 5, 10 | kiểu SuffiCE |
| Một đoạn và nhiều đoạn tới lần nén kế | kiểu RECAP |
| Probe thường từ model | tách tác dụng của "nhiều mẫu hơn" |
| Probe xác nhận | tách tác dụng của "có định hướng" |
| Probe bác bỏ, có và không có trọng số importance | đề xuất |
| Prompt "giữ bằng chứng và độ bất định" | baseline rẻ mạnh nhất |
| Bằng chứng truy cập được | kiểu SCH |

- **Metric:** success trung bình trên các lần lặp, Pass^k, token, hồi quy trên task không cần đổi ý.
- **Thống kê:** ghép cặp theo điểm nén, bootstrap theo task, Holm cho so sánh với ba baseline chính (nhiều đoạn, prompt, SCH).
- **Dừng** nếu probe bác bỏ không hơn "nhiều đoạn" hoặc không hơn prompt.

## T3 · Full-scale (ngoài khả năng phần cứng hiện có)
Huấn luyện compactor với reward trên, ít nhất 3 model và 3 benchmark, 3 seed. Cần GPU thuê hoặc cluster. Chưa lập ngân sách vì T1 chưa qua.

## Ablation nếu tới T3
Số probe K; bỏ bộ lọc hợp lý; bỏ trọng số; probe do model khác sinh; nén lặp 1, 2, 4 lần.

## Phân chia phần cứng
- **Mac M4 Pro 24GB / RTX 5060 Ti 16GB:** T1 và T2 với model 4B–12B lượng tử hoá.
- **PoC** = T1 + T2. **Full-scale** = T3. Không dùng paid API ở PoC.
