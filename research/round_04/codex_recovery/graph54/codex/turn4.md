Có **một sai lệch số liệu** và **hai chỗ cần thu hẹp tuyên bố**:

- **Sai số ở phần tóm tắt và §2** ([dòng 3](</home/tasdus_117/projects/longhoziron_agentic/codex/0054_2026-12-31_deep_algorithmic_research.md:3>), [dòng 40](</home/tasdus_117/projects/longhoziron_agentic/codex/0054_2026-12-31_deep_algorithmic_research.md:40>): “suy luận chung chỉ thêm 0–0,8 điểm coverage”). Tính lại từ `.pilot54/acyclic.*.jsonl`, nhóm `random/k1` có thêm **141/2.868 = 4,92 điểm phần trăm**; gộp mọi nhóm là **649/70.536 ≈ 0,92 điểm**. Sửa thành mức theo từng nhóm, hoặc ghi rõ phạm vi nếu con số 0,8 chỉ nói về một lát cắt cụ thể.

- **T5 được tóm tắt quá rộng** ([dòng 5](</home/tasdus_117/projects/longhoziron_agentic/codex/0054_2026-12-31_deep_algorithmic_research.md:5>), [dòng 93](</home/tasdus_117/projects/longhoziron_agentic/codex/0054_2026-12-31_deep_algorithmic_research.md:93>)). Kết luận “chỉ giữ giá trị cũ hoặc tiền lệ” cần nêu ngay điều kiện: writer cuối cố định qua mọi thế giới và thế giới dùng `⊥` còn trong ngân sách; nhánh “tiền lệ” còn cần cơ chế tất định. Hãy thêm các điều kiện này vào câu tóm tắt.

- **§6.2 khái quát quá mức** ([dòng 136](</home/tasdus_117/projects/longhoziron_agentic/codex/0054_2026-12-31_deep_algorithmic_research.md:136>)): lợi ích được gọi là lợi ích của môi trường dài hạn, nhưng bằng chứng chỉ từ một generator mô phỏng miền đầu vào nhỏ. Sửa thành “trong generator này” và giữ kết luận phụ thuộc việc lặp đầu vào.

Tôi đã tính lại từ raw bằng Python 3: các số bảng §6.1, §6.3, 2/60.411, 178.850 và 10.528 khớp các tệp tổng hợp. Không sửa tệp và không tạo nhật ký theo giới hạn chỉ đọc.
