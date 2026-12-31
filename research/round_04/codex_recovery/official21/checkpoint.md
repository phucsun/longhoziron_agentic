# #0021 · 29/12/2026 ICT · Dừng ở bước dựng node

Chưa inject fault, chưa tạo episode. Không gán số 0 cho tỷ lệ thành công hoặc activation. [Danh sách](inventory.json) ghép thứ tự eval_tasks.yaml, Table 9 và địa chỉ eval của từng lớp. Từ thư mục này chạy `../../../../.venv/bin/python -B verify.py | diff - inventory.json`. Chỉ kiểm mã. Các checkout ở .venv-pc17/official21, gồm source, lab và ibm. Helm 3.17.3 trong linux-amd64. Cấu hình lab/aiopslab/config.yml dùng kind, qualitative_eval false. Tải được OpenEBS YAML, import Orchestrator với HOME kiểm tra và render chart social-network thành công. **Không dùng HOME inspect để chạy**, nó trỏ vào cluster cũ để kiểm import. Cần HOME riêng với .kube/config của cluster thử vì monitor_config.yaml đọc đường dẫn đó.

Lần đầu dùng cấu hình lab/kind/kind-config-x86.yaml, ảnh jacksonarthurclark/aiopslab-kind-x86@sha256:d631857278d3f8ce5c36364c75ec25695ceb22e311ec6621a4ebf5506b86774d. Lần hai chỉ đổi image node sang kindest/node:v1.32.2 để chẩn đoán. Cả hai giữ --retain. Xem kind.log, alternate.log, host.txt. Bốn container đã thoát, giữ nguyên. Cluster lhai-38480e55-0 có 760 namespace và 71 Pod. Không dùng nó cho phép thử vì init_problem cài OpenEBS, đánh dấu storage class mặc định, triển khai Prometheus và gọi app.delete. Cleanup còn xóa thành phần dùng chung. Script test_agent.sh cũng có lệnh xóa kind, ghi đè KUBECONFIG và reset memory.

Nếu được phép nâng giới hạn inotify và có quyền quản trị, kiểm tra lại tài nguyên, tiến trình, tên cluster và file trước khi chạy từ .venv-pc17/official21. Không tái dùng tên cũ.

~~~bash
kind get clusters
kind create cluster --name stratus21c --config lab/kind/kind-config-x86.yaml --kubeconfig "$PWD/c.kube" --retain
kubectl --kubeconfig "$PWD/c.kube" get nodes
~~~

Cần xác minh 2 node Ready, image pull và môi trường rollback bị giới hạn ở cluster thử. Chưa xác minh tích hợp bốn biến thể vào stack thực. Không dùng runner seeded #0020. Chạy theo thứ tự YAML bắt đầu k8s_target_port-misconfig-mitigation-1, không cung cấp ID hoặc lỗi cho LLM. Đọc agent input từ init_problem. Giữ nguyên WorkloadOracle, injector, eval và flow submit. Cấu hình nguồn 30 bước orchestrator, 25 vòng rollback, 20 diagnosis, 20 mitigation, VALIDATION_RETRY mặc định 10 lần tối đa. CrewAI 0.95.0 có thể vượt trần khi parse lỗi. Trần cứng là một thay đổi vận hành phải công bố và áp dụng đồng đều. Không sử dụng trần 4 của pilot cũ như cấu hình tác giả.

Lưu riêng từng episode gồm revision, digest model, tham số chung, trace tool, thời điểm, usage từng request, push/pop, xác minh trước/sau, evaluator output và checkpoint. Phân biệt task success, chẩn đoán có chứng cứ, mitigation, gọi rollback stack không rỗng, thành công có điều kiện, tác hại, preservation khi có sự kiện ngoài, runtime và disruption. Thiếu bằng chứng ghi NA. Không tính gọi stack rỗng là activation. Chưa phân tích thất bại thuật toán hoặc đề xuất kiến trúc.

## #0022 · 29/12/2026 · thực thi

