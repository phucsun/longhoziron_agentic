# 30 · Đề xuất sửa kiến trúc (26/12/2026) · chưa chạy thí nghiệm

**Đề xuất:** lấy PARSER làm gốc, giữ nguyên model, thay khâu *gom kết quả* giữa agent đọc và agent chính. Không huấn luyện lại.

## Vì sao chọn PARSER
| Tiêu chí | PARSER | MHM-LRU (Codex chọn ở lượt độc lập) | CoEM |
|---|---|---|---|
| Không RL, HotpotQA 896K | 72,9 (4B, Sub_EM) | 49,7 với 4 ngăn; 55,5 với 8 ngăn (14B) | không công bố ở độ dài này; 67,5 F1 ở 800 tài liệu |
| Tài nguyên công khai | Code, dữ liệu, checkpoint 4B đã RL | Code | Code; trọng số chưa công bố theo bài |
| Cần RL để đạt điểm đã công bố | Có, nhưng đã có checkpoint | Không | Có, bản gốc dùng 8 GPU H800 |
| Khâu lỗi đã chỉ ra được trong code | Có | Có | Vùng chờ đầy |

Vượt MHM-LRU dễ hơn nhưng ít giá trị: PARSER chưa huấn luyện và MemAgent đã RL đều đã cao hơn nhiều, dù khác backbone.

## Ba thay đổi
```
vòng k: query q_k → tập chunk S_k → các finding (quote, answer)

[1] Neo danh tính (0 lần gọi model)
    tìm quote trong chunk; không thấy → đánh dấu "không kiểm được"
    thấy → gắn thêm tiêu đề của ĐÚNG đoạn chứa quote và câu ngay trước nó
    (quote xuất hiện nhiều nơi → giữ mọi vị trí)

[2] Kiểm danh tính rồi trích lại đáp án (≤ m lần gọi, thay vì T)
    nếu có ≥ 2 answer khác nhau, HOẶC chỉ có 1 answer mà chưa rõ danh tính:
        gửi lại CHỈ cho các chunk đã trả lời:
        "Câu hỏi gốc; điều đã biết; các ứng viên. Thực thể trong chunk của bạn
         có đúng là thực thể được hỏi không? Trích câu chứng minh.
         Đọc lại bằng chứng và nêu đáp án, KỂ CẢ đáp án chưa có trong danh sách."
        đưa agent chính bảng ứng viên kèm bằng chứng danh tính

[3] Thu hẹp vòng sau
    nếu q_k chứa tên lấy từ finding đã neo:
        S_k = các chunk chứa tên đó
        chưa có bằng chứng xác nhận danh tính → hỏi lại tất cả
```

| Thay đổi | Lỗi nhắm tới | Học từ | Đã có gì gần giống |
|---|---|---|---|
| 1 | Ca F.2: "Her husband…" không rõ là ai | CoEM: giữ nguồn gốc và kiểm câu trích | CoEM, EMBER |
| 2 | Tin nhầm đáp án ngắn, trực tiếp | MemDuet: bỏ bước duyệt mất 3,9 điểm ở 896K | **LongAgent 2402.11550** đã có trao đổi giữa agent khi mâu thuẫn; LLM×MapReduce |
| 3 | Mỗi vòng hỏi mọi chunk | InfMem, MemReread-Flash | XpandA, BM25 đọc lại một phần |

**Độ mới:** từng mảnh đều đã có tiền lệ, gần nhất là LongAgent ở thay đổi 2. Phần có thể đóng góp là chẩn đoán lỗi khâu gom và chứng minh sửa nó giúp một hệ đã RL mà không cần huấn luyện. Chưa đủ để gọi là phương pháp mới.

## Phép thử, theo thứ tự rẻ nhất trước
**Bước 0 · Chẩn đoán, chưa sửa gì.** Chạy PARSER gốc, checkpoint 4B công khai, trên chính MuSiQue 3–4 bước ở 112K (tập chẩn đoán riêng, không dùng lại ở bước 1), thêm 2Wiki 112K để kiểm tra chạy đúng số của bài. Chia câu sai thành:
- (a) bằng chứng đúng chưa từng được agent đọc trả về;
- (b) đã trả về nhưng agent chính chọn sai: lỗi khâu gom;
- (c) nhãn sai hoặc chấm sai.

