# Audit cấu hình suy luận thực tế

**Kết luận quan trọng nhất:** Cấu hình hiện tại của ta và reader của PARSER khác nhau đáng kể, kể cả khi cùng sử dụng Qwen3.5-4B.

- Ta đang chạy **greedy decoding có presence penalty 1.5 trên 64 token gần nhất, bao gồm cả prompt**.
- Reader gốc mặc định chạy **sampling temperature 0.7, presence penalty 0**, với `enable_thinking=False`.
- Trên Ollama MLX, `num_ctx=16384` không phải giới hạn cứng và `stop` do request cung cấp không được thực thi như một danh sách chuỗi dừng.
- `seed=0` không bảo đảm hai lần chạy cho kết quả giống hệt nhau.

Đây là audit tĩnh từ mã nguồn được giao. Tôi không gọi Ollama, không sửa file, không gọi tác nhân khác.

## 1. Đối chiếu từng tham số

Quy ước đường dẫn trong báo cáo:

- `M/` = `ollama-0.40.21/mlxrunner/`
- `E/` = `ext_parser/repo/eval/`
- `C/` = `cfg/`
- Các đường dẫn Go còn lại tính từ gốc `ollama-0.40.21`.

### Bảng cấu hình hiệu lực

| Tham số | Ta gửi tới Ollama | Backend MLX thực dùng | Reader PARSER/SGLang |
|---|---|---|---|
| `temperature` | 0 | **0, greedy** | **0.7** mặc định CLI |
| `top_p` | Không gửi | Kế thừa 0.95, không tác dụng khi greedy | 1.0 nếu fallback¹ |
| `top_k` | Không gửi | Kế thừa 20, không tác dụng khi greedy | -1, toàn bộ vocabulary nếu fallback¹ |
| `min_p` | Không gửi | Kế thừa 0, không tác dụng khi greedy | 0 nếu fallback¹ |
| `presence_penalty` | Không gửi | **1.5, có tác dụng** | **0** |
| `frequency_penalty` | Không gửi | 0 | 0 |
| `repeat_penalty` | Không gửi | 1, trung tính | `repetition_penalty=1` nếu fallback¹ |
| `repeat_last_n` | Không gửi | **64** | Không có tham số tương đương trong presence penalizer |
| `seed` | 0 | Nhận 0, không dùng RNG khi greedy | Không gửi, `sampling_seed=None` |
| `num_predict` | N | Tối đa `min(N, C−P)` nếu N dương | `max_tokens=512` mặc định |
| `num_ctx` | 16384 | **Gợi ý sizing**, giới hạn thực là context model | **5120** theo script server |
| `stop` | `<\|im_end\|>` | **Không xử lý chuỗi stop**, kiểm tra EOS riêng | 4 biến thể của `unknown` và EOS |
| Chat template | `raw=true` | Không render template phía Ollama | Chat template tokenizer, `enable_thinking=False` |
| Cache | Không chỉ định | Tự động tái sử dụng prefix | Cache-aware routing, radix cache mặc định bật |

¹ Chưa xác minh được `generation_config` thực tế trong thư mục checkpoint của bài gốc. Các giá trị fallback có căn cứ mã nguồn, chưa thể coi là giá trị runtime đã quan sát.

Trong bảng, `C` là context tối đa mà model MLX khai báo, `P` là số token prompt sau tokenization.

### 1.1. Ollama hợp nhất cấu hình như thế nào?

Thứ tự ưu tiên từ thấp tới cao:

1. `api.DefaultOptions()`
2. `model.GenerationDefaults`
3. `model.Options`
4. `request.Options`

**Căn cứ:** `server/routes.go:139–162`, `api/types.go:1347–1373`.

Do đó, việc request chỉ đặt `temperature=0` không vô hiệu hóa `presence_penalty=1.5` có sẵn trong model.

Cấu hình sau khi hợp nhất, theo thông tin model bạn cung cấp và mặc định Ollama:

```json
{
  "temperature": 0,
  "top_p": 0.95,
  "top_k": 20,
  "min_p": 0,
  "presence_penalty": 1.5,
  "frequency_penalty": 0,
  "repeat_penalty": 1,
  "repeat_last_n": 64,
  "seed": 0,
  "num_ctx": 16384,
  "stop": ["<|im_end|>"]
}
```

