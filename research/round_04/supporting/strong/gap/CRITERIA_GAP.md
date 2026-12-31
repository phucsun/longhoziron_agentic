# GAP · Vì sao nối bằng mã 2/16 còn model đọc bảng 12/16 (khoá 26/12/2026, sau khi đọc bảng, trước khi chạy can thiệp)
Bảng đóng băng: gap/cases.json. Chú giải của Claude: gap/annot.json; Codex chú giải độc lập ở L67.
**Can thiệp không gọi model** (nối theo SPEC_JOIN2): gốc; +thực thể (alias xác nhận tay); +quan hệ (đưa tham số nằm trong tên về đúng ô chủ thể); +cả hai; +cạnh thiếu; đủ cả ba. Báo: đáp án duy nhất và đúng / chứa đáp án đúng / mơ hồ.
**CITE** (Claude, 16 lượt): model đọc cùng bảng, mỗi chặng phải ghi số dòng đã dùng, hoặc K (kiến thức ngoài), hoặc G (đoán). Đo: đáp án đúng *và* mọi chặng có dòng.
**RENAME** (Claude, câu có cạnh giữa bị thiếu nhưng đáp án có trong bảng): tên thật; tên hư cấu cùng loại; tên hư cấu + một dòng cạnh tranh ở chặng cuối; 3 thứ tự dòng mỗi điều kiện.
 - Nếu tên hư cấu + cạnh tranh tụt ≥ 50 điểm so với tên thật → phần thắng ở các câu này là kiến thức ngoài hoặc lối tắt, không phải phép ghép tốt hơn.
**EXT2** (Claude, 64 lượt): trích lại, cho phép ghi bằng chứng gián tiếp, đánh dấu "suggested". **BIND**: cùng đoạn, hỏi có chủ thể vàng, cho phép suy đoán.
 - Phủ cạnh ngụ ý của EXT2 ≥ 50% và bảng to ≤ 3 lần → sửa biểu diễn là đủ (phương án A).
 - EXT2 < 50% mà BIND cao hơn ≥ 25 điểm → bằng chứng yếu chỉ nhận ra được khi đã biết chủ thể: giới hạn thật của trích một lượt.
 - Cả hai thấp → văn bản không đủ căn cứ, lỗi thuộc bộ dữ liệu.
n nhỏ, tất cả là chẩn đoán, dùng nhãn vàng, không phải kết quả phương pháp.

## Bổ sung EXT3 (khoá trước khi chạy, sau CITE/RENAME/chú giải L67)
Worker điền đúng ô biến: mỗi dòng "số | thứ điền vào [any] | giá trị"; chặng không có [any] ghi "-". Không alias tay, không sửa quan hệ tay. Nối theo SPEC_JOIN2 (chặng đầu nhận "-").
Dự đoán: ≥ 5 trong 8 câu mà can thiệp "+thực thể+quan hệ" cho thấy suy ra được. Dưới 5 → sửa ô không đủ, cần cơ chế chuẩn hoá khác. Bản này được thiết kế sau khi thấy lỗi trên đúng 16 câu, nên chỉ là kiểm chẩn đoán; hiệu lực phải đo trên câu khác.
RENAME chấm lại: câu nói "cannot be determined" là từ chối, không tính đúng (bộ chấm đầu tính nhầm khi lời giải thích nhắc tới đáp án).

## Đối chứng BIND (khoá trước khi chạy)
13 cạnh I/W như EXT2. CB: không văn bản. REN: đổi tên chủ thể và giá trị thành tên hư cấu khắp chunk và câu hỏi. REN−: như REN nhưng bỏ mọi đoạn có chứa cả chủ thể (trừ khi chủ thể là quan hệ), tức bỏ căn cứ; câu trả lời đúng là NONE.
Chênh BIND − EXT2 chỉ được coi là "nhận ra bằng chứng yếu khi đã gắn biến" nếu REN ≥ 60%. REN− trả tên thay vì NONE ở ≥ 30% → câu hỏi cho phép đoán không an toàn.

## Tách "đã gắn biến" khỏi "hỏi ít việc hơn" (khoá trước khi chạy)
Cùng 13 cạnh, văn bản đổi tên. U1: hỏi MỘT quan hệ, chủ thể để ngỏ, cho phép suggested. U1F: như U1 nhưng buộc vét cạn mọi thực thể hợp lý, kèm đáp án được ủng hộ nhất. Mốc: gắn biến (REN) 10/13; EXT2 2/13.
U1 ≥ 8 → chênh do tải công việc, không phải do gắn biến: sửa bằng cách tách lượt. U1F ≥ 8 mà U1 < 8 → vét cạn được nhưng trả bằng cỡ bảng (báo số dòng). Cả hai < 8 → ủng hộ "bằng chứng yếu chỉ nhận ra khi đã gắn biến".

## Lượt gắn biến là suy luận hay đoán theo đồng xuất hiện? (khoá trước khi chạy)
5 người trong REN, văn bản đổi tên, hỏi 4 quan hệ nơi chốn khác nhau (nơi sinh, nơi mất, nơi an táng, nơi học đại học) với đúng lời nhắc P1. Nếu ≥ 50% trong các quan hệ mà nhãn không gán vẫn nhận cùng địa danh như nhãn → lượt vá đang đoán theo đồng xuất hiện; điểm tăng trên MuSiQue không được coi là phục hồi bằng chứng.