**Bỏ thay đổi 1 và 2 nếu lỗi (b) dưới 10% trên TỔNG số câu.** Muốn tăng 5 điểm thì phải cứu được một nửa số đó mà không làm hỏng câu đang đúng. Tiêu chí này không áp dụng cho thay đổi 3, vốn nhằm giảm chi phí.

**Bước 1 · Sửa và so.** Các bản: gốc; +1; +1+2; +3 riêng; +1+2+3. Thêm đối chứng **cùng số lần gọi**: hỏi lại đúng những chunk đó bằng prompt đọc thông thường, để chắc rằng lợi ích đến từ kiểm danh tính chứ không phải từ gọi thêm.
- Tập chính: MuSiQue 3–4 bước kéo dài tới 112K, bắt đầu với khoảng 400 câu; tính lại cỡ mẫu theo tỷ lệ cặp bất đồng đo ở bước 0. 128 câu là quá ít.
- Đạt: tăng ≥ 5 điểm, CI95 ghép cặp loại 0, hoặc (thay đổi 3) giảm ≥ 50% token đầu vào thực tính sau cache và cận dưới CI95 của chênh lệch độ đúng ≥ −2 điểm. Đo thêm thời gian và VRAM.
- Khoá tiêu chí trước khi chạy.

## Rủi ro chính
- **Lớn nhất:** đề xuất đang suy ra từ một ca lỗi F.2 và từ code. Chưa có số nào cho biết lỗi khâu gom phổ biến đến đâu; bài gốc còn nói lỗi này chỉ thỉnh thoảng xảy ra.
- Tốc độ trong bài đo trên H100 và RTX 3090. Chưa biết trên máy 16GB.
- PARSER-RL chỉ còn sai khoảng 13–15%. Nếu một phần là nhãn lỗi, chỗ để tăng rất nhỏ.
- Agent chính đã được RL trên định dạng cũ. Đổi định dạng finding có thể làm nó kém đi; cần thử cả bản chưa RL.
- Thay đổi 3 có thể bỏ sót khi tên viết khác nhau. Chính ca F.2 là Elene / Helene / Elena.
- Dữ liệu là đoạn Wikipedia có tiêu đề. Thay đổi 1 có thể không giúp trên văn bản liền mạch.
- Chạy 896K tốn khoảng 3,6 triệu token đầu vào mỗi câu nếu không dùng cache (4 vòng), nên chỉ làm sau khi 112K có tín hiệu.

## Cập nhật sau góp ý của người dùng · Codex lượt 10 (nháp, chưa thử)
**Góp ý:** chỉ sửa khâu gom là quá hẹp, và model nhỏ có thể chi phối kết quả.

**Mở rộng:** thay kênh trao đổi giữa agent chính và agent đọc.
- *Gửi xuống:* câu hỏi kèm các giá trị đã biết, dấu hiệu nhận dạng của từng người/vật, và ứng viên đã loại.
- *Trả lên:* đáp án, câu trích, thực thể mà câu trích nói tới.
- *Dừng:* khi các mắt xích nối thành một chuỗi nhất quán, không chỉ khi từng mắt xích có bằng chứng.

**Bỏ khỏi bản đầu:** ý "trả về mọi manh mối của các bước sau". Khi chưa biết X trong A→X→Y, agent giữ X→Y không biết X nào đáng trả; trả hết thì quá nhiều ứng viên.

**Tiền lệ:** XpandA 2505.20625 có trạng thái câu hỏi–đáp án chung và đọc lại chọn lọc, nhưng đọc tuần tự. Phần khác: gửi trạng thái có danh tính cho các agent đọc song song. Độ mới chưa chắc.

**Thiết kế thử 2×2:** model 4B/9B × PARSER gốc/bản sửa, cùng câu hỏi, cùng ngân sách, cùng trạng thái RL. Đo chênh lệch ghép cặp ở từng cỡ và tương tác. Chỉ so 4B với 9B trên bản gốc thì không tách được lỗi model với lỗi kiến trúc. Ghi rõ cỡ model của agent chính và agent đọc, vì PARSER-9B gốc vẫn dùng agent đọc 4B.
