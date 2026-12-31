# 29 · Phân tích kiến trúc hiện có (26/12/2026)

**Bài toán:** trả lời câu hỏi nhiều bước trên tài liệu dài tới khoảng 1 triệu token, trong khi mỗi lần gọi model chỉ thấy vài nghìn token.

**Kết luận:** có hai họ kiến trúc. Họ *đọc tuần tự, mang theo memory* mắc cùng một bệnh gốc: phải quyết định giữ gì trước khi biết cần gì. CoEM đã xử lý bệnh này tốt nhất, nhưng phải huấn luyện RL. Họ *đọc song song nhiều vòng* (PARSER) tránh được bệnh này và mạnh ngay cả khi chưa huấn luyện. Lỗi còn lại của PARSER nằm ở khâu **gom kết quả**, là phần code đơn giản nhất của nó.

Số liệu lấy từ bài gốc. [SL] là suy luận của chúng tôi.

## 1. Từng kiến trúc

| Kiến trúc | Logic quyết định | Kết quả chính | Nhược điểm có số liệu |
|---|---|---|---|
| **MemAgent** 2507.02259, ICLR 2026 oral | Mỗi chunk, model viết lại toàn bộ memory | Bản RL 7B: HotpotQA 896K khoảng 74–76 (MemDuet T1, PGM T1) | Không RL thì sụp: 4B 896K còn 19,8 (PARSER T7). Bằng chứng ngược thứ tự làm điểm rơi mạnh (PARSER Hình 2b) |
| **ReMemR1** 2509.23040, ICLR 2026 | Thêm truy vấn gọi lại memory cũ | 7B, 2Wiki, 6400 tài liệu: 50,3 so với 44,7 của MemAgent (T1) | Gọi lại theo luật cố định có lúc giảm tới 7,9 điểm (T4). Điều chưa từng ghi thì không gọi lại được (MemReread mục 2.1) |
| **GRU-Mem** 2602.10560, preprint | Cổng ghi và cổng dừng | 7B HotpotQA 76,4 so với 76,1, nhanh hơn khoảng 2 lần (T1) | Ở 7B HotpotQA gần như không tăng độ đúng. Phần thưởng thêm làm huấn luyện kém ổn định (mục 5) |
| **MHM-LRU** 2607.01523, NeurIPS 2026 | Chia memory thành 4 ngăn, mỗi bước ghi đè ngăn cũ nhất. Không huấn luyện | 14B, 896K: 49,7 so với 21,6 (T1) | Còn mất nhiều ở khâu ghi, xem mục 2. Tăng số ngăn giúp thêm: 8 ngăn đạt 55,5 ở 896K (phụ lục C.1). Thua xa bản RL 7B của MemAgent |
| **InfMem** 2602.02704, COLM 2026 | Tự hỏi đã đủ chưa, tìm lại bằng BM25, dừng sớm | 4B + RL, MuSiQue 1M: 56,9 so với 35,9 (mục 5.2) | Dừng ngay lần đầu thì giảm điểm, phải chờ 3 lần (D.2). 7B không RL thua MemAgent trên LongBench, 36,9 so với 39,3 (T2) |
| **MemReread** 2605.10268, preprint | Memory thiếu thì tách câu hỏi con, đọc lại từ đầu | 4B, 2Wiki trung bình 58,4 so với 46,3 của ReMemR1 (T1) | Chậm 3–4 lần MemAgent. Bản chỉ đọc lại 1/8 tài liệu giảm 9,1% tương đối (T3) |
| **PGM** 2611.39321, preprint | Đọc lướt, chọn chunk, rồi đọc kỹ | 7B HotpotQA trung bình 78,8 (T1) | Trong 63 lỗi được truy nguyên: 8 do chọn chunk, 22 do ghi memory, **33 do trả lời**. Đưa đúng chunk vàng cũng chỉ 86–88 (T3) |
| **MemDuet** 2610.19928, preprint | Model nhỏ chọn chunk, model lớn duyệt và ghi | 7B, 896K: 82,0, nhanh hơn 18,7 lần (T1) | Bỏ giai đoạn RL riêng của model lớn thì còn 29,7 ở 896K (T3). Kém MemAgent ở input ngắn (T2) |
| **CoEM** 2609.36935, preprint | Giữ câu trích nguyên văn ở vùng "chờ", chỉ ghi thành fact khi đủ căn cứ, có bộ kiểm NLI | 9B, 6400 tài liệu, F1: 89,1 / 81,0 / 72,3 trên HotpotQA / 2Wiki / MuSiQue (T1) | Không RL mất 18–21 điểm (T2), huấn luyện trên 8 GPU H800. Vùng chờ đầy thì phải bỏ bớt: 7,6% số bản ghi đã nhận, trong bài thử dồn dày bằng chứng |
| **PARSER** 2609.06702, preprint | Mỗi chunk một agent đọc. Agent chính hỏi, gom, hỏi tiếp | 4B + RL, 896K: 85,4 HotpotQA, 87,0 2Wiki (T1). **Không RL vẫn 72,9 và 79,7** (T7) | Mọi vòng đều hỏi mọi chunk. Agent đọc 2B thì 896K còn 69,3 (T3). Agent chính tin nhầm một kết quả sai dù có bằng chứng ngược lại (F.2) |

