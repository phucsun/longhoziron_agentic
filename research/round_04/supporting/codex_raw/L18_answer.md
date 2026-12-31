# Phản biện độc lập tài liệu 32

**Quyết định: REVISE.** Giữ E2, B1, P4 theo protocol đã khóa. S đáng kiểm tra, nhưng chưa đủ bằng chứng để ưu tiên làm phương pháp chính.

Tôi đọc **88 dòng hoàn chỉnh đầu tiên của `e2.jsonl`**, tái tính bằng Python độc lập, sử dụng `found` để xác định thông tin thực sự tới lead. Không sửa file, không chạy model.

## 1. Kiểm định số liệu và thiên lệch

**Dữ kiện.** Tái lập được mục 2, kể cả lấy mẫu ghép cặp seed 0.

| 2Wiki | Trùng tên | Kể cả lồng tên |
|---|---:|---:|
| 14K | 9/128 | 26/128 |
| 112K | 14/128 | 35/128 |
| 112K rút còn 100 đoạn | 3/128 | 6/128 |

83 câu đầu có 23 lần kích hoạt trên 9 câu, chỉ một câu A sai. Tuy nhiên, lồng tên có thể gây dương giả nên chưa thể gọi đây là cận dưới của mơ hồ thực sự.

Mục 3 cũng tái lập được trên 85 câu.

| Điều kiện | n | A đúng | F đúng | G đúng |
|---|---:|---:|---:|---:|
| Đứng ≥3 liên tiếp | 13 | 4 | 7 | 10 |
| Đứng ≥2 liên tiếp | 19 | 10 | 13 | 15 |
| Còn lại | 66 | 55 | 55 | 56 |

Xác nhận 167/339 lượt đứng, 53/380 trích dẫn mở đầu theo regex, 27/342 truy vấn lặp sau chuẩn hóa trên 87 câu.

**Sai lệch định nghĩa.** `stall.py:ev,flags` bỏ trích dẫn dưới ba từ phân biệt, dùng containment 80% bất đối xứng, bỏ qua `answer` và nguồn. Đây là độ mới từ vựng gần đúng. `e2.py:parser` còn ghi từng truy vấn thành một round dù nhiều truy vấn có thể cùng một lượt lead. Chỉ **8/20** câu sai *kết thúc* bằng hai lượt đứng, 9/20 từng gặp hiện tượng này.

**Có nhiễu độ dài rất mạnh.** Trong 88 câu, cả chín câu sai có đứng đều dài 14–16 truy vấn. Mọi trajectory từ sáu truy vấn trở lên đều từng đứng hai lượt. Không có nhóm đối chứng cùng độ dài ở vùng này.

Tôi kiểm theo mốc cố định, chỉ lấy câu đã tới mốc, xét hai truy vấn gần nhất.

| Mốc | Đứng, A đúng | Không đứng, A đúng |
|---|---:|---:|
| 3 | 3/6 | 17/24 |
| 4 | 4/8 | 10/16 |
| 5 | 1/7 | 7/11 |

**Suy luận.** Tín hiệu còn đáng khảo sát, mẫu quá nhỏ để kết luận. Nên ngẫu nhiên hóa hành động tại cùng tiền tố, cùng ngân sách còn lại. Ghép theo tổng chiều dài cuối cùng có nguy cơ điều kiện hóa trên hậu quả của bế tắc.

## 2. S có hơn bắt trả lời sớm?

**Về nguyên lý, có**, nếu nguồn bổ sung thông tin phân biệt đã mất. F trong `e2.py:fnd` dùng toàn bộ lịch sử A, chưa đo bắt trả lời ngay lúc báo động.

- **Có thể cứu:** dòng 40, `2wiki-10937`. Tái dựng xác nhận đoạn 54 và 60 cùng chunk 1. Liệt kê lại chunk có thể tìm Phil Goldstone, rồi hỏi chunk 0, đoạn 23. Chỉ mở đoạn 54 vẫn sai phim.
- **Không cứu bằng mở nguồn đã trích:** dòng 36, `2wiki-2184`. Chỉ nhận đoạn Countess 54, trong khi tên mẹ nằm ở đoạn Duke 87, chunk khác. Cần truy vấn mới.
- Dòng 38, `7612`, F đã đúng. Dòng 50, `12374`, hai lượt đầu đều rỗng, S chưa có nguồn để mở.

Chưa có ca nào chứng minh phản thực S thực sự cứu được.

## 3. P5a/P5b chưa đủ công bằng

**P5a.** Khóa trước B1 là tốt, nhưng sau 85 câu A. `CRITERIA.md` ghi 86–256 chưa đọc, trong khi mục 3 đã dùng 87. Cần lưu mốc khóa, báo riêng phần chưa xem và từng tập.

3% tương ứng ít nhất 8/256. Ngay 8/256 có CI95 Wilson khoảng 1,6–6,0%. Giữ ngưỡng vận hành, báo bất định. G đúng không cần thiết cũng không đủ cho S thắng. Dòng 37 `hqa-29` A đúng, F sai, G đúng. Dòng 42 `8702` vàng lẫn chương trình truyền hình với bài hát. Kiểm nhãn mù và báo cả strict.

**P5b.** So temperature 0 và 0,7 trên cùng câu mới, nhiều seed, khóa n, tỷ lệ tương đối, CI và tỷ lệ cứu ròng. Giảm hơn nửa số lần đứng chưa chứng minh hết lợi ích. Với bất đồng 15%, phát hiện +3 điểm cần khoảng 1.307 câu ghép cặp (`L17_answer.md`, §5).

## 4. Prior work

[ReadAgent](https://arxiv.org/abs/2402.09727) đã mở nguyên văn từ gist khi thiếu chi tiết. [CANOPY](https://arxiv.org/abs/2610.00923) đã kết hợp nén đa độ chi tiết với truy hồi bổ sung khi critic đánh giá thiếu bằng chứng. Venue cả hai chưa xác minh.

Phần còn đáng kiểm là dùng độ mới quan sát được ngoài reader để điều khiển truyền nguồn và liệt kê trong QA phân tán.

## 5. Lỗ hổng 2×2

Chạy đủ bốn ô, ước lượng tương tác `M11−M10−M01+M00`. Chặn theo M11 thắng có thể bỏ sót hiệu ứng đối nghịch. Tiêu đề + ID chưa kiểm nghiệm mở nguyên đoạn của S. Câu lân cận có thể tự tiết lộ chủ thể, nên là đối chứng mạnh có thông tin. Cân cả token sinh danh sách, đọc lại, lead và lịch sử tích lũy.

## 6. Thứ tự tiếp theo

E2/B1/P4 → P5a và kiểm nhãn → P5b → replay ghép cặp tại báo động → 2×2 và end-to-end trên câu mới.

**Kết luận nói quá nhất là gọi 4/87 là trần lợi ích.** Đó chỉ là giao của ba điều kiện quan sát được. Chưa đo lợi ích nhân quả của S, cũng chưa đủ để loại APR.