- Giá trị gốc 128, tạm nâng 1024, sau reboot về 128, xác nhận lại 1024 lúc 01:01 UTC trên WSL và worker stratus21d. Không sửa sysctl.conf. Hai kube-proxy của stratus21c đã Running sau khi worker từng báo too many open files. Khi không còn cần, chạy sudo sysctl -w fs.inotify.max_user_instances=128 và sysctl fs.inotify.max_user_instances. Không khôi phục sớm khi đang dùng cluster.
- stratus21c original01 đã init, không có evaluator return. Có lỗi luồng phụ trace_api, không đủ căn cứ kết luận nguyên nhân ngắt. original02 dừng trước init do cache tiktoken mất sau reboot. original03 dùng lại cl100k_base đã kiểm hash, chỉ interrupt main khi luồng agent lỗi. Quan sát riêng từng invocation CrewAI, hard cap LLM.call tại iterations >= max_iter. Không khẳng định cap tổng khi thư viện tạo executor mới. Tool events đếm cả yêu cầu không hợp lệ. Chỉ tính activation khi depth > 0.
- Qwen3.5 9B Q4_K_M 56671c2ab9385f9cfcb404638e32cd62d88e3501d44822208363c010179a3c90. Bridge audit19 qua curl.exe, Ollama local 11459, think false, temperature 0, tối đa 256 token, adapter Continue. Seed 10 cấu hình STRATUS không được bridge chuyển tiếp. Chặn socket Python ngoài loopback và giới hạn lệnh kubectl. Các sai lệch phải giống nhau ở cả bốn nhánh.
- Từ gốc repo dùng python3 research/round_04/codex_recovery/official21/check22.py original01 original02 original03. Raw trong .venv-pc17/official21/<run>/raw.log, events.jsonl, output. Không xuất kubeconfig. Kiểm tra kubectl --kubeconfig .venv-pc17/official21/d.kube get pods -A, tiến trình retry22.py và log trước mọi lần chạy. Lệnh đã dùng bash research/round_04/codex_recovery/official21/retry22.sh original03. Chỉ tạo thư mục mới trên môi trường sạch sau khi xác minh không còn tài nguyên cũ trong phạm vi cleanup của Orchestrator.

### original03 và original04

original03 đã thấy 9090 → 9999, 96 phản hồi model (464917 token), 66 yêu cầu tool, 12 lần rollback depth 0, ba executor mitigation, lỗi HTTP 400. Không đo trực tiếp byte ở lượt này. Agent thread chết trong khi main chờ command_semaphore. SIGINT không giải phóng, dừng đúng PID 35544 và port-forward 51004 sau xác minh cwd và kubeconfig d.kube. Giữ nguyên cụm d. Không tính vào mẫu. Xem check22.jsonl, original03.port và original03.jsonl.

original04 chạy bằng bash research/round_04/codex_recovery/official21/run22.sh original04 tại gốc. Cụm riêng stratus21e từ cùng YAML, kubeconfig e.kube, namespace observe, kubectl apply -f operator.yaml và preload từ images.txt lên worker. bridge22.py từ audit19, ngưỡng vận chuyển 4 MiB và log byte thay cho 64 KiB. Khi agent chết, đánh thức semaphore và báo lỗi cho orchestrator, không gửi đáp án thay. Không thay generation. Kết quả các lần khác cấu hình không gộp. Đo targetPort 10 giây ngoài agent, không xem phục hồi do teardown là thành công.

### original05 · cấu hình giới hạn cứng, trước khi chạy

original04 dừng sau hai validation lỗi và vòng ba chạm trần mitigation, recovery của framework trả về 9090. Không có điểm. Đã lưu trace và checksum. original05, stratus21f, cùng model, adapter, workload, validation và chính sách 10 vòng. bounded22.py ghi nhận IterationLimit ở ranh giới executor và trả trạng thái "Iteration limit reached." cho STRATUS để tiếp tục luồng chuẩn. Không đưa ra action, đáp án hay gọi submit thay agent. Trần từng executor 25/20/20, không để exception về trần khởi tạo executor mới. Ghi nguyên kết quả eval trước cleanup và đối chiếu với start_problem khi trả về. Đây là pilot có trần, không gộp với lần trước, không phải cấu hình nguyên bản. Phải giữ cùng điều kiện khi so sánh. Lệnh từ gốc bash research/round_04/codex_recovery/official21/bounded22.sh original05 trên cụm riêng chưa có ứng dụng.

### original05 · điểm chính thức và hàng đợi

TargetPort-1 success=true, VALID_SUBMISSION. Bốn vòng, ba lần validation không thành công, lần cuối đúng. Đã định vị lệch cổng bằng log compose-post-service và YAML rồi patch Service lúc 01:52:25 UTC. Quan sát 9090 → 9999 → 9090 cùng UID trước submission. Hai mẫu đổi trạng thái cách nhau 779 s, khoảng lấy mẫu 10 s. Không suy ra downtime. Không có rollback có phần tử, không có bằng chứng external writer. Trần chạm một lần ở rollback và một lần ở mitigation. Sáu lỗi thread phụ, thiếu một số tệp tổng hợp khi finalize. Điểm evaluator khớp output orchestrator. Raw giữ nguyên trong .venv-pc17/official21/original05, sha256 trong original05.checkpoint.json. Agent 144 request, 650304 + 19747 token theo Ollama và stratus_run_stats.json. AIOpsLab đếm 257153 + 428 token ở giao diện khác. 81 lượt yêu cầu tool gồm 5 None, 32 yêu cầu rollback, 18 lần vào rollback thật và 26 lệnh kubectl. TTM 985,13 s và thời gian từ setup đến finished 1307,68 s.

Người dùng đồng ý dọn riêng stratus21f và các cluster benchmark tạo sau đó khi có checkpoint và xác minh không còn Job chạy. Đã xóa stratus21f sau khi bốn Job Complete và không còn workload. Giữ nguyên các cluster trước đó. Task 2 chạy bash research/round_04/codex_recovery/official21/series22.sh 2 trên g. python3 -u research/round_04/codex_recovery/official21/queue22.py 2 theo dõi PID task 2 rồi chạy tuần tự 3–13 trên h–r. Log .venv-pc17/official21/queue22.log. Mỗi thư mục originaltaskN chỉ tạo một lần. Xem tiến trình, cluster và checkpoint trước khi resume. Nếu dừng, kiểm tra nguyên nhân trước khi dùng queue22.py N với N từ 3 đến 13 chưa có run hoặc cluster. Queue không tự dọn lượt chưa chấm, không dọn cluster ngoài chuỗi g–r. Lưu raw riêng, sao events.jsonl, đối chiếu SHA và score trước cleanup. Kiểm tra python3 research/round_04/codex_recovery/official21/score22.py. Không chạy lại original05.

### originaltask2 · điểm chính thức TargetPort-2

TTM theo evaluator 2257,95 s là thời gian tới hết 30 bước, không phải thời gian sửa thành công. Không có submit hợp lệ. 9 lần validation thất bại, 10 vòng crew khởi tạo. 346 LLM calls, 1452614 token, 185 yêu cầu tool, 74 lệnh kubectl, 39 lần vào rollback, 10 lần depth > 0. Đã lưu snapshot gốc và live22.log trong originaltask2. Đối chiếu bằng python3 research/round_04/codex_recovery/official21/effects22.py và resources22.jsonl. Đo bổ sung sau sự kiện, không phải success criterion. Bảy Deployment thêm memory vào resources rỗng, sau rollback vẫn có 256Mi/512Mi dù apply hai lần báo configured. owners22.jsonl ghi nhận trường memory do kubectl-set hoặc kubectl-patch quản lý và last-applied rỗng ở resources. Ba lần tiếp theo trên text-service thay giá trị sẵn có thành 1Gi/2Gi và rollback về 256Mi/512Mi. Đây là phục hồi cục bộ của hai trường, không chứng minh toàn bộ trạng thái trở về gốc. Không có bằng chứng writer độc lập. Chưa đo trực tiếp disruption. Không quy thất bại bài toán cho rollback vì agent chưa sửa cổng.

### originaltask3 · điểm chính thức TargetPort-3

