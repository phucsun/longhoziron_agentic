## A. Phản biện độc lập

**Kết luận:** Giữ REFINE, nhưng bằng chứng hiện tại chưa đủ để nói đã xác định đúng cơ chế gây thất bại. Có hai phát hiện làm thay đổi đáng kể cách diễn giải.

### 1. Các lỗi có thể đổi kết luận

| Mức | Bằng chứng | Sửa tối thiểu |
|---|---|---|
| **Nghiêm trọng** | `filt.py`: cả 5 fold LS chọn δ im lặng = δ có tin = 1. S0 cũng chọn cả hai bằng 0,5. Vì vậy F hoàn toàn không phân biệt kết quả đọc. LS đang phạt việc từng đọc ở điểm cao. | Thêm đối chứng chỉ dùng lịch sử điểm, bỏ `non`. Đo lợi ích riêng của quan sát âm. |
| **Nghiêm trọng** | `ladder.py` tích luỹ **bằng chứng dương từ điểm tra cứu cũ** qua likelihood Gaussian. LS thực tế chỉ dùng điểm cũ để giảm xác suất. Hai phương pháp có thể cập nhật ngược chiều. | Chạy chính công thức LS trên ladder trước khi dùng ladder dự báo LS ở 112K. |
| **Cao** | `repair.duong()` chọn ngưỡng bằng nhãn của chính tập đánh giá. Đây là đường chi phí–recall hợp lệ để khảo sát thứ hạng, nhưng quá lạc quan cho chính sách triển khai. | Khớp ngưỡng trên tập huấn luyện, báo cả recall và chi phí thực đạt ngoài mẫu. |
| **Cao** | LS khớp P0 trên vòng đầu, M0 trên mọi vòng. C6 trộn hiệu ứng thay đổi mô hình nền với hiệu ứng F. C7 còn thay đổi đồng thời δ. | So cùng P0, cùng δ, chỉ bật/tắt cơ chế chuyển mục tiêu. Giữ thêm M0 hiện tại làm đối chứng thực dụng. |
| **Cao** | C5 chọn vòng còn thiếu, chunk từng im lặng, truy vấn do agent quyết định sau kết quả cũ. Mẫu số khớp trên quần thể rộng hơn. Tỉ số thấp có thể xuất phát từ độ khó, số vòng hoặc hiệu chuẩn sai. | So mô hình có/không có `non` trên cùng mẫu đánh giá, kiểm soát vòng, điểm cũ và độ giống. |
| **Cao** | `duong()` coi một vòng thành công khi giữ được bất kỳ chunk trúng nào. Tôi đếm **29/224 vòng trúng có nhiều chunk trúng**. Ngoài ra, vòng sau vẫn hưởng lịch sử đọc toàn bộ dù chính sách giả định đã bỏ chunk. | Báo thêm recall đoạn vàng và mô phỏng sổ/F chỉ cập nhật chunk thực đọc. |
| **Vừa** | `obs_e2.py` dùng `got` từ phản hồi thô, `loc` từ phản hồi qua parser. P7 âm thầm bỏ câu không ghép được đoạn vàng. | Báo hai đích raw/lead, kiểm đủ ID, ánh xạ đoạn và số chunk từng vòng. |

**Những phần đúng:** F cập nhật đúng chiều thời gian, chỉ dùng vòng trước. Chia fold theo câu tránh rò nhãn trực tiếp. `ladder.py` đúng Bayes theo mô hình sinh đã viết, kể cả biến G. Tuy nhiên s là xác suất bốc lại vị trí, xác suất thực sự đổi bằng \(s(1-1/n)\). Khi đọc hết và d đồng nhất, hụt không cung cấp thông tin tương đối về vị trí L. Lợi ích ladder chủ yếu đến từ tích luỹ điểm tra cứu.

### 2. Kiểm số và tiêu chí

Các bảng C, E, G khớp đầu ra đã cung cấp. Riêng 92/193 là độ ổn định của đoạn vàng còn thiếu có BM25 cao nhất, chưa đo trực tiếp nhu cầu thật. Câu “hết gây hại ở đuôi” quá mạnh khi mức 97% vẫn tăng 1,02 → 1,07.

- **C5:** khoảng chứa 1 dễ đạt khi thiếu lực thống kê. Cần kiểm trực tiếp chênh lệch giữa hai nhóm.
- **C6:** điều kiện chồng lấn. Khoảng [+1%; +4%] vừa “có hại” vừa “không hại”. Mã ưu tiên nhánh đầu nhưng khoảng [−20%; +4%] vẫn bị gọi “lợi không đáng kể”. Muốn kết luận tương đương, yêu cầu toàn khoảng nằm trong ±5%.
- **C7:** thắng S0 vẫn có thể thua M0. Chỉ chứng minh cải thiện tương đối.
- **112K:** `thutu()` bootstrap chênh lệch tuyệt đối, tiêu chí dùng phần trăm. Thiếu mã phán quyết tương ứng. Nếu M0 ≤1,1 thì tối đa giảm 9,09%, bất khả đạt 10%. Phải xét chạm trần trước quyết định loại. 20 vòng có thể tập trung ở rất ít câu.

## B. Nếu bắt buộc làm chạy tốt

**Tôi chọn sửa đúng một thứ: đưa bằng chứng dương từ điểm tra cứu cũ vào belief.**

Tôi chạy CPU trên 140 câu, cùng cách chia fold của `repair.py`, không sửa file.

| Mô hình | AUC vòng ≥2 | Δ log-loss | Δ chi phí 90–99% |
|---|---:|---:|---:|
| LS | 0,953 | +0,010 | −2,4% |
| M0 + số vòng | 0,947 | −0,023 | +15,1% |
| M0 + số vòng + độ giống | 0,956 | −0,030 | +13,9% |

AUC tăng ngay cả khi không biết kết quả đọc cũ. Tối ưu hiệu chuẩn đơn thuần khó cứu chi phí đuôi.

Thử thêm vào log-odds hiện tại một hệ số nhân với điểm BM25 cũ đã căn giữa trong từng vòng, suy giảm theo độ giống liên tiếp. Giữ nguyên F. Cơ chế này cho phép một chunk liên tục khớp mạnh được phục hồi sau lần reader hụt.

**Dự đoán thăm dò:** ở 14K cải thiện thứ tự dưới 3%, ở ladder 28 chunk giảm 5–12% so với quên. Phép thử rẻ nhất là chạy ladder cùng seed cho LS hiện tại và LS bổ sung trên cùng quỹ đạo. Nếu phiên bản bổ sung vẫn không thắng khi mục tiêu đứng yên, tra cứu yếu và còn nhiều dư địa, dừng hướng sửa này.