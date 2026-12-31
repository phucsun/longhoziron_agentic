# #0046 · Dự toán API dựa trên hai transcript #0045

Ngày đối chiếu 30/12/2026. [OpenAI GPT-4.1 mini](https://developers.openai.com/api/docs/models/gpt-4.1-mini) liệt kê snapshot `gpt-4.1-mini-2025-04-14`, Chat Completions, tối đa 32.768 token đầu ra, giá chuẩn mỗi triệu token 0,40 USD đầu vào không cache và 1,60 USD đầu ra. [Lịch ngừng hỗ trợ chính thức](https://developers.openai.com/api/docs/deprecations) ghi deprecated từ 14/10/2026 và tắt 14/01/2027. Chỉ xem xét chạy trước ngày tắt nếu tài khoản có quyền, phải kiểm tra lại lịch và giá trước khi chi tiền. Sau đó khóa chạy, không tự chuyển model. Chưa xác nhận quyền tài khoản hoặc gọi model.

Dùng HTTPX trực tiếp tới OpenAI Chat Completions, tin nhắn văn bản, tắt thinking và reasoning_effort, một completion mỗi request. Đặt MAX_TOKENS_AGENTS và MAX_TOKENS_TOOLS cùng bằng 2048, khác mặc định 16000 và mock 256. [Bảng đủ 28 request](cost.txt) gồm SHA-256 transcript từng nhánh, số thứ tự, bước, token vào, token ra mock, USD theo độ dài mock và USD nếu từng lần sinh đủ 2048 ở cùng độ dài đầu vào. Dòng tổng từng bước lược số thứ tự. Dòng ghép cặp nhân số cặp với hai transcript.

|Đơn vị|Số request|USD theo độ dài mock|USD ở 2048 token ra/lần|
|---|---:|---:|---:|
|Original|14|0,0063272|0,0515992|
|Ours|14|0,0063056|0,0515776|
|1 cặp|28|0,0126328|0,1031768|
|13 task, mỗi task 1 cặp|364|0,1642264|1,3412984|
|3 cặp concurrent|84|0,0378984|0,3095304|

Mỗi phép chiếu cố định cấu trúc của đúng một cặp TargetPort có retry. Đây không phải trần chi phí hay dự báo đã hiệu chuẩn. Mô hình thật có thể sinh thêm lượt, thay đổi đầu vào các bước sau, dùng context dài hơn và gặp timeout. Không dùng con số này để quyết định đủ ngân sách. Dùng sổ chi phí chung và kiểm tra trước từng request.

Tái lập bằng Python trong venv STRATUS, chạy `python cost.py < /path/to/o200k_base.tiktoken` tại thư mục này khi còn hai ledger /tmp/lhai45/{a,b}/try2/llm_requests.jsonl. Dùng [từ điển tokenizer OpenAI](https://openaipublic.blob.core.windows.net/encodings/o200k_base.tiktoken) với SHA-256 kiểm tra trong mã. Đếm token từng giá trị role/content bằng o200k_base và ước lượng thêm 3 token mỗi message cùng 3 token khởi tạo trả lời. Framing thực tế có thể khác. Không có tool schema đính kèm trong hai ledger. Không lấy token evaluator làm billing.
