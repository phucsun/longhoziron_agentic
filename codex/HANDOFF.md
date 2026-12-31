# LongHorizonAI — bàn giao PC sau #0014

## Prompt cho Codex

> Tiếp quản LongHorizonAI bằng tiếng Việt. Đọc AGENTS.md, mục 19–20 RESEARCH_DIRECTIVE.md, codex/HANDOFF.md và codex/0014_2026-12-28_transfer.md. Đối chiếu phần mới nhất của METHOD.md, PAPER_DRAFT.md và research_log.md trong research/round_04. Kiểm tra Git, LFS, dependency và chạy lại #0014 theo HANDOFF. Giữ C16 Robust + Exact DRD, không đụng EXEC-27 hoặc dữ liệu khóa. Tiếp tục pilot.md bằng scripted rollback STRATUS trên kind mới cô lập nếu đủ quyền. So sánh original, checked, three-way và adapter. Không dùng API trả phí, không đụng cluster sẵn có, không mở rộng simulator. Báo rõ blocker và ghi nhật ký codex theo số tiếp theo.

## Bối cảnh tối thiểu

Bài toán Counterfactual Recovery for Long-Horizon AI Agents under Uncertain Environment Dynamics. #0014 là mốc khoa học, #0015 và #0016 là bàn giao Git. Đọc codex/README.md để tra các vòng cũ, CLAUDE.md và RESEARCH_DIRECTIVE_FAILURE.md để hiểu ràng buộc. Không cần Claude để chạy offline. #0014 dùng Exact DRD của ident12 và mã học từ representation13. Trên recur, joint 195/240 chứng nhận đúng so với 175 của independent. Joint sai 46/160 khi mixed, 45/93 khi novel. Không bật attested khi chưa có chứng cứ. Chưa tái lập benchmark STRATUS thật.

## Checkout

Ưu tiên Ubuntu hoặc WSL2 Ubuntu trên Windows, clone trong ~/src thay vì ổ Windows. model.py dùng resource của Unix. Giữ LF cho checksum. Dùng Git LFS trước khi clone. Lệnh dưới dành cho terminal Linux có git-lfs, python3.12-venv, bash, diff, shasum và kubectl Linux trên PATH. Thay URL nếu remote đã đổi.

~~~bash
git lfs install
git -c core.autocrlf=false clone https://github.com/phucsun/longhoziron_agentic.git
cd longhoziron_agentic
git config core.autocrlf false
git lfs pull
git lfs fsck
git status -sb
git log -1 --oneline
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r codex/requirements-replay.txt
export PYTHON_STRATUS="$VIRTUAL_ENV/bin/python"
python -B codex/check_handoff.py
cd research/round_04/codex_recovery/transfer14
bash reproduce.sh
"$PYTHON_STRATUS" -I -B ../ident12/smoke.py
~~~

Khi đã clone, bỏ hai bước đầu và vào đúng thư mục. Mỗi shell mới kích hoạt lại venv và export PYTHON_STRATUS. Kỳ vọng Files OK, không thiếu công cụ offline, offline replay OK và offline loader OK. Lỗi checksum có thể do CRLF, thiếu file hoặc sửa source. Không tái tạo manifest để che lỗi. check_handoff.py ánh xạ snapshot.sha từ đường dẫn Mac sang checkout. MuSiQue 188203807 byte chỉ cho thí nghiệm cũ. Môi trường Mac đã thử Python 3.14 cho simulator và 3.13.5 cho transport, kubectl 1.34.1. Python 3.12 là lựa chọn cho PC phù hợp giới hạn STRATUS, chưa thử trên PC. Không sao chép venv hay credential.

## Tiếp tục đúng việc

Từ transfer14 đọc pilot.md và pilot.json. Kiểm tra Docker daemon, kind, uuidgen và quyền tạo cluster mới. Chỉ khi phù hợp chạy bash ../ident12/cluster.sh. Script tạo cluster riêng, lưu kubeconfig ở live.* và giữ tài nguyên. Không chạy test_agent.sh upstream. Giai đoạn này chỉ kiểm tra original và field patch cùng Deployment. Cần bổ sung kiểm exit code, three-way và adapter trên cùng fixture trước khi kết luận. Dừng trước API. Không commit kubeconfig, .env, log chứa token hoặc secret.

Full agent cần môi trường riêng ở research/round_04/supporting/stratus/src với pyproject.toml và uv.lock, Python >=3.11,<3.13. Không sửa snapshot. Dùng bản sao riêng. AIOpsLab được khai báo trong .gitmodules của bản lưu nhưng không có gitlink trong repo cha. Phải lấy riêng và xác minh revision trước benchmark. ITBench, cluster, image, model Ollama, dịch vụ và credential cũng ở ngoài repo. Tệp requirements-replay.txt chỉ cho replay và smoke, không khóa toàn bộ dependency các EXEC lịch sử.
