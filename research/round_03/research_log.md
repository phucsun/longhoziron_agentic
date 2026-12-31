# Research log · vòng 3

**Đổi triết lý:** bài toán cũ được chấp nhận; chỉ loại khi *cơ chế* trùng. Không dùng Codex. Subagent Claude không phải external review.

## Phase A
- Nguồn venue: file JSON chính thức `<site>/static/virtual/data/<conf>-orals-posters.json` của NeurIPS, ICLR, ICML 2025–2026. Trường `sourceurl` ghi rõ track.
- **Đính chính vòng 2:** SlopCodeBench thuộc *Evaluations & Datasets Track* của NeurIPS 2026, không phải main track. FGSE (2611.14326), MMPO (2605.30159), Bits Beat Tokens đã vào NeurIPS 2026 main track; ACON vào ICML 2026.
- OpenReview trả 403 kèm yêu cầu xác minh chống bot. Không vượt qua. Vì vậy **không có** phân tích reviewer comments.
- 26 bài đã tải; ba subagent đọc theo nhóm.

## Phương pháp thử 1 · Bật/tắt ngẫu nhiên từng chỉnh sửa skill trong mỗi rollout — REJECT (loại B)
- Gốc: SkillOpt §3.5 duyệt cả gói chỉnh sửa bằng một điểm.
- Bài phủ định: RBC 2610.18427 (bật/tắt ngẫu nhiên từng khối, hồi quy, Banzhaf value). Liên quan: RACE 2612.03366 (leave-out rollout), MemTrial 2610.11732 (thiết kế 2^(4−1)).
- Giữ lại: BiPA 2610.37201 cho thấy lợi ích trên dev biến mất trên test; nút thắt là cổng duyệt nhiễu.

## Phương pháp 2 · Chấm skill mới trên log cũ, ghép cặp rollout — REJECT (B/C)
- Skill-Pro Eq. 6 đã dùng importance ratio. 2611.10809 đã có maximal coupling và first-switch cho hành động LLM. SPEC-RL 2509.23232 tái dùng rollout.
- Ghi lại: hai lỗ hổng của Skill-Pro (mốc so sánh, hành động mới). Do Claude suy ra, chưa đối chiếu code.

## Phương pháp 3 · Phân xử từng bước tại điểm bất đồng — REJECT (E, và pilot không đạt)
- TAG 2604.18206 giải mã hai lượt có và không có memory, chấp nhận hoặc quay lui ở từng bước. SelSkill 2606.00510 rẽ nhánh dùng/bỏ skill từ cùng prefix.
- Tiêu chí ghi trước: loại nếu headroom < 0,03. Đo được 0,0036.

## Phương pháp 4 · Chia sẻ kết quả giữa rollout bằng likelihood chuyển memory — REJECT (cơ chế không chạy)
- Prior gần nhất CRBC 2609.35082, GiGPO, RTMC đều cần state trùng nhau; CRAFT 2606.29476 dùng trọng số teacher–student. Chưa thấy bài dùng mật độ chuyển của chính policy, sau khoảng ba truy vấn.
- Tiêu chí ghi trước: loại nếu ESS trung vị ≤ 1,2. Đo được 1,15 (dạng slot).

## Phương pháp 5 · Chấm memory cùng phần tài liệu còn lại — REJECT làm đóng góp chính (C + D yếu)
- Tự tìm ra MGPO 2609.37930, sửa tiêu chí pilot trước khi có số liệu. Subagent phản biện tìm ra PAIR 2609.36526; Claude chính đã đọc lại và xác nhận Theorem 3.2 trùng phần phân rã.
- Bài học: hai truy vấn đầu không ra PAIR vì nó tối ưu prompt chứ không train RL. Cần tìm theo **đại lượng được tính**, không theo ứng dụng.

## Pilot vòng 5 hoàn tất (26/12/2026)
- 3-hop 20 câu, 2-hop 14 câu. Joint − MGPO: +0,02 [−0,28; +0,34] và +0,01 [−0,07; +0,15]. Không đạt ngưỡng 0,10. Loại.
- Phát đều có tương quan cao nhất (0,65 và 0,61). Mẫu hiệu dụng khoảng 6 câu mỗi bước.
- Đóng vòng 3. Tiếp tục ở `round_04/` với tiêu chí mới của người dùng.
