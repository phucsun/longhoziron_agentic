# GROUND-1 · Can thiệp phản thực trên bằng chứng (khoá 26/12/2026 trước khi chạy)
**Bài toán:** hỏi đáp dựa trên bằng chứng được cấp (closed-evidence). Câu trả lời đúng = điều các câu được cấp *kéo theo*; thiếu thì NONE; mâu thuẫn thì nêu cả hai. Định nghĩa này đặt từ bài toán, áp như nhau cho mọi nhánh.
**Dữ liệu:** tên hư cấu sinh ngẫu nhiên; 8 chuỗi 3 chặng cạnh tranh (tác phẩm→tác giả→nơi mất→sông); mọi người đều có thêm nơi sinh và nơi giảng bài (quan hệ khác, cùng loại đích). 8 thế giới × 10 điều kiện, cặp đôi: chỉ đổi 1 dữ kiện của chuỗi đích.
Đủ căn cứ: base, entity_sub, alias, homonym, negation, temporal. Không đủ: missing, rel_sub (đổi quan hệ, giữ cặp thực thể), mention (hai tên cùng câu, quan hệ khác). Mâu thuẫn: conflict.
**Nhánh:** FULL-plain, FULL-strict; SEQ-strict (BM25 5 câu/chặng); bảng T0 (quan hệ, chủ thể, giá trị) và T1 (thêm mô tả thực thể, trạng thái khẳng định/phủ định, thời gian, bí danh, số câu); trên mỗi bảng: JOIN (mã) và CITE (model đọc bảng, phải ghi dòng từng chặng hoặc MISSING); thêm AGG-plain trên T0.
Model: Claude Opus 5.5 low; Claude Haiku 5.5 làm model yếu hơn.
**Quyết định (giữ ngưỡng tài liệu 46), so JOIN-T1 với CITE-T1:** tiếp tục nếu JOIN hơn ≥10 điểm ở câu đủ căn cứ, hoặc kém ≤3 điểm và trả lời bừa ít hơn ≥15 điểm ở câu không đủ; cận dưới 95% (bootstrap theo thế giới) của chênh lệch dùng để quyết định >0. Không đạt và CITE ngang/hơn → bỏ nhánh "nối bằng mã là đóng góp".
**Vai trò từng loại thông tin:** bỏ từng cột của T1 rồi nối lại (CPU); báo điểm theo điều kiện.
**Dự đoán:** (P1) bỏ mô tả → hỏng homonym; bỏ trạng thái → hỏng negation; bỏ thời gian → hỏng temporal; bỏ bí danh → hỏng alias. (P2) FULL-plain trả lời bừa ở mention/rel_sub nhiều hơn ở missing. (P3) model yếu có khoảng cách JOIN–CITE lớn hơn model mạnh.
Mẫu mỗi điều kiện chỉ 8: chỉ kết luận trên nhóm gộp. Dài hơn chỉ chạy nếu bản ngắn không ở mức trần cho mọi nhánh, hoặc để kiểm sự suy giảm.