Có một chi tiết đáng chú ý ở tầng truyền nội bộ. `temperature`, `seed` và các trường số khác có `omitempty`. Khi giá trị bằng 0, chúng có thể biến mất khỏi JSON từ Ollama server sang MLX runner. Tuy nhiên runner giải mã vào struct khởi tạo bằng zero-value, nên trong trường hợp này giá trị vẫn là 0.

**Căn cứ:** `api/types.go:698–712`, `M/client.go:240–250`, `M/server.go:147–165`.

### 1.2. Những tham số nào thực sự bị bỏ qua?

| Tham số | Kết luận | Căn cứ |
|---|---|---|
| `top_k`, `top_p`, `min_p` | Được chuyển vào sampler nhưng nhánh greedy không sử dụng | `M/server.go:155–165`, `M/sample/sample.go:811–815,844–861` |
| `seed=0` | Được công nhận là seed hợp lệ, nhưng greedy không gọi RNG | `M/server.go:164–165`, `M/sample/sample.go:811–824` |
| `stop` | Có trong options, không được MLX xử lý bằng đối sánh chuỗi | `M/client.go:240–250`, `M/pipeline.go:333–359,520–535` |
| `num_ctx=16384` | Có ảnh hưởng tới sizing và context báo cáo, không giới hạn cứng generation | `M/client.go:321–334,480`, `M/parallel.go:15–22` |
| `presence_penalty=1.5` | **Vẫn áp dụng đầy đủ khi greedy** | `M/sample/sample.go:811–815,844–849,914–938` |

#### Giới hạn context và generation

MLX lấy context thực từ `m.MaxContextLength()`. Với Qwen3.5, hàm này trả về `MaxPositionEmbeddings`.

- `M/runner.go:215,227–231`
- `M/model/qwen3_5/qwen3_5.go:1370–1372`
- `M/pipeline.go:162–172`

Logic thực tế:

```text
P >= C       → báo lỗi
N <= 0       → tối đa C - P token
N > 0        → tối đa min(N, C - P) token
```

Model card ghi context native 262.144 token (`C/card.md:64,730`). **Chưa xác minh** checkpoint nvfp4 đang cài thực sự khai báo đúng con số này.

#### Stop

MLX kiểm tra `Tokenizer.IsEOS(id)` và giới hạn số token sinh. Không thấy logic tìm chuỗi trong `Options.Stop` trên đường xử lý generation được kiểm tra.

Vì vậy, nếu `<|im_end|>` là EOS mà tokenizer MLX nhận diện, nó vẫn có thể dừng đúng như mong muốn. Nguyên nhân là EOS, không phải request `stop`.

Chưa xác minh danh sách EOS cụ thể của tokenizer đang cài.

### 1.3. Reader gốc thật sự gửi gì?

Đường gọi reader trong `E/eval.py` truyền cấu hình xuống subagent:

- `E/eval.py:443–445,620–621,628,657–659`
- `E/subagent_sp.py:49–56,60–74`

Payload mặc định tương ứng:

```json
{
  "model": "Qwen3.5-4B",
  "messages": ["..."],
  "temperature": 0.7,
  "max_tokens": 512,
  "stop": ["unknown", "Unknown", " unknown", " Unknown"],
  "chat_template_kwargs": {
    "enable_thinking": false
  }
}
```

Hai chỗ dễ đọc nhầm:

- `temperature=0.1` trong constructor `subagent_sp.py:27,127` bị cấu hình phía `eval.py` ghi đè.
- `temperature=0.0` tại `eval.py:467` thuộc **lead agent**, không phải reader.

Ngoài ra, khi `matched_stop` khớp một trong bốn chuỗi trên, subagent trả về `None` (`E/subagent_sp.py:72–74`). Đây là khác biệt cả về hành vi xử lý kết quả.

### 1.4. SGLang có tự lấy khuyến nghị model card không?

Không có bằng chứng cho việc đó.

SGLang v0.5.10.post1 có thứ tự:

```text
request > generation_config của model > mặc định OpenAI protocol
```

Căn cứ:

- `C/sa.py:441,4516–4519`
- `C/mc.py:1130–1160`
- `C/chat.py:105–115,269`
- `C/prot.py:651–655,746–789`

