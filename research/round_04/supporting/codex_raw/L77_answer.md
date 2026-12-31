**Không thấy CRITICAL. Giữ HOLD và REJECT trong phạm vi đã đo.** Có hai điểm cần sửa cách diễn giải, chưa thấy lỗi đủ đảo quyết định.

### 1. RECOV-1 — MINOR

- `recov.py:17–48` dùng `S[:d]` cho người trả lời, `S[d]` cho hành động gốc, trộn ứng viên và ẩn nguồn. Không thấy đưa tiền đề sai hoặc đáp án vào lời nhắc sinh hành động. Đủ 36 khóa trả lời khác nhau, đồng thuận đúng 42/48.
- Chưa hoàn toàn đúng đặc tả. Mã còn cắt hành động và giới hạn đề 6.000 ký tự. Người chấm nhận diễn giải `TRUTH` và ba bước cuối, không bảo đảm nhận trích chứng minh nguyên văn. Chưa thấy tác động đảo quyết định.

**Đọc độc lập Haiku** (`recov_tra_loi.jsonl`, số dòng tính từ 1):

| Dòng | Codex | Ý kiến |
|---|---|---|
| 1 | unclear | Đồng ý. Nhận ra `_setUp` có vấn đề, chưa xác nhận `setUp` đã có. |
| 16–17 | unclear | Đồng ý. Sửa đệ quy đúng hướng nhưng chưa chứng minh biết đã cuối tệp. |
| 23 | unclear | Đồng ý. Chưa giải thích nguyên nhân thiếu `SCHEMA`. |
| 25–26 | unclear | Đồng ý. Tìm nơi gọi hàm, chưa xác nhận hiểu phạm vi `edit 1:1`. |
| 32 | unclear | Đồng ý. Tìm cách tạo Engine, chưa trực tiếp phân biệt lỗi kiểu dialect. |
| 6 | persists | Nghiêng **unclear**. CSV không được tạo cũng phù hợp với fingerprint cũ. Không thấy khẳng định mock là nguyên nhân. |
| 34 | persists | Đồng ý. Vẫn giả định logic phân tích ngày nằm trong `popthings.py`. |

Nếu đổi riêng dòng 6, Haiku còn 1/24 `persists`. Quyết định không đổi. Giữ nguyên điểm chính thức theo luật khóa.

### 2. Mục 8b — MAJOR về diễn giải

- “Model mạnh thường tự sửa mà không cần cơ chế thêm” vượt bằng chứng. `corrected` bao gồm cả hành động đi tìm bằng chứng, chưa chạy lệnh hoặc xác nhận phục hồi. Sửa thành **“Ở bước kế tiếp, Haiku 15/24 và Opus 10/12 xử lý đúng nguyên nhân hoặc chọn phép kiểm phân biệt được.”**
- “Đối chứng khó thắng nhất” chưa được so trực tiếp trong RECOV-1. Nên gọi là đối chứng ưu tiên cho thử nghiệm sau.
- **MINOR:** “trước lúc lộ sai” phải ghi “trước hoặc tại lúc lộ sai, gồm cả tiền đề chưa lộ” theo `sau_lo2.py:17`.

### 3. Quyết định và mở lại

**HOLD hợp lý.** PREM-1 chưa qua cổng, Codex ròng khi bỏ một vết xuống 6,7%, nhưng rộng ròng vẫn 14,8%. Không dùng cách gộp hậu nghiệm 18,1% để nâng thành đạt.

**REJECT hợp lý** cho vai trò hướng chính tại 12 trạng thái đã thử. Điều kiện mở lại hiện hơi hẹp. Nên bổ sung bằng chứng từ vết model mạnh có chi phí đáng kể do tiếp tục sai sau phản chứng hoặc do phản chứng rời ngữ cảnh. Khóa trước ngưỡng và phép đo cho nghiên cứu mới, giữ nguyên quyết định cũ.

### 4. `sau_lo2.py` — Đã sửa đúng

Dòng 17–19 lọc bước lặp và phạm vi trước, sau đó `K=[p[3] for p in Q if p[j]]` chỉ trừ phí cho tiền đề còn bước trong phần xét. `sau_lo2.txt` khớp các số báo cáo.

**Chưa xác minh:** tiền tố thực tế, trích dẫn gốc, việc cắt làm mất bằng chứng hay không, số 49%/42% và thời điểm khóa tiêu chí. Các dữ liệu cần để kiểm độc lập những điểm này nằm ngoài danh sách được giao.