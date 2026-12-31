# Paper 1 · Cổng pilot #0046

Chạy từ gốc với Bash trong WSL. Không chạy first hoặc rest cho tới khi được phép rõ ràng. Script dùng ledger duy nhất ở .pilot46/batch.db, không di chuyển, tạo lại hoặc đổi path. Không dùng đồng thời checkout thứ hai. Cùng giá tại [OpenAI](https://developers.openai.com/api/docs/models/gpt-4.1-mini), cùng snapshot và [thời hạn](https://developers.openai.com/api/docs/deprecations) là điều kiện bắt buộc. Cần có quyền model trên tài khoản. Không ghi khóa vào lệnh, báo cáo hoặc chat.

### Kiểm tra miễn phí

```bash
P=research/round_04/codex_recovery/pre46
bash "$P/pilot.sh" check
python3 "$P/verify.py"
```

### Sau phê duyệt, một cặp official

```bash
read -rs -p 'API key ' PILOT46_KEY
export PILOT46_KEY
PILOT46_AUTHORIZED=YES bash "$P/pilot.sh" first
unset PILOT46_KEY
```

### Đối chiếu trước khi tiếp tục

```bash
bash "$P/pilot.sh" status
```

Kiểm tra hai bản evaluator.json, episode.log, out/feed, out/llm_requests.jsonl, out/recovery_trace.jsonl nếu có và images.json bên trong .pilot46/official-{original,ours}. Phải có endpoint và usage hợp lệ, reconciled và checkpoint true, không có pending hay uncertain, kiểm tra billing của provider. SQLite dùng input không cache nên có thể cao hơn hóa đơn. Kiểm tra môi trường, nguồn actor và trigger trước khi xác nhận. Không kích hoạt recovery tự nhiên vẫn là quan sát hợp lệ. Nếu gián đoạn, giữ nguyên mọi tệp và không phát lại episode đã bắt đầu. Không chạy rest nếu có nghi vấn.

### Ba cặp concurrent sau khi đã được phép và duyệt cặp đầu

```bash
read -rs -p 'API key ' PILOT46_KEY
export PILOT46_KEY
PILOT46_AUTHORIZED=YES PILOT46_REVIEWED=YES bash "$P/pilot.sh" rest
unset PILOT46_KEY
bash "$P/pilot.sh" status
```

Khi dùng shell mới, đặt lại P như trên. Lệnh rest bỏ qua checkpoint đã hoàn tất. Nếu có episode dở, script dừng trước worker đó. Không xóa thư mục để chạy lại. Nếu không đủ tài nguyên, giữ nguyên checkpoint và dừng.

### Artifact

- [Protocol](protocol.md), [dự toán](cost.md), [từng request](cost.txt), [sổ giả lập](test_budget46.txt).
- [12 ca ban đầu](before.json), [4 kiểm tra sau sửa](after.json). Raw cục bộ /tmp/live46 và /tmp/after46. live.py và eval46.py chỉ dùng với cluster thử nghiệm và feed mới. Không chạy lại ca đã hợp lệ.
- Cấu hình môi trường test dùng `source research/round_04/codex_recovery/pre45/local.sh`. test_budget46.py chặn socket và dùng ledger tạm. suffix46.py dùng raw cục bộ. route.py chỉ cho namespace mới. rehearse.sh chỉ cho phiên thử riêng. Không dùng chúng để gọi production.
