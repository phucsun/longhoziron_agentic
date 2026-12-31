## 1. Chẩn đoán từ dữ liệu thực

Tôi đọc trực tiếp trường `M` của 20 câu trong `reverse.jsonl`, mỗi câu có 4 rollout, tổng cộng 80 quỹ đạo.

Dùng `phi` cuối ≥ 0,5 làm đại diện cho trả lời đúng, theo cách tính xác suất trong `run.py`. Đây là proxy dựa trên token đầu, chưa phải exact match.

| Diễn biến thành phố đáp án trong memory | Số rollout | Sai |
|---|---:|---:|
| Không được lưu ngay từ bước 1 | 16 | 16 |
| Được lưu nhưng mất ở bước 2 | 23 | 23 |
| Còn ở bước 2 nhưng mất ở bước 3 | 7 | 7 |
| Được giữ xuyên suốt | 34 | 4 |

**46/50 lỗi đi kèm việc mất thành phố đáp án. Điểm nghẽn lớn nhất là bước 2.**

Đặc biệt, trong 23 trường hợp mất đáp án ở bước 2, có 21 trường hợp bước 1 đã lưu đủ cả ba thành phố.

Ví dụ seed 12, rollout 2:

```text
M1: Clara→Vienna; Hugo→Rome; Carl→Paris
M2: Karl↔Clara; Dora↔Hugo; Carl→Paris
M3: giống M2
```

Model đã nhận đúng quan hệ Dora–Hugo nhưng xóa chính Rome, thông tin cần nối với Hugo.

Nguyên nhân cấu trúc là memory giới hạn ba fact, trong khi sau bước 2 cần sáu fact để bảo toàn ba chuỗi ứng viên theo biểu diễn hiện tại. Danh tính founder chỉ xuất hiện ở bước 3.

## 2. Ba thay đổi phương pháp

### A. Hợp thành quan hệ ngay khi ghi memory

**Gốc:** MemAgent với recurrent memory dạng triple.

**Trước**
```python
M = LLM_rewrite(M + chunk, max_facts=3)
```

**Sau**
```python
edges = extract(chunk)
M = compose_matching_edges(M, edges)
M = retain_distinct_paths(M, budget=3)
```

Ví dụ:

```text
Hugo born_in Rome + Dora married_to Hugo
→ Dora spouse_birth_city Rome
```

Quan hệ dẫn xuất thay thế hai fact nguồn. Ba slot đủ chứa ba ứng viên hoàn chỉnh cho bước cuối.

**Cơ chế:** giảm số slot cần thiết bằng phép hợp thành quan hệ, thay vì buộc model chọn ứng viên trước khi có bằng chứng phân biệt.

**Gần nhất:** HippoRAG và các phương pháp suy luận trên knowledge graph đã khai thác đường nối thực thể. Phần cần kiểm tra novelty là hợp thành rồi xóa cạnh nguồn ngay trong cập nhật streaming dưới ngân sách cố định. Phép hợp thành tự thân đã rất cũ.

**Không giúp:** câu hỏi cần thực thể trung gian, quan hệ nhiều-nhiều hoặc extraction sai.

**Baseline nguy hiểm nhất:** lưu ba dòng `Dora|Hugo|Rome` bằng prompt thông thường.

**Pilot:** dùng lại 80 `M1`, chạy lại hai bước cuối cho phương pháp và baseline, cùng giới hạn token. Loại nếu tăng dưới 10 điểm phần trăm exact match hoặc thua baseline ba cột. Kiểm tra thêm `two.jsonl` để phát hiện regression.

### B. Chỉ đọc lại nguồn khi chuỗi truy vấn bị đứt

**Gốc:** MemAgent kết hợp truy xuất kiểu IRCoT.

**Trước**
```python
answer = LLM(question, M_final)
```

**Sau**
```python
path = trace_from_question(M_final)
while path.incomplete and reads < 2:
    chunk = locate(path.frontier, path.missing_relation)
    path = extend(path, chunk)
answer = read(path)
```

Trong ví dụ trên, khi đã xác định Dora và Hugo, chỉ đọc lại đoạn chứa nơi sinh của Hugo.

**Cơ chế:** dùng sự thiếu hụt một cạnh cụ thể để kích hoạt phục hồi. Không cần giữ mọi ứng viên trong working memory.

**Gần nhất:** IRCoT, Self-Ask và FLARE đều có truy xuất thích ứng. Khác biệt dự kiến là điều kiện kích hoạt dựa trên cạnh bị thiếu trong đường truy vấn đã xây dựng, cùng việc chỉ sửa phần thiếu. Rủi ro trùng prior khá cao.

**Không giúp:** không được đọc lại nguồn, hoặc memory chứa cạnh sai nhưng nhìn vẫn hoàn chỉnh.

**Baseline nguy hiểm nhất:** đọc lại toàn bộ tài liệu bằng một lần inference.

**Pilot:** replay 80 `M3`, lập chỉ mục tên thực thể từ nguồn, tính cả token đọc lại. Loại nếu accuracy thấp hơn full-context quá 5 điểm phần trăm hoặc tiết kiệm dưới 30% input token. Tính riêng chi phí lập chỉ mục.

### C. Bỏ lần ghi cuối, chuyển thẳng sang trả lời

**Gốc:** MemAgent cập nhật memory sau mọi chunk.

**Trước**
```python
M3 = rewrite(M2, C3)
answer = read(Q, M3)
```

**Sau**
```python
answer = read(Q, M2, C3)
```

**Cơ chế:** khi đã tới cuối tài liệu, không còn nhu cầu duy trì trạng thái cho bước tiếp theo. Bỏ một lần sinh memory có thể tránh xóa bằng chứng và giảm chi phí.

**Gần nhất:** recurrent compression với phần ngữ cảnh gần nhất giữ nguyên, chẳng hạn AutoCompressors. Ngoài ra, `phi` tại bước 2 trong pilot hiện tại đã đo gần đúng chính thao tác đọc này. Đóng góp tiềm năng rất mỏng.

**Không giúp:** bằng chứng đã mất trước bước cuối hoặc chunk cuối quá dài.

**Baseline nguy hiểm nhất:** giữ nguyên chunk cuối như một sliding window.

**Pilot:** so sánh trực tiếp `phi|g|2` và `phi|g|3` đã có, sau đó kiểm tra bằng greedy exact match. Loại nếu giảm accuracy trên 2 điểm phần trăm hoặc tiết kiệm dưới 15% tổng token suy luận.

## 3. Tôi chọn A

A tác động trực tiếp vào cơ chế gây mất đáp án ở bước 2, nơi có 23/50 lỗi quan sát được. Nó cũng có thể hoạt động trong điều kiện streaming nghiêm ngặt.

**Điểm yếu lớn nhất:** reviewer hoàn toàn có thể xem đây là phép JOIN trong cơ sở dữ liệu được áp dụng vào memory. Nếu prompt ba cột đạt kết quả tương đương, tôi sẽ loại A ngay. Muốn đáng nghiên cứu, phải chứng minh lợi ích khi quan hệ thay đổi và model tự xác định được phép hợp thành, không hard-code bài founder.

Cả ba pilot đều chỉ cần inference local, nên đặt giới hạn chạy 55 phút. Tôi chưa chạy benchmark mới. Các nhận định về HippoRAG, IRCoT, Self-Ask, FLARE và AutoCompressors dựa trên kiến thức huấn luyện, chưa đối chiếu bài gốc. **Chưa có phương pháp nào được xác nhận novelty hoặc cải thiện thực nghiệm.**