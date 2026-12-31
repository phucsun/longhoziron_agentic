# 35 · PARSER có còn là parent method tốt nhất? (đánh giá giữa kỳ)

26/12/2026. Quyết định cuối chỉ đưa ra **sau E2, B1, P4 và P7**. Số trace ở 120–124 câu E2.

## Trả lời hiện tại
**Giữ PARSER làm nơi thí nghiệm, chưa cam kết nó là parent của đóng góp.** Claude và Codex độc lập cùng đi tới điểm này. Nếu phải chọn parent khác, SCOUT (ICML 2026) là ứng viên mạnh nhất. Câu hỏi quyết định là: *đọc mọi chunk có cho thêm gì so với truy hồi đơn giản không?*

## 1. Hạn chế tồn tại cả khi trả lời đúng

| Thành phần (L token, n chunk, Q truy vấn) | Lý thuyết | Trace 14K, trung bình mỗi câu |
|---|---|---|
| Đọc, có cache | mỗi chunk một lần, ~L | 1,16 lần tài liệu |
| Đọc, mất cache | ~Q·L | 4,5 lần tài liệu (trung vị 2,2) |
| Agent đọc sinh | theo số câu trả lời | 376 token, chỉ 18 khi im lặng |
| Lead đọc bằng chứng | theo số câu trích | 309 token |
| Lead sinh | theo số vòng | 902 token |
| Bộ nhớ KV | ~L | chưa đo |

- **Im lặng rẻ khi sinh.** Tiền nằm ở lần đọc đầu mỗi chunk. Muốn tiết kiệm phải tránh *lần đọc đầu*, không phải tránh câu trả lời "Unknown".
- **Tài liệu dài thì đọc chi phối.** Bảng 2 của bài, 32 yêu cầu song song: 0,64 giây ở 7K, 58,76 giây ở 896K.
- **Làm lại việc cũ:** 335/679 câu trích lặp lại câu chunk đó đã trả trước đây.
- **Đuôi dài:** 10% câu dài nhất chiếm 40% số truy vấn. Câu đúng 2,7 truy vấn, câu sai 7,9.
- **Đồng bộ:** mỗi vòng phải đợi agent chậm nhất. Trace không đo được.
- Số ứng viên chưa có mô hình trong phụ lục của bài; danh sách dài làm tăng token lead ở mọi vòng sau.

## 2. So với các phương pháp mạnh

| | PARSER (preprint) | MemAgent (ICLR 2026 Oral) | Chain-of-Agents (NeurIPS 2024) | ExtAgents (ACL 2026) | SCOUT (ICML 2026) |
|---|---|---|---|---|---|
| Đọc | mọi chunk, mỗi truy vấn | mọi chunk, một lượt | mọi chunk, một lượt | mọi chunk, chấm độ liên quan | chọn chỗ đọc |
| Trạng thái | lịch sử lead | bộ nhớ ghi đè | tin nhắn truyền tay | tập bằng chứng tăng dần | trạng thái có nguồn, tách khỏi lịch sử |
| Truyền tin | câu trích một chiều | – | nối tiếp | top-k toàn cục | – |
| Phân bổ tính toán | đều | đều | đều | xếp hạng **sau** khi đọc | theo chỗ còn thiếu |
| Song song | có | không | không | có | không |
| Điểm yếu chính | đọc lại, mất bằng chứng một phần | nối tiếp, quên | nối tiếp, nén | vẫn trả tiền đọc trước khi lọc | nhiều bước, đọc lại từ đầu cho mỗi câu hỏi |

Riêng PARSER: truy vấn × mọi chunk, và mất câu trích một phần. Chung cho nhiều bài: **phân bổ lượt đọc đều, hoặc quyết định giá trị sau khi đã trả tiền đọc**. GRU-Mem (ICML 2026) học cổng cập nhật và dừng cho MemAgent, nhưng cổng cập nhật cũng phán quyết sau khi đọc chunk.

Mức đọc: SCOUT, ExtAgents đọc chọn lọc; MemAgent, Chain-of-Agents, GRU-Mem chủ yếu abstract.

## 3. Bỏ bớt lượt đọc được không?
- Cổng từ vựng của Claude ở 14K: không từ quan trọng nào khớp thì chỉ 1/269 lượt có bằng chứng.
- **Nhưng cổng này thua BM25.** Tài liệu dài mô phỏng, giữ khoảng 96% lượt trích vàng: cổng đọc 23% chunk, BM25 đọc 9%. → bỏ cổng.
- Mô phỏng dùng chunk lạ khác chủ đề nên quá lạc quan với BM25. Ở 112K thật, BM25 theo câu hỏi gốc đọc 14/25,6 chunk chỉ giữ 83% đoạn vàng. Sự thật nằm giữa hai số.
- **Dùng lại ngân sách để tăng điểm?** Bài gốc cho ít hy vọng ở tập này: agent đọc 4B → 9B chỉ tăng 84,57 → 84,77; agent có suy luận 85,55.
- **Lỗ hổng của bài gốc:** hàng Agentic RAG trong Bảng 1 để trống (toàn dấu "-") ở cả HTML lẫn PDF v2, trên cả hai tập và cả hai cỡ model. Tức chưa có số cho đúng đối thủ cần nhất; ta phải tự chạy.

## 4. Năm lựa chọn, cùng tiêu chí
Mức: thấp, vừa, cao. Đây là nhận định, chưa phải số đo.

| | Ý nghĩa | Dư địa có bằng chứng | Mới | Tổng quát | Khả thi | Điều quyết định |
|---|---|---|---|---|---|---|
| A. Trích | vừa | 2/6 lỗi sạch | hẹp | vừa | cao | P4 |
| B. Biểu diễn, truyền | vừa | 2/6 lỗi sạch; 131 câu trích bị xoá | hẹp | vừa | cao | B1, micro |
| C. Phân bổ trong PARSER | cao | thời gian: lớn; điểm: thấp | hẹp nếu BM25 đủ | thấp | cao | P7 |
| D. Phân bổ theo giá trị, đa kiến trúc | cao | như C | vừa, chưa khảo sát đủ | cao | vừa | P7, rồi kiến trúc thứ hai |
| E. SCOUT | cao | chưa đo | chưa rõ | vừa | vừa | chỉ khi P7 cho thấy không cần đọc hết |

Codex chấm D cao nhất (37/40), rồi C (35), B (32), E (31), A (28). Claude đồng ý D có câu hỏi khoa học tốt nhất nhưng **không cộng điểm để chọn**: D chưa có bằng chứng thắng BM25.

**Bất đồng:** Codex coi "bỏ ≥50% lượt đọc mà giữ ≥98%" là tín hiệu chọn C. Claude cho rằng nếu BM25 làm được thì đó là tín hiệu *ngược* về tính mới.

## 5. Phép thử phân biệt rẻ nhất: P7
PARSER đã sửa lỗi, tài liệu 112K, 24 câu, tối đa 4 giờ. Ghi mọi phản hồi rồi phát lại với ít lượt đọc hơn.

| Kết quả | Hướng |
|---|---|
| BM25 đọc 25% giữ ≥98% | đọc hết là thừa ở đây; BM25 là baseline mạnh. *(Sửa 26/12: không tự nó chứng minh C/D hết đóng góp; xem tài liệu 36.)* |
| BM25 đọc 50% giữ <95%, im lặng ≥70% | đáng nghiên cứu dự đoán giá trị lượt đọc (C → D) |
| P4 đạt | A có cơ sở |
| B1 tăng rõ và micro cho thấy gắn chủ thể có ích | B có cơ sở, nhưng phần sửa lỗi không tính là đóng góp |
| Không cái nào | đổi tập đánh giá hoặc parent |

Nếu chọn D, thuật toán khởi điểm: đọc chunk theo giá trị dự đoán giảm dần; dừng khi giá trị biên thấp hơn chi phí; **mở rộng ra phần chưa đọc khi lead chưa đủ bằng chứng**. So với BM25 top-k, BM25 có mở rộng, và đọc hết, cùng ngân sách. Chưa triển khai.
