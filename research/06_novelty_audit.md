# 06 · Kiểm toán novelty

Mỗi dòng là một tuyên bố mới *có thể* đưa ra, kèm bằng chứng mạnh nhất chống lại nó. "Chưa tìm thấy" nghĩa là chưa tìm thấy trong phạm vi đã tìm, không phải là chưa ai làm.

| Tuyên bố | Bằng chứng phủ định | Kết luận |
|---|---|---|
| Học skill từ cặp đúng/sai cùng task | SkillForge, SkillCAT, TRACE, 2605.10999 | Không mới |
| Phát hiện bias khi chỉ đánh giá trên lượt agent mở skill | 2609.33153 §3.5 Eq. 2; Skill Following | Không mới |
| Cho skill ít dùng thêm lượt thử | PAWL Algorithm 1; COBRA-Skills §3.2 | Không mới |
| Kiểm regression trước khi thêm skill | EvoSkillQA, Regression Tax | Không mới |
| Dùng consistency để duyệt skill | 2609.25299 cổng C2–C3 (đo độ giống trace) | Phần outcome Pass^k còn hở, đóng góp nhỏ |
| Tối ưu cho xác suất đúng cả k lần | InfAlign §4.3 Worst-of-N | Không mới về toán |
| Phân biệt regression thật với nhiễu | 2611.33943; 2609.33153 §3.7 | Không mới |
| Chặn tỷ lệ đơn vị bị hại từ ít lượt lặp | Kline & Walters 2021; Kallus 2022 | Không mới |
| Nhãn kết quả có cần cho contrastive induction không | Demystifying §5.4; 2512.13598 | Không mới |
| Xác định bước gây lỗi bằng can thiệp và replay | Causal Agent Replay, REFLECT, CausalFlow, 2608.19760, CreditBench | Không mới |
| Dùng counterfactual rẽ nhánh để cập nhật skill | CoEvolve, trên ALFWorld và WebShop | Không mới |
| Replay định vị lỗi rồi kiểm lesson với bản không lesson | DCB (AAMAS 2027 Findings theo comment tác giả) | Không mới |
| Can thiệp lên một hành động có giúp học skill không | 2612.10564: không, trên 12 task tất định | Đã có câu trả lời nhỏ |
| Hiệu ứng ở task nguồn có dự báo lợi ích held-out không, **ở cấp skill** | SkillSandbox §5.1: hầu như không trên ALFWorld | Đã có câu trả lời |
| Như trên, **ở cấp quyết định**, có δ kèm bất định và đối chứng ghép cặp | Chưa tìm thấy | **Khe hẹp còn lại** |

## Tuyên bố đã phải rút
- "Lần đầu nối causal step attribution với skill transfer" có trong bản D2 gửi Codex. Codex tìm ra CoEvolve, Claude kiểm bài gốc và xác nhận. Claude tìm thêm DCB và 2612.10564. Tuyên bố này **sai và đã bỏ**.

## Độ bền của khe hẹp còn lại
- Bốn bài gần nhất đăng từ 10/2026 đến 12/2026. Nguy cơ bị làm trước rất cao.
- CreditBench đã công bố nhãn δ cho 2.589 bước. Một nhóm khác chỉ cần thêm bước sinh lesson và đánh giá held-out.
- Kết quả âm sẽ bị so với 2610.22984 và 2610.10088. Kết quả dương sẽ bị so với CoEvolve.

## Kiểm chứng lại
Mọi ID arXiv mở được tại `https://arxiv.org/abs/<ID>`. Metadata lấy từ arXiv API, lưu ở `supporting/arxiv_metadata.json`. Trước khi đầu tư quá phép thử loại sớm, cần tìm lại với các từ khoá: *counterfactual replay skill transfer*, *decision-level credit lesson generalization*, *pivot step skill distillation*, và xem các bài trích dẫn CoEvolve, CreditBench, SkillSandbox.