Chỉ năm trường được lấy từ model generation config:

```text
repetition_penalty
temperature
top_k
top_p
min_p
```

**Presence và frequency penalty không nằm trong danh sách này.** Chúng lấy trực tiếp từ request, mặc định bằng 0 (`C/prot.py:560,575,778–780`).

Model card có khuyến nghị non-thinking general là `temperature=0.7`, `top_p=0.8`, `top_k=20`, `presence_penalty=1.5` (`C/card.md:1141–1144`). Không thể dùng khuyến nghị đó làm bằng chứng cấu hình thực thi.

Việc HuggingFace trả 404 cho `generation_config.json` củng cố khả năng dùng fallback, nhưng không chứng minh thư mục `../Qwen3.5-4B` mà tác giả sử dụng thiếu file này hoặc thiếu config được loader tạo ra.

### 1.5. Template, seed và cache phía PARSER

- **Template:** `C/chat.py:481–502` chuyển kwargs vào `apply_chat_template`. Reader yêu cầu tắt thinking. Nội dung template checkpoint thực tế chưa được xác minh.
- **Seed:** `C/prot.py:577,789` cho `sampling_seed=None`. `C/sa.py:379,954–955` cho thấy server tự sinh random seed nếu không được đặt.
- **Cache:** `E/sglang.sh:8–16` đặt context 5120, BF16, DP=2, FlashInfer, `cache_aware`. `C/sa.py:609,964–967,1977–2006,2190–2205` cho thấy đường mặc định Qwen3.5 hỗ trợ Mamba radix cache và có thể tắt overlap scheduling để giữ cache.

Chưa xác minh cache hit thực tế, worker nhận từng request và cấu hình cuối cùng sau khi server khởi động.

## 2. Presence penalty có cùng ngữ nghĩa không?

**Không.** Công thức trừ điểm theo sự hiện diện tương tự nhau, nhưng lịch sử token dùng để tính penalty khác nhau.

| Đặc tính | Ollama MLX | SGLang |
|---|---|---|
| Đơn vị | Token ID | Token ID |
| Tính token prompt | **Có** | **Không** |
| Tính token đã sinh | Có | Có |
| Cửa sổ | 64 token gần nhất theo cấu hình hiện tại | Toàn bộ output tích lũy |
| Xuất hiện nhiều lần | Presence trừ một lần cho mỗi ID | Presence trừ một lần cho mỗi ID |
| Giá trị hiện tại | 1.5 | 0 |
| Có tác dụng khi greedy | Có | Có nếu hệ thống áp dụng penalizer với hệ số khác 0 |

### MLX

Scheduler đăng ký sampler với toàn bộ `request.Tokens`, bao gồm prompt.

```go
s.r.Sampler.Add(slot.id, req.request.SamplerOpts, req.request.Tokens)
```

`M/scheduler.go:623`

Sampler lấy tối đa `RepeatLastN` token cuối để khởi tạo ring buffer, sau đó cập nhật khi sinh token.

- `M/sample/sample.go:230–251,264–282,308–325`
- `M/sample/sample.go:735–750,767–790`

Với cấu hình hiện tại, có thể biểu diễn phép chọn token như sau:

\[
y_t=\arg\max_v
\left[
z_t(v)-1.5\cdot
\mathbf{1}\{v\in\operatorname{tail}_{64}(prompt+y_{<t})\}
\right]
\]

Căn cứ trực tiếp cho phép trừ là `M/sample/sample.go:914–938`.

### SGLang

`C/pp.py:6–14,17–43` khởi tạo tensor penalty bằng 0 và cập nhật qua `_cumulate_output_tokens`. Không thấy thao tác đưa prompt vào lịch sử hoặc loại token cũ theo cửa sổ.

\[
z'_t(v)=z_t(v)-\alpha\cdot\mathbf{1}\{v\in y_{<t}\}
\]

Với reader gốc, \(\alpha=0\), tức presence penalizer không cần hoạt động.

### Hệ quả đối với trích nguyên văn

Đây là khác biệt có khả năng ảnh hưởng mạnh đến thí nghiệm reader.

