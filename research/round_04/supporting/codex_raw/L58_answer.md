**Kết luận:** Chưa thấy CRITICAL hay nhãn vàng sai trong 20 cặp. Có 8 MAJOR cần xử lý trước khi diễn giải kết quả.

### 1. DEV-2, gate và kiểm mắt xích

| Mức | File:dòng | Tái hiện → sửa tối thiểu |
|---|---|---|
| MAJOR | `verify/gate_real.py:23–25` | `same=False` vẫn được tính vào điểm chính sách ghép. Cho hai nhánh khác quỹ đạo nhưng cùng ID sẽ thấy. → Chỉ tính trên cặp hợp lệ, báo mẫu số riêng. |
| MAJOR | `verify/links.py:36–37` | Trích dẫn có một cụm 5 từ thật và thêm giá trị bịa. `IX.src` tìm được nguồn gần nhất, rồi giá trị bịa vẫn `VERIFIED` do nằm trong `e`. → Yêu cầu giá trị xuất hiện trong nguồn truy được. |
| MAJOR | `verify/size_test.py:8–9` | Cắt bỏ phần assistant tắt thinking của prompt gốc, không đặt `think=False` cho Qwen. Ngân sách 300–600 token có thể bị reasoning chiếm. → Tắt thinking như `run_strong.py`, kiểm `done_reason`. |
| MINOR | `verify/queue_gate.sh:5` | E2 hoặc Q lỗi vẫn chạy tiếp, cuối cùng có thể trả mã thành công của DEV. → Kiểm mã thoát từng lệnh. |
| MINOR | `verify/an_dev2.py:25` | Thêm một dòng trùng ID vào `dev1_T5-link.jsonl`, kiểm `dup` bỏ sót nhánh này. → Kiểm số dòng và ID cả `lk`. |
| MINOR | `verify/links.py:40–42` | `differs([], cand)` truy cập `S[-1]` trước kiểm tra rỗng. → Trả `False` ngay khi `not S`. |

### 2. Phép đo `ansq`

**Tính lại độc lập** từ log gốc, chuẩn hóa đáp án và đối chiếu tiêu đề vàng:

| Log | Đúng | Sai cầu nối | Sai khác | Sai dài |
|---|---:|---:|---:|---:|
| E2 | 182 | 7 | 25 | 18 |
| B1 | 189 | 7 | 23 | 20 |

Cả tám số khớp `ansq.txt`. Tuy nhiên phép đo chưa hoàn toàn đúng mô tả.

| Mức | File:dòng | Tái hiện → sửa tối thiểu |
|---|---|---|
| MAJOR | `verify/ansq.py:15–19` | Đáp án dài bị gán `p=''`, suy ra `h(pw,j)` luôn sai. Toàn bộ tỷ lệ củng cố nhóm sai dài bằng 0 do mã. → Đo theo đáp án con thực sự dùng hoặc ghi N/A. |
| MAJOR | `verify/ansq.py:15–16` | B1 có 12 lượt đáp án dài mà mảnh cuối là `Unknown`, gồm `hqa-31`, `hqa-62`. T5-last thật bỏ qua `Unknown`, phép đo lại chọn nó. Truy vấn chung cũng cắt 120 ký tự khác `loop.py:69`. → Dùng chung hàm tạo truy vấn với loop. |
| MINOR | `verify/ansq.py:9–10` | `2wiki-8486` coi `Chile` là cầu nối vì nằm trong `Acta General de Chile`. → So khớp tên chuẩn hóa hoặc đổi mô tả thành khớp chuỗi con. |

### 3. SUP-1

Đã đọc **đủ C00–C19**, cả hai phiên bản mỗi cặp. Không thấy sai `suf`, `gold`, `cand_ok`; đúng phân bố E/R/M = 7/7/6. Mỗi cặp thay đúng một mảnh. Không thấy trường nhãn được đưa trực tiếp vào prompt.

| Mức | File:dòng | Tái hiện → sửa tối thiểu |
|---|---|---|
| MAJOR | `strong/an_sup1.py:29–33,39` | Lượt chưa chạy và lượt gọi công cụ đều bị chấm `1-y`, trái tiêu chí dòng 16. Chạy phân tích khi log mới có vài lượt sẽ thấy BA bị kéo xuống. → Tách chưa chạy, bị loại và đầu ra hỏng; so trên mẫu chung hợp lệ. |
| MAJOR | `strong/run_strong.py:60–63`, `an_sup1.py:39` | `plan` có `tool=1` vẫn được dùng tạo `fill` và chấm `code`; chỉ kiểm cờ của lượt cuối. → Loại cả chuỗi phụ thuộc kế hoạch nhiễm công cụ. |
| MAJOR | `strong/run_strong.py:27–35,42–47` | Codex dùng model mặc định, SYS nằm trong user message; model local bị giới hạn 900 token. Cache chỉ khóa theo ID, đổi prompt/model rồi chạy lại vẫn lấy kết quả cũ. → Ghim phiên bản, lưu cấu hình và hash prompt, kiểm cắt đầu ra, báo rõ khác biệt ngân sách. |
| MINOR | `strong/an_sup1.py:10` | Kế hoạch tham chiếu `#9` chưa tồn tại vẫn có thể qua `code` vì `if int(r) in V` bỏ qua nó. → Bắt buộc mọi tham chiếu đã được giải. |
| MINOR | `strong/an_sup1.py:33–35,47–48` | Khoảng tin cậy BA in ngay sau AUROC dễ bị đọc nhầm; mốc BM25 đã khóa bị thay bằng tỷ lệ trùng từ. → Gắn nhãn CI và bổ sung BM25. |

**Cô lập:** Thư mục tạm và các cờ vô hiệu hóa là hợp lý, nhưng `read-only` không chứng minh không thể đọc ngoài thư mục tạm. Claude còn ghi cứng `tool=0` (`run_strong.py:23`). Chưa thấy bằng chứng rò nhãn thực tế. Bộ C có dấu hiệu phụ theo khuôn câu, chẳng hạn `a different state`, `a separate village` chỉ xuất hiện ở bản thiếu.

**Đã đọc, chưa thấy lỗi khác:** `queue_size.sh`, thứ tự T5-last trong `loop.py:72` (đảo cả vòng lẫn mảnh), quy tắc `route`, công thức BA/TPR/FPR/F1/AUROC và bootstrap theo cặp trên dữ liệu đầy đủ.

**Chưa kiểm:** Chưa tính lại toàn bộ BM25 và tỷ lệ truy hồi trong `ansq.txt`, chưa kiểm nghiệm cô lập lúc chạy hoặc kết quả SUP-1 hoàn chỉnh. Chỉ đọc, không sửa file, không gọi model hay tác nhân khác.