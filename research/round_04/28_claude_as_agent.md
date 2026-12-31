# 28 · Claude đóng vai agent thay gemma3:4b (26/12/2026)

**Kết luận:** phần lớn thất bại trước đây là do gemma3:4b yếu. Model mạnh trả lời đúng 6/8 câu, gemma 2/8. Nhưng ngưỡng ghi trước (đủ chuỗi ≥ 7/8) **không đạt** theo cách chấm chặt của Codex (5/8), nên chưa thể nói bài toán đã được giải.

## Cách làm
8 câu MuSiQue chưa dùng, đọc một lượt gồm 4 phần x 5 đoạn, memory ≤ 400 ký tự, giấu đáp án tới khi ghi xong. Memory từng lượt: `supporting/claude_agent/m1..m4.json`.

| Câu | Claude | gemma | Ghi chú |
|---|:---:|:---:|---|
| 1 | đúng | đúng | |
| 2 | đúng | sai | Mắt xích Columbia–Forest Acres là suy đoán, đoạn văn không nói giáp ranh |
| 3 | đúng | sai | **Nghi rò rỉ:** Yankees → MLB không có trong m1, m2 nhưng xuất hiện ở m3 |
| 4 | đúng | sai | |
| 5 | đúng | đúng | |
| 6 | sai theo nhãn | sai | Nhãn MuSiQue lỗi: nối Cleveland, Ohio sang Cleveland, North Carolina |
| 7 | sai | sai | Bỏ bằng chứng vì lúc đọc chưa biết liên quan |
| 8 | đúng | sai | "16" so với nhãn "sixteen", tính là đúng |

- Đủ chuỗi: chấm bằng sự xuất hiện của đáp án là 7/8; Codex đối chiếu từng quan hệ là 5/8. Dùng 5/8. gemma 1/8.
- Khi gemma đọc memory do Claude ghi, nó cho cùng 6 câu đúng. Vậy trong 8 câu này, chỗ yếu của gemma là **ghi**, không phải đọc.

## Ý nghĩa
1. Kết quả của khâu trích bằng gemma không đại diện cho model mạnh.
2. Memory của Claude dài nhất 338/400 ký tự. Ở quy mô này memory không chật, nên phép ghép fact không có việc để làm. Chưa thử ngân sách nhỏ hơn hay tài liệu dài hơn.
3. Lỗi thật còn lại (câu 7) là **không biết điều gì sẽ liên quan**, không phải hết chỗ. Chỉ có một ca.

## Giới hạn
- n = 8. Claude không quên được các phần đã đọc, nên so sánh thiên vị cho Claude; câu 3 là dấu hiệu cụ thể.
- Claude có thể đã biết các sự kiện này từ huấn luyện.
- Phép thử sạch cần mỗi lượt là một phiên model mới, chỉ nhận memory và phần văn bản hiện tại.

## Đề xuất của Codex (lượt 5), chưa thử
Dành khoảng 100/400 ký tự cho các cặp thực thể *chưa rõ có liên quan*, kèm số đoạn, và chỉ nâng thành fact khi có bằng chứng. Novelty chưa kiểm tra.