## 2. Phát hiện khi ghép các bảng

**a. MHM chưa chữa xong.** MHM nói nút thắt là *giữ*. Nhưng tính từ Bảng 3 của chính họ, sau khi chữa thì phần mất ở *ghi* lớn hơn:

| Độ dài | Không thấy đáp án trong memory ở bất kỳ bước nào | Thấy rồi mất | Accuracy |
|---|---:|---:|---:|
| 112K | 32,0 | 9,3 | 50,3 |
| 896K | 30,8 | 18,0 | 49,7 |

Lưu ý: họ đo bằng việc chuỗi đáp án có trong memory, nên câu yes/no có thể bị đếm sai, và không phải ca nào cũng chắc là lỗi ghi.

Bằng chứng mạnh hơn nằm ở phụ lục C.1 của họ (tổng memory giữ nguyên 4.096 token): ở 896K, 16 ngăn giữ được 96,3% nhưng accuracy chỉ 51,6, còn 8 ngăn giữ 87,5% mà đạt 55,5. Giữ gần như hoàn hảo vẫn không đủ.

**b. "Chưa biết là quan trọng" có thật và phổ biến.** CoEM đếm được 32–45% câu có bằng chứng chỉ rõ ý nghĩa về sau. Đây đúng là hướng C của chúng tôi, và CoEM đã làm trước với kết quả mạnh. Không nên theo tiếp dưới dạng cũ.

**c. RL che khuyết điểm của kiến trúc tuần tự.** 4B, HotpotQA 896K, không RL → có RL: MemAgent 19,8 → 72,9; PARSER 72,9 → 85,4.

**d. HotpotQA có vẻ ít chỗ để tăng.** PGM đưa đúng chunk vàng cũng chỉ được 86–88 ở 112K và 224K. Đây là trần của reader đó, chưa phải trần của bộ dữ liệu. Bộ test chuẩn chỉ 128 câu, nên hơn 3 điểm là chưa đủ phân biệt với nhiễu. Muốn thấy rõ mức tăng 5 điểm cần khoảng 400 câu ghép cặp [SL]. PARSER chưa được đo trên MuSiQue.

## 3. Không so thẳng số giữa các bài
- Thước đo khác nhau: PARSER dùng Sub_EM hai chiều, CoEM dùng F1, ReMemR1 mô tả là exact match.
- Backbone khác nhau: Qwen2.5-7B, 2.5-14B, Qwen3-4B, Qwen3.5-4B.
- Khi bị bài khác đo lại, thứ hạng có thể đảo. MemReread-4B chỉ 44,7 trên HotpotQA trong bảng PGM, thấp hơn cả MemAgent-7B (75,8), nhưng backbone khác nhau.
- Chưa có bài nào so trực tiếp CoEM với PARSER trong số các bài đã đọc.

## 4. PARSER hỏng ở đâu trong code
Đọc repo công khai (`eval/subagent_sp.py`, `eval/prompt.py`), chưa chạy:
1. **Không kiểm câu trích.** Prompt yêu cầu trích nguyên văn, nhưng code không đối chiếu với chunk.
2. **Mất danh tính.** Agent chính nhận mã agent, câu trích và đáp án, nhưng thiếu ngữ cảnh cho biết câu trích nói về ai. Câu "Her husband was Prince Nicholas…" không cho biết "her" là ai. Đây đúng là ca lỗi F.2 của họ.
3. **Không xử lý mâu thuẫn.** Mọi kết quả được nối thành JSON rồi đưa thẳng cho agent chính.
4. **Hỏi lại tất cả.** Vòng nào cũng gọi mọi chunk; ở 896K là khoảng 219 lần gọi mỗi vòng.
5. **Chuỗi dừng "unknown"** có nguy cơ cắt hoặc loại nhầm kết quả khi câu trích hợp lệ có chữ đó.