Ví dụ, nếu token đúng cần sao chép từ cuối prompt có logit 10, còn token thay thế chưa xuất hiện có logit 9:

| | Token đúng | Token thay thế |
|---|---:|---:|
| Trước penalty | 10 | 9 |
| Sau MLX presence 1.5 | 8.5 | 9 |

Greedy sẽ chọn token thay thế.

Điều này có thể làm tăng lỗi:

- Sao chép tên riêng, mã định danh, số liệu.
- Lặp lại thuật ngữ hoặc cụm từ bắt buộc.
- Trích dẫn nguyên văn những đoạn có nhiều token trùng nhau.

Tác động trực tiếp từ prompt mạnh nhất ở phần đuôi 64 token. Sau 64 token output, prompt ban đầu đã ra khỏi cửa sổ penalty.

**Đây là cơ chế có khả năng gây sai lệch, chưa phải bằng chứng thực nghiệm rằng nó đã gây ra lỗi trong kết quả đang chạy.**

## 3. Tại sao temperature 0 vẫn có thể cho kết quả khác nhau?

Sampler MLX thực hiện:

```go
return slot.baseScores(ctx, logits).Argmax(-1, false)
```

`M/sample/sample.go:811–815`

Nếu logits và lịch sử penalty giống hệt nhau thì nhánh này không có bước lấy mẫu ngẫu nhiên. Những nguồn khác biệt cần xem xét nằm chủ yếu trước bước `argmax`.

| Nguồn khác biệt | Bằng chứng từ mã | Mức kết luận |
|---|---|---|
| Batch decode khác nhau theo số request đồng thời | `M/scheduler.go:640–671,815–884` | Có đường thực thi batch khác nhau |
| Tự chọn parallelism theo bộ nhớ | `M/parallel.go:24–62` | Có khả năng thay đổi cách batch |
| Prefix cache và vị trí khôi phục trạng thái | `M/prefix_cache.go:112–191,282–309` | Có tái sử dụng trạng thái |
| Chia prefill thành các batch khác nhau | `M/pipeline.go:23–64` | Mã thừa nhận có model nhạy với chiều rộng prefill |
| Sai số số học của kernel và biểu diễn lượng tử hóa | Có thể phát sinh khi đường tính toán thay đổi | Suy luận kỹ thuật, chưa đo trên máy |

Một điểm cần thận trọng: MLX đã có cơ chế giảm sai lệch do cache bằng cách lập kế hoạch prefill trước khi tra cache, căn chỉnh điểm restore và gắn batch width vào cache key.

**Căn cứ:** `M/pipeline.go:27–64`, `M/prefix_cache.go:224–247`.

Vì vậy, không đủ căn cứ để kết luận cache chắc chắn gây nondeterminism trên checkpoint này.

Nếu hai token có logits sau penalty rất sát nhau, một sai số số học nhỏ có thể đổi kết quả `argmax`. Sau token khác biệt đầu tiên, cả trạng thái autoregressive và lịch sử penalty đều có thể phân kỳ.

**Seed 0 không khắc phục nhóm sai lệch này.** Nó chỉ kiểm soát luồng số ngẫu nhiên mà nhánh greedy không gọi.

## 4. Nếu chuyển sang GGUF/llama.cpp trên Windows

Giả sử vẫn sử dụng Ollama 0.40.21 và đường `llama-server` dành cho GGUF.

| Hạng mục | MLX hiện tại | GGUF/llama.cpp |
|---|---|---|
| `num_ctx=16384` | Gợi ý sizing | Dùng để cấp context cho runner |
| `stop` | Không đối sánh chuỗi trong đường MLX đã kiểm tra | Chuyển trực tiếp cho llama-server |
| `num_predict` | Giới hạn bởi context model còn lại | Có giới hạn riêng và có thể context shift |
| Cache | Prefix cache MLX | Gửi `cache_prompt=true` |
| Penalty | Đã xác minh công thức MLX | Chuyển các hệ số sang llama-server |
| Seed và temperature 0 | Greedy MLX | Chuyển rõ cả hai giá trị 0 |
| Trọng số | Safetensors NVFP4 | Phụ thuộc loại GGUF và quantization |
| Chat template | `raw=true`, không render | Vẫn bỏ render phía Ollama |