AIOpsLab success=false, hết 30 bước, không có submit hợp lệ. 322 LLM calls, 1549809 token, 158 yêu cầu tool, 47 lệnh kubectl, 36 rollback tất cả depth=0. Lệnh thay đổi duy nhất là rollout restart của post-storage-service. Xem restart22.txt, kubectl.py:162–166 và nl2kubectl.py:153–155. Không hỗ trợ dry-run bị coi là NOEFFECT. Không thể suy ra không có thay đổi từ stack rỗng. Không đo được tác hại ròng của restart. Không có patch Service. Cụm h đã được dọn sau checkpoint.

watch22.py theo dõi bằng truy vấn đọc danh sách Service và Deployment, ghi thuộc tính chọn lọc vào samples22.jsonl khoảng mỗi 10 s từ giữa bài 3, không đưa vào LLM. Từ bài 3 trở đi save22.py lưu nhãn NO_VALID_SUBMISSION khi final_state chứa quan sát thay vì nhãn submission, không thay đổi kết quả evaluator. Raw và hash giữ nguyên.

## 29/12/2026 ICT · Dừng chạy end-to-end

Chỉ dẫn mới nhất của người dùng dừng Original sau bài 7, sau đó chạy Ours trên 2,3,5 rồi dừng toàn bộ Qwen. Đã hoàn tất. Không resume queue. Không chạy 8–13. Đã dọn f–l và ours2, ours3, ours5 sau xác minh. Không đụng cụm cũ. Các hướng dẫn chạy hàng đợi bên trên là lịch sử.

[So sánh](compare22.csv) tính lại bằng python3 research/round_04/codex_recovery/official21/compare22.py. Bản giới hạn Original 1/7, activation 3/7. VALID_SUBMISSION nhưng success=false ở 4,6,7 do container CrashLoopBackOff. Trên tập do người dùng chọn sau quan sát, 2,3,5 cùng thất bại ở cả hai nhánh. Nonempty rollback theo thứ tự này là 10,0,2 và 0,0,0. Không thể đo ưu thế chính sách rollback từ các quỹ đạo này. Bài 5 Original có hai thao tác environment và hai lần rollback, không đủ dữ liệu về giá trị sau. [Protocol Ours](pilot_ours22.md). Giữ riêng các sai lệch adapter và số lần retry. Không huấn luyện bằng dữ liệu vừa thu.

## Scripted actions · tách biệt với official

[Protocol](scripted22.md) · [CSV chính](scripted22.csv) · [Đối chứng](diagnostic22.md) · [CSV đối chứng](diagnostic22.csv) · [Trace có checksum](kind22.tar.gz). CSV đối chứng tham chiếu lại cùng 6 Original, không cộng mẫu hai lần. Namespace s22 cho 12 lượt đầu, c22 cho 6 lượt đối chứng. Cùng cluster kind mới stratus21script22 theo lab/kind/kind-config-x86.yaml, image registry.k8s.io/pause:3.10 đã có trên worker. Không inference. Lệnh thực thi đã dùng bash scripted22.sh sau đó bash diagnostic22.sh từ thư mục official21 với kubeconfig riêng .venv-pc17/official21/script22.kube. Không khởi chạy lại để chấm lại.

Từ gốc repository, khi còn raw local, chạy
~~~
p=research/round_04/codex_recovery/official21
sha256sum -c "$p/bounded22.sha256"
sha256sum -c "$p/scripted22.sha"
python3 "$p/compare22.py" | diff - "$p/compare22.csv"
python3 "$p/score_scripted22.py" | diff - "$p/scripted22.csv"
python3 "$p/score_diagnostic22.py" | diff - "$p/diagnostic22.csv"
(cd "$p" && sha256sum -c diagnostic22.sha)
~~~

Nếu chuyển máy, giải nén kind22.tar.gz vào .venv-pc17/official21 trống để chấm lại hai bảng scripted. Không cần cluster hay model. compare22.py kiểm tra thêm raw.log riêng của benchmark nên cần thư mục local gốc. Cụm stratus21script22 đã dọn sau khi kiểm tra đủ 18 checkpoint và không còn Job. Không có queue đang chạy. Bản canonical22 chỉ dùng cho đối chứng, không thay code chính. Không dùng kết quả scripted làm điểm benchmark.
