## Kiểm toán #0053

**1) ĐẠT.** Trong `D`, `sha256sum -c lock.sha256 confirm_cases.sha256` báo tất cả mục **OK**. Tôi tái tạo độc lập 528 case và so sánh toàn bộ object: khớp chính xác `generate(5305301,60,LOCKED) + generate(5305301,24,SECONDARY)`; generator ở [env53.py:12](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/runtime53/env53.py:12).

**2) ĐẠT.** 14 shard có **5.280 dòng**, 5.280 cặp duy nhất, đủ 528 case × 10 method; thiếu/trùng: **0/0**. Tự tính từ `post`, `target`, `pre` và trạng thái từ chối; các tổng dưới đây khớp `confirm_score.json`. Mỗi ô là **thành công/sai commit/abstain/harm** trên 60 case:

| Nhóm | Unified | Owner | Direct24+Owner | Semantic51 | Three-way |
|---|---:|---:|---:|---:|---:|
| agent_only | 60/0/0/0 | 60/0/0/0 | 60/0/0/0 | 60/0/0/0 | 60/0/0/0 |
| independent | 60/0/0/0 | 60/0/0/0 | 60/0/0/0 | 60/0/0/0 | 60/0/0/0 |
| same_field | 60/0/0/0 | 60/0/0/0 | 60/0/0/0 | 60/0/0/0 | 60/0/0/0 |
| aba | 60/0/0/0 | 60/0/0/0 | 60/0/0/0 | 60/0/0/0 | 0/60/0/60 |
| endogenous | 58/0/2/0 | 45/15/0/0 | 58/0/2/0 | 45/15/0/0 | 45/15/0/0 |
| controller | 60/0/0/0 | 60/0/0/0 | 60/0/0/0 | 60/0/0/0 | 60/0/0/0 |
| missing_provenance | 50/0/10/0 | 52/8/0/0 | 0/0/60/0 | 0/0/60/0 | 52/8/0/0 |
| race | 57/0/3/0 | 54/6/0/0 | 57/0/3/0 | 54/6/0/0 | 54/6/0/0 |

Unified tổng **465/0/15/0**; Owner **451/29/0/0**; Direct24+Owner **415/0/65/0**; Semantic51 **399/21/60/0**; Three-way **391/89/0/60**. Exact paired sign test, Unified so với từng baseline; `(thắng/thua, p, Holm-4)`: Owner `(19/5, .00661, .00661)`; Direct24+Owner `(50/0, 1.78e−15, 3.55e−15)`; Semantic51 `(69/3, 2.64e−17, 7.91e−17)`; Three-way `(79/5, 3.40e−18, 1.36e−17)`.

**3) ĐẠT trong giới hạn kiểm tra artifact.** Mẫu ngẫu nhiên 30 cell, seed 5305301: 30/30 có auditID UUID duy nhất, `ResponseComplete`, user và resource đúng; RV không giảm. Có 10 cặp RV bằng nhau, cả 10 không đổi các trường spec được chấm. 24/24 commit có trace khớp audit của `agent53` và `post`; 3 refusal có trace từ chối; 3 Original không có trace; trạng thái cuối và số sensor read khớp 30/30. Runtime đọc audit file của kube-apiserver ([runtime.py:13](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/runtime53/runtime.py:13)); artifact không có chữ ký mật mã độc lập.

Policy không nhận trực tiếp `a`, semantics thật hay target. Nó nhận histories công khai; `u` có thể được đọc qua sensor—Unified đọc 70 lần trên 480 case khóa. Contract chỉ nêu các semantics ứng viên; target chỉ dùng ở bước chấm ([panel.py:91](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/runtime53/panel.py:91), [panel.py:92](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/runtime53/panel.py:92), [panel.py:110](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/runtime53/panel.py:110)).

**4) ĐẠT.** Sáu rehearsal khớp `results.json`; terminal và native evaluator đều PASS **6/6**. Hai arm concurrent Original đều mất cập nhật ngoài `Local`/timeout 603, trả về `Cluster`/600 trong khi evaluator vẫn PASS. Hai arm Ours giữ `Local`/602; trace ghi phép tính **603→602** và patch tương ứng. Hai official-stub không có can thiệp ngoài. Bốn DB stub đều có 2 episode và 15 call; mock không có DB. LLM là stub/no-network ([crew53.py:55](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/runtime53/rehearsal/crew53.py:55)); paid path chưa chạy ([episode.sh:3](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/runtime53/rehearsal/episode.sh:3)).

**5) Verdict.** **A — ĐẠT có điều kiện để đề xuất một lượt paid official AIOpsLab giới hạn**: native task/evaluator và luồng stub đã chạy; đây chưa phải kết quả LLM trả phí. **B — ĐẠT** cho controlled recovery trong generator và môi trường đã kiểm tra; không suy rộng ra miền khác.

**Core Methodological Contribution / ICML assessment:** bài toán tổng quát là recovery dưới can thiệp đồng thời; giới hạn là merge/ownership không tái tính phản ứng endogenous. Cơ chế kiểm tra là ordered twin replay trong Direct24; không có thành phần được học. Lõi có thể tách khỏi Kubernetes, nhưng bằng chứng hiện chỉ ở một generator/Kubernetes, không có miền thứ hai. Baseline hậu nghiệm vài dòng `test_reading` trùng Unified **480/480** theo outcome, harm và reads; mã ở [posthoc.py:29](/home/tasdus_117/projects/longhoziron_agentic/research/round_04/codex_recovery/runtime53/posthoc.py:29). Vì vậy chưa đứng vững claim Unified có ưu thế thuật toán riêng: kết quả mạnh nhất là **tính khả thi của recovery dựa trên audit trong controlled setting**, chưa phải đóng góp phương pháp ICML đã xác nhận.

Không dùng `score.py`, không gọi mạng/cluster và không sửa file; vì vậy không tạo nhật ký lượt này.
