## 1. Tiền xử lý và ngữ nghĩa

Không thấy dùng chung bước tiền xử lý: `ve57` lấy `f,D` qua `asim`, còn oracle tự khai báo các hàm cơ chế. Tôi đối chiếu các hàm này với đặc tả; biểu thức và `QUIET` khớp. Cả hai cùng dựa trên các giả định của đặc tả:

- **Lớp đọc:** `ve57` gộp vị trí khi cặp `(giá trị factual, mô tả counterfactual)` giống nhau; oracle vét từng vị trí thô. Cách gộp giữ đủ thông tin nếu vị trí từng đối số độc lập, như đặc tả quy định. [ve57.py:29](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async57/ve57.py:29), [SPEC_ORACLE.md:8](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async56/SPEC_ORACLE.md:8)
- **Cửa sổ:** hai bên dùng đúng `[slot−1−delta, slot−1]`; cửa sổ level `[p−Lam−delta, p]` cũng khớp. [ve57.py:25–34](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async57/ve57.py:25), [oracle_codex.py:105–106](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async56/oracle_codex.py:105)
- **Level và θ:** giá trị factual trước write dùng `init`; mỗi lần đọc counterfactual có lựa chọn riêng cho từng đối số và từng latch-read. θ được chia sẻ theo mechanism ở cả hai. [ve57.py:36–48](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async57/ve57.py:36), [ve57.py:65–81](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async57/ve57.py:65), [SPEC_ORACLE.md:10–13](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async56/SPEC_ORACLE.md:10)
- **Latch chưa chạy:** `ve57` coi biến latch không có trong `I["latches"]` là 0; oracle không xử lý được trường hợp đó và ném `KeyError`. [ve57.py:20–28](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async57/ve57.py:20), [oracle_codex.py:140–148](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async56/oracle_codex.py:140)

`trig` không thuộc `SPEC_ORACLE`; `ve57` và `solve56` dùng cùng điều kiện trigger. [ve57.py:45–48](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async57/ve57.py:45), [solve56.py:79–80](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async56/solve56.py:79)

## 2. Lỗ hổng kiểm tra chéo

`check57.py` chỉ gọi oracle cho ca nhỏ, không bật `trig` và không sinh latch-triggered; các ca oracle vượt cap bị bỏ qua. Generator lấy reads bằng `random.sample`, nên không tạo hai đối số đọc cùng một biến. [check57.py:9–17](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async57/check57.py:9), [asim.py:19–23](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async56/asim.py:19)

Bốn file `check.*` ghi **0 lệch SAT**, **0 lệch oracle** trên 14.409 ca oracle, nhưng bỏ 111 ca vì cap 300.000; SAT chỉ so kết quả chứng nhận duy nhất/abstain, không so tập giá trị đầy đủ. Vì vậy các ca khó, reads trùng và tập counterfactual không-singleton là vùng kiểm tra yếu. Kết quả nằm ở [conf/check.0](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async57/conf/check.0) đến [conf/check.3](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async57/conf/check.3).

Tôi dựng ca latch chưa chạy dựa trên cấu trúc simulator: pool đọc có thể chứa latch trước đó, nhưng `I["latches"]` chỉ giữ latch đã fire. [asim.py:21–22](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async56/asim.py:21), [asim.py:41–44](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async56/asim.py:41). `ve57` trả `{l4: {0}}`; oracle dừng ở `KeyError('l2')`. Đây là lỗ hổng của oracle, chưa phải bằng chứng `ve57` sai. Các dòng `conf/decide.*.err` đều rỗng. Trong `decide.*`, 8 seed đều không lệch SAT; có một kết quả sai so với truth ở điều kiện `bound_broken` của seed 7, nơi `true_delta=4` nhưng `delta=1` — ngoài giả định cửa sổ. [conf/decide.7](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async57/conf/decide.7)

## 3. Ca nhỏ đối chiếu trực tiếp

Tôi chạy `ve57.sets` và oracle trên ba instance tự dựng; cả ba khớp:

- `sum(1,1,0)`, hai đối số cùng đọc `s0`, có một write agent rồi một write ext: cả hai trả `{l0: {2,3,4}}`.
- Hai đối số cùng đọc `l0`, với một vị trí có thể trước khi latch chạy: cả hai trả `{l0: {2}, l1: {2,4}}`.
- Level và latch dùng chung mechanism, θ candidates `[(1,0,0),(0,1,0)]`: cả hai trả `{l0: {1,4}}`.

Python thường không import được `asim` trong sandbox do thiếu `numpy`; các ca này chạy với shim `f,D` dùng đúng công thức trong `model.py`. **Chưa tìm thấy mismatch của `ve57`** ở các trường hợp mục tiêu.

## 4. Công bằng phép đo `exp57.py`

Hai bên cùng Python, cùng instance và cùng timer; phép đo bao gồm tiền xử lý lẫn giải. Nhưng **không dùng cùng encoding**: `solve56` dựng CNF SAT; `ve57` dựng lớp/factor rồi bucket elimination, đôi khi mới gọi SAT. Đây là so sánh end-to-end hợp lý cho hai cài đặt, không phải so sánh hai bộ giải trên cùng mã hóa. [exp57.py:8–13](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async57/exp57.py:8), [exp57.py:37–43](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/async57/exp57.py:37)

Điểm cần dè chừng: `ve57` luôn chạy trước SAT; ca chạm cap 20 giây bị ghi `None`, không giữ thời gian censor; `rss_mb` là peak của cả process nên không quy được cho từng solver. Không có file nào được sửa hoặc ghi nhật ký theo yêu cầu chỉ đọc.
rc 0
