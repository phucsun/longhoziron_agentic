# 18 · Khuyến nghị cuối, vòng 2

## Kết luận
**Chưa có hướng nào đủ cho main track.** Đã xong năm vòng discovery và cả năm hướng đều bị loại. Dừng theo điều kiện B, không hạ tiêu chuẩn. **Không nên** triển khai kiến trúc ở [15](15_proposed_architecture.md).

## Vì sao từng hướng bị loại
- **D1, D2, D3:** công trình trước đã làm phần cốt lõi.
- **D4:** probe bác bỏ chọn summary kém hơn probe thường khi giả thuyết ban đầu sai (−0,101 [−0,165; −0,040]).
- **D5:** khi code kế thừa vẫn qua test cũ, bất lợi biến mất trên các cặp đối chứng của SWE-Maintain.

## Hai câu hỏi đáng theo tiếp
Đây là **câu hỏi**, chưa phải đề xuất. Cả hai chưa qua kiểm tra novelty đầy đủ.

### 1. Khi nào lịch sử đầy đủ là teacher sai? (ưu tiên)
- **Lý do:** RECAP và SuffiCE đều lấy policy đủ ngữ cảnh làm chuẩn. Trong kill-test, chuẩn này thua summary ở 37/40 lịch sử.
- **Bằng chứng ngược:** trong RECAP, model 128K không nén vẫn dẫn đầu (63,8 so với 62,8; 55,5 so với 51,1; số do subagent trích). Có thể hiện tượng chỉ xuất hiện ở model nhỏ.
- **Đã bị loại một lần** (P5) vì chưa tách khỏi SJC và các bài về nhiễm lịch sử.
- **Bẫy cần tránh:** "summary tốt hơn full context" không mới. Cần một *điều kiện dự đoán được* khi nào teacher sai, và một mục tiêu huấn luyện tốt hơn từ đó.

### 2. Vì sao agent không nhận ra lỗi kế thừa?
- **Lý do:** vấn đề có số liệu mạnh nhất trong vòng này (FeatureArc 94,9%; SWE-Maintain 1,9%).
- **Rủi ro:** rất đông công trình. Chỉ đáng theo nếu tách được "không có tín hiệu" với "có tín hiệu mà không dùng", và hai trường hợp cần cách sửa khác nhau.

## Cần thêm bằng chứng gì
| Phép thử | Chi phí | Kết quả khiến ta tiếp tục |
|---|---|---|
| Lặp kill-test với gemma3:12b và một model lớn hơn | vài giờ local cho gemma3:12b; model lớn hơn cần tài nguyên khác | Lịch sử đầy đủ vẫn thua summary |
| Cùng game, đổi cách trình bày lịch sử (bảng đếm, xáo thứ tự) | khoảng 1 giờ | Khoảng cách còn lại sau khi bỏ yếu tố định dạng |
| T1 trong [17](17_experimental_roadmap.md): khôi phục lịch sử muộn | ước tính 16–40 giờ | Phần lớn thiệt hại lộ sau bước 3 |

**Bước kế tiếp nên làm:** hai phép thử đầu. Nếu khoảng cách biến mất ở gemma3:12b hoặc khi đổi định dạng, đóng luôn câu hỏi 1.

## Base paper
SkillForge không còn là base tự nhiên cho hai câu hỏi trên. Câu hỏi 1 hợp với RECAP hoặc SuffiCE, nhưng cả hai là preprint. Nếu cần base peer-reviewed, phải xác minh venue trước khi chọn.

## Giới hạn của kết luận
- Không có phản biện Codex; subagent Claude không phải external review.
- Phần lớn bài chỉ đọc abstract hoặc phần phương pháp. Mức đọc ghi trong [11](11_expanded_literature_review.md).
- "Không tìm thấy bài trùng" không chứng minh là mới.
- Thí nghiệm của chúng tôi dùng một model 4B trên dữ liệu tổng hợp.
