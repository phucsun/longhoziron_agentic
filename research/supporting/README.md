# Tệp hỗ trợ
- `codex_raw/`: output nguyên văn của 7 lượt Codex.
- `flips.py`, `replicate.py`: `python flips.py skillsbench_public/cov.csv` (cần numpy, scipy). Dữ liệu lấy từ HF `benchflow/skillsbench-leaderboard`, thư mục `analysis/experiment_final_selected`.
- `sim.py`, `power.py`, `power2.py`, `gate0.py`: mô phỏng với giả định ghi trong code, không phải dữ liệu thật.
- `audit.py`: kiểm số liệu SkillForge.
- `build_matrix.py`: sinh `03_related_work_matrix.csv` từ `arxiv_metadata.json`.
- `final_review_prompt.txt`: prompt cho lượt rà soát cuối chưa hoàn tất.
