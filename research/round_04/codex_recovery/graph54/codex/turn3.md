## Phán quyết toán

**T5 đúng có điều kiện.** Cần một write cuối có writer cố định trong mọi thế giới, một thế giới khả thi với \(m=\bot\) có chi phí không quá \(b\), và log đầy đủ về đầu vào khai báo. Khi đầu vào phản thực chưa thấy, có thể đổi hàm tại điểm đó thành một giá trị khác tùy ý; nếu đã thấy, đầu ra chỉ bị ràng buộc khi cơ chế ổn định và tất định. T5 không bảo đảm rằng *giá trị log nào đó sẽ được chứng nhận*—chỉ rằng giá trị được chứng nhận phải là giá trị đã ghi. Các điều kiện và phát biểu nằm ở [method_v2.md:7](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/graph54/codex/method_v2.md:7) và [method_v2.md:59](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/graph54/codex/method_v2.md:59).

**T7(ii) đúng như một cận dưới để nhận dạng đầu ra của write \(j\)**, nếu chỉ có quan sát đã nêu và phép thử tại \(m,x'_j\) là cách duy nhất quan sát đầu ra đó. Nó không chứng minh phải thử \(m\) để phục hồi *tọa độ cuối*. Ví dụ nhỏ: \(m\) ghi \(p\), với \(p'\in\{0,1\}\) trên đầu vào mới; write sau đặt \(c:=0\). Không thử \(m\) vẫn xác định được \(c'=0\). Vì thế “hấp thụ” là một giải thích hợp lý cho tiết kiệm lượt chạy, nhưng hệ quả chỉ đứng vững tương đối với baseline phát lại cụ thể, không phải định lý về mọi baseline.

T7(i) còn cần cơ chế tất định, probe cô lập không tác dụng phụ và trả đúng kết quả tương ứng với phát lại; các giới hạn này có ghi ở [method_v2.md:66](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/graph54/codex/method_v2.md:66).

## Số liệu, P1–P7 và R1–R5

`.pilot54/*.jsonl` **không tồn tại trong workspace**. Tôi dùng Python được chỉ định để tính lại từ các tệp tổng hợp. Bảng cuối `method_v2.md` khớp `misspec.txt`: mọi tỷ lệ và số sai của năm điều kiện đều khớp. Không thể xác nhận lại từng seed từ JSONL. Cả hai lock hash đều hợp lệ.

- **P1 — chưa quyết được:** các tóm tắt cho thấy đối chiếu solver/oracle, nhưng `oracle.txt` chỉ liệt kê c1–c7 trong khi protocol yêu cầu c1–c8; thiếu raw.
- **P2 — không đạt theo protocol đã khóa:** `acyclic.txt` ghi hai gap `random/k0/tree`. `post/gap.py` cho thấy cả hai phụ thuộc vào `evidence`, và bỏ evidence thì gap biến mất. Đây là chẩn đoán có cơ sở, nhưng `trees()` không đưa nhân tử evidence vào phân loại rừng ([exp54.py:50](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/graph54/exp54.py:50)); hơn nữa `local()` không dùng evidence, còn exact solver có dùng ([solve.py:75](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/graph54/solve.py:75), [solve.py:181](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/graph54/solve.py:181)). Post giải thích được hai ca, chưa xác nhận mệnh đề rừng đã sửa.
- **P3–P7 — đạt trên aggregate của generator** theo các số trong `misspec.txt`, `horizon.txt`, `scale.txt`: lần lượt an toàn trong các ca sai hợp đồng đã khóa; tăng coverage; hiệu ứng lịch sử tăng theo horizon; đọc ẩn tạo lỗi; cắt giảm thời gian so với plain ở các cỡ đã khóa.
- **R1–R2 — đạt theo aggregate. R3–R4 — chưa quyết được về công bằng baseline. R5 — đạt theo số đã ghi.** R3 lần lượt là `10<364≤405<1125`, `113<529≤565<1431`, `37<387≤566<1648`, `989<3844≤3865<9432`. R4 saving báo cáo là 6,37% và 0,54%. Nhưng `rerun_memo` khởi tạo cache từ `P.pre_`; `P.pre_` bỏ `I.history` dù `Prob` có đọc lịch sử ([solve.py:19](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/graph54/solve.py:19), [solve.py:21](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/graph54/solve.py:21), [active54.py:35](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/graph54/active54.py:35)). Ở điều kiện tất định ổn định, baseline vì thế có thể chạy lại đầu vào đã có trong lịch sử.

## Probe, tuyên bố và bước kế

Đường quyết định hiện tại không đọc `L.t.target`; nhưng `Lab` giữ target, hàm thật và trạng thái đọc ẩn, đồng thời cấp `L` trực tiếp cho policy ([active54.py:9](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/graph54/active54.py:9), [active54.py:71](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/graph54/active54.py:71)). Vì không có sandbox, thí nghiệm không chứng minh cô lập thông tin; nó chỉ cho thấy code hiện tại không gọi các trường truth trong nhánh quyết định.

**Bảo vệ được:** suy luận min-plus chính xác tương đối với mô hình hữu hạn đã khai báo và kết quả mô phỏng trên generator. **Phải bỏ hoặc thu hẹp:** P2 như đã đo, tuyên bố tiết kiệm lượt chạy so với baseline mạnh, và mọi khẳng định đã kiểm chứng trên STRATUS/Kubernetes—method ghi rõ chưa tích hợp runtime ([method_v2.md:3](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/graph54/codex/method_v2.md:3)).

**Core Methodological Contribution:** cơ chế cốt lõi là suy luận chính xác trên hợp đồng hữu hạn và ngân sách sai lệch; không có thành phần học, và bằng chứng tổng quát hóa ngoài generator chưa có.

Hướng vòng sau có cơ sở nhất: đưa các ràng buộc provenance mơ hồ vào đồ thị nhân tử của quy tắc cục bộ—hoặc thu hẹp định lý để loại chúng—rồi khóa lại phép thử cây có kiểm tra đủ các nhân tử. Ở cùng vòng xác nhận, sửa cache baseline để chỉ tái sử dụng lịch sử khi điều kiện tất định và ổn định bảo đảm việc đó hợp lệ.

Lượt này chỉ đọc theo yêu cầu nên không tạo nhật ký trong `codex/`.