### Những thay đổi có căn cứ trực tiếp

**Context.** Ollama khởi động llama-server với:

```go
"-c", strconv.Itoa(launch.opts.NumCtx * launch.numParallel)
```

`llm/llama_server.go:429`

Context được cấp theo số slot song song. Logic chuẩn bị prompt còn kiểm tra giới hạn từng context và xử lý shift/truncate (`llm/llama_server.go:311–375`).

**Generation budget.** `boundedNumPredict` giới hạn yêu cầu âm hoặc quá lớn ở `10 × num_ctx` (`llm/llama_server.go:81,124–136,1732`). Với 16384, trần đó là 163840 token, tùy điều kiện shift và dừng sớm.

**Stop, cache, penalty.** `llm/llama_server.go:1747–1765` chuyển rõ:

```text
cache_prompt     = true
stop             = request.Options.Stop
repeat_penalty   = request.Options.RepeatPenalty
repeat_last_n    = giá trị được chuyển đổi
frequency_penalty
presence_penalty
temperature
seed
```

Các trường `temperature` và `seed` trong struct gửi sang llama-server không có `omitempty` (`llm/llama_server.go:1500–1516`).

### Những điều chưa thể xác minh

Từ phần mã Ollama được giao, tôi xác minh được tham số **được chuyển sang llama-server**, nhưng chưa xác minh được toàn bộ implementation C++ thực thi sampler của binary Windows tương ứng. Vì vậy chưa thể khẳng định chắc chắn:

- Presence penalty có tính prompt giống MLX hay không.
- Thứ tự áp dụng penalty, temperature và các bộ lọc sampling.
- Chi tiết xử lý stop, BOS, EOS và seed trong binary cụ thể.
- Sai khác do loại GGUF, metadata, kernel CPU/CUDA/Vulkan và cấu hình phần cứng.

Một rủi ro quan trọng khác là **cùng request chưa chắc tạo ra cùng options sau hợp nhất**. GGUF có thể mang generation defaults khác hoặc model được import không có `presence_penalty=1.5`. Ollama đọc metadata generation defaults của GGUF tại `server/images.go:118–119,792,828`.

## 5. Kết luận cho thiết kế thí nghiệm

Nếu mục tiêu là giảm sai lệch so với reader PARSER, tôi ưu tiên các thay đổi sau cho một lượt thí nghiệm riêng, không can thiệp lượt đang chạy.

| Ưu tiên | Điều chỉnh | Lý do |
|---|---|---|
| 1 | Đặt rõ `presence_penalty=0` | Loại bỏ penalty lên token cần sao chép |
| 2 | Đồng bộ prompt đã render với `enable_thinking=False` | `raw=true` tự nó không bảo đảm tương đương |
| 3 | Đồng bộ `max_tokens=512`, stop `unknown` và hậu xử lý | Tái hiện hành vi reader |
| 4 | Dùng `temperature=0.7` nếu mục tiêu là tái lập bài gốc | Greedy là một điều kiện thí nghiệm khác |
| 5 | Kiểm soát context 5120 tại tầng client | `num_ctx` của MLX không tạo hard cap tương ứng |
| 6 | Xác minh generation config checkpoint gốc | Chốt `top_p`, `top_k`, `min_p`, repetition penalty |

Nếu mục tiêu riêng là **đánh giá khả năng trích nguyên văn bằng greedy**, cấu hình đối chứng hợp lý là:

```json
{
  "temperature": 0,
  "seed": 0,
  "presence_penalty": 0,
  "frequency_penalty": 0,
  "repeat_penalty": 1,
  "repeat_last_n": 0,
  "num_predict": 512
}
```

`repeat_last_n=0` vô hiệu hóa penalty ring theo `M/sample/sample.go:230–236`.

**Nhận định cuối:** Sai lệch cần ưu tiên kiểm soát nhất hiện nay là `presence_penalty=1.5` được kế thừa ngầm trên MLX. Nó vẫn hoạt động ở temperature 0, tác động lên cả prompt và có cơ chế trực tiếp làm giảm khả năng sao chép nguyên văn. Trong khi đó, reader PARSER theo mã được giao có `presence_penalty=0` một cách xác định, độc lập với việc tìm được `generation_config.json` hay không.