# IMPLEMENTATION_AUDIT · kiểm toán mã và thí nghiệm vòng 4
Cập nhật 26/12/2026, E2 ở 166–168/256 câu. Không tuyên bố mã hoàn toàn đúng; chỉ nêu cái đã kiểm và cách kiểm.

**Kết luận:** kết quả E2 và các kết luận đang dùng vẫn đứng vững. Có 1 lỗi CRITICAL, nằm ở mã P7 bổ sung **chưa chạy**, đã sửa. **Bổ sung sau:** phát hiện sai lệch cấu hình số 9, chạm mọi thí nghiệm dùng Ollama; kết luận về mức độ đọc sót của reader chờ phép thử độ nhạy. B1, P4, micro, P7, P8 được phép chạy tiếp theo hàng đợi.

## 1. Lỗi đã tìm thấy
| # | Mức | Nơi | Lỗi và nguyên nhân | Ảnh hưởng, chiều lệch | Sửa, test hồi quy | Ai tìm |
|---|---|---|---|---|---|---|
| 1 | CRITICAL | `p7_supp.py` (kéo theo `norag.py`, `gain_read.py`), chỉ ở chế độ p7 | Tách chunk bằng nhãn `Document` trong khi chunk mang nhãn `Paragraph`: kho còn 607 thay vì 19.200 đoạn | Chưa có kết quả nào bị nhiễm. Nếu chạy: phá hỏng mọi số BM25 mức đoạn ở 112K | Đã sửa; `CheDoP7` | Codex 26 |
| 2 | MAJOR | `p8_closed.py` | R5 trả tới 10 đoạn thay vì 5 | P8 chưa chạy | Đã sửa; `test_hoi_quy_R5_dung_5` | Codex 25 |
| 3 | MAJOR | `p8_closed.py`, phần 112K | "No answer found" chứa "no" nên câu không trả lời được tính đúng khi đáp án là "no" | P8 chưa chạy; lợi cho bên hay bỏ trả lời | Đã sửa; `test_p8_an.py` | Claude |
| 4 | MAJOR | `p8_closed.py` `an()` | Thiếu mẫu vẫn in như có phán quyết | P8 chưa chạy | Chặn, khoá 116 ID; `test_p8_an.py` | Codex 26–28 |
| 5 | MAJOR | `common.py` | Một lần mất kết nối làm chết script và treo cả hàng đợi sau | P4→P8 chưa chạy | Thử lại 4 lần, có in log; đã thử bằng máy chủ giả | Claude |
| 6 | MINOR | `run.py` `answer()` | Thẻ `<answer>` lồng nhau: tách khác mã gốc | 1 câu (hqa-30), điểm không đổi | Giữ nguyên trong E2/B1 để so ghép cặp; P8 chấm lại từ trace theo mã gốc | Cả hai |
| 7 | MINOR | `run.py` `chunks()` | Chunk đầu đếm thừa 1 token so với mã gốc | 4/266 tài liệu khi thử cùng bộ đếm | Không sửa giữa chừng; ghi là sai lệch | Cả hai |
| 9 | MAJOR (độ trung thành) | Cấu hình Ollama của `qwen3.5:4b`, mọi lời gọi từ E2 trở đi | Ollama tự đặt `presence_penalty` 1,5, top_k 20, top_p 0,95; mã ta không ghi đè, mã gốc không đặt penalty | Có tác dụng thật: đặt về 0 thì 3/8 phản hồi reader và 3/3 phản hồi lead khác E2. Chiều lệch chưa biết; nghi làm giảm trích nguyên văn, tức **dìm reader** | Không sửa giữa hàng đợi (mọi nhánh dùng chung). Đo bằng `sensitivity/` | Claude, sau audit lần 1 |
| 8 | MINOR | `e2.py` `gold_chunk` | Lệch 1 | Không phân tích nào dùng trường này | Không dùng trường này | Codex 26 |

Hai test của tôi ban đầu quá yếu (đổi ngưỡng RA hay quên cập nhật sổ vẫn qua). Codex phát hiện bằng đột biến; giờ cả ba đột biến đều bị bắt.

**Nghi vấn đã bác bằng dữ liệu:**
- *B1 gửi rác "Unknown" cho lead:* không. 185 phản hồi được giữ thêm đều có câu trích.
- *P4 lệch vì 512 so với 1.024 token:* không phản hồi nào chạm 512.
- *Reader bị dìm vì cách gán đoạn:* không. Ba cách gán, xem mục 3.

## 2. Thành phần
| Thành phần | Kỳ vọng | Phép kiểm và kết quả | Kiểm độc lập | Còn chưa chắc |
|---|---|---|---|---|
| Prompt, tool | trùng mã gốc | so chuỗi: trùng | Codex | ghép template mới đọc mã, chưa so từng token |
| Parse tool call | như mã gốc | 0 khác trên mọi trace | Codex | — |
| Lọc "unknown" và parse reader | như mã gốc | 0 khác sau lọc | Codex | mã gốc dùng json_repair, chưa cài; 1–2 JSON hỏng |
| Chấm Sub_EM | như mã gốc | 0 khác (A, F, G, GF) | Codex | bộ chấm gốc vốn dễ dãi: 9 câu E2 đúng nhờ khớp một phần |
| Mã hiện tại = mã đã chạy E2 | tái tạo được | nhánh A 166/166, F/G/GF 504/504 giống hệt | — | bản mã trước 15:22:58 không còn |
| Cắt ngữ cảnh | không cắt | lead tối đa 13.389/16.384 token; reader tối đa 4.741 | Codex | 112K chưa đo; đã thêm ghi token và cảnh báo |
| Trace đầu-cuối | log = thứ mô hình thấy | mọi câu, 0 vi phạm; đọc tay 3 câu | Codex đọc mã | — |
| BM25 | đúng công thức | khớp hai bản tham chiếu viết riêng | Codex, 602 truy vấn | hoà điểm phá theo thứ tự đoạn |
| Đoạn vàng | đánh số từ 0 | trùng tiêu đề: đúng vị trí 0,61; lệch ±1 chỉ 0,03 | Codex | nhãn 2Wiki có câu không đủ chứng minh đáp án |
| R5, RA | không gọi reader; ngưỡng 0,7; sổ đúng | test bất biến, biên, đột biến | Codex | chưa chạy mô hình thật |
| Phát lại ngân sách | 100% = đọc hết, 0% = rỗng | test bất biến | Codex | truy vấn cố định |

## 3. Tính lại kết luận đang dùng (`recompute_coverage.py`, 161 câu, 338 đoạn vàng)
| Kết luận | Đã báo | Tính lại độc lập |
|---|---|---|
| BM25 top-5 phủ đoạn vàng | 96% | 95,0% (Codex 94,9%) |
| Reader đọc hết | 89% | 88,2–89,1% (Codex 88,3%) |
| Chỉ reader có / chỉ BM25 có | 3 / 23 | 4 / 24–27 (Codex 5 / 26) |
| BM25 hơn reader, trung bình theo câu | — | +6,4 [3,6; 9,6] với cách gán rộng nhất cho reader |
| Phần dư hơn BM25 đoạn, 25% ngân sách | +5,2 | +5,0 [2,7; 7,4] |
| Im lặng thuần | — | 62%; tính cả phản hồi PARSER gốc bỏ là 70% |

- Khớp nguyên văn quá chặt chỉ cho reader 61%, do 2Wiki thiếu dấu cách sau dấu chấm. Không dùng con số này.
- Token reader đã báo ước theo 3,75 ký tự/token; thực đo 3,98, tức **thổi cao khoảng 6%**.
- "Cache ấm" chỉ là số chunk khác nhau, **chưa đo** cache hit thật.

## 4. Trạng thái từng thí nghiệm
| | Mã | Dữ liệu | Chấm điểm | Công bằng | Kết quả |
|---|---|---|---|---|---|
| E2 | đã kiểm độc lập | đạt | đạt | tái lập **một phần**: lượng tử nvfp4 4 bit, presence_penalty 1,5, reader temperature 0 thay 0,7, đếm token xấp xỉ, ngữ cảnh 16K | VALID để chẩn đoán; không gọi là kết quả của PARSER gốc |
| B1 | đã kiểm trên phản hồi E2 | như E2 | như E2 | chỉ khác cách lọc | PENDING |
| P4 | đã đọc và thử khô | đạt | thêm bản gán chặt | ngân sách sinh khác nhưng chưa chạm trần | PENDING |
| Micro | đã đọc | câu đã xem trước | đạt | chỉ 2 ca M1 (tiêu chí ghi 4); tiền tố trung tính bằng số từ, không bằng token | PENDING, chỉ thăm dò |
| P7 | đã sửa, có test | đạt | đạt | mức 25% thực đọc 26,9% chunk | PENDING |
| P8 | đã sửa, có test | 116 câu xác nhận | đạt | bảng dưới | VALID trong cấu hình này (27/12); R5 chưa kết luận, bỏ RA; chờ S1 |
| Phân tích CPU vòng 4 khác (bế tắc, tách lỗi, chi phí) | mới kiểm phần dùng chung | — | — | — | PARTIALLY VALID, chỉ thăm dò |
| Vòng 1–3, MuSiQue | **chưa kiểm trong lần này** | — | — | — | PENDING VERIFICATION |

**P8, cấu hình ghép cặp**
| Cấu hình | B1 | R5 / RA | Cố ý khác? |
|---|---|---|---|
| Câu, thứ tự đoạn, mô hình, lượng tử, prompt lead, seed, 16 vòng, ngắt 55.000 ký tự | giống | giống | — |
| Thứ công cụ trả về | câu trích từ mọi chunk | 5 đoạn / đọc chọn lọc + sổ | có, biến nghiên cứu |
| Prompt lead nói về "agents" | đúng thực tế | không đúng với R5 | không; có thể bất lợi cho R5 |
| Token reader, lượt gọi | đọc hết | 0 / ít hơn | có |
| Token vào lead | ít | R5 nhiều hơn | hệ quả; báo riêng |
| Thời gian | — | không so được khi trúng cache | dùng token thay |

## 5. Năm mức tái lập, không được lẫn
| Mức | Hiện có | Trạng thái |
|---|---|---|
| Phát lại từ cache | giống hệt mọi câu E2 | đạt; chỉ chứng minh mã, không chứng minh mô hình |
| Suy luận mới cùng cấu hình | 8/11 phản hồi giống hệt (mẫu dò) | **không hoàn toàn tất định** dù temperature 0; S4 sẽ đo |
| Đúng thuật toán so với mã gốc | parse, lọc, chấm khớp | đạt phần logic; chunk đếm xấp xỉ |
| Đúng cấu hình bài gốc | temperature reader, penalty, lượng tử, số token đều khác | **chưa đạt** |
| Khái quát sang mô hình khác | chưa có | chưa thử |

## 6. Kết luận nào bị sai lệch số 9 và temperature chạm tới
| Kết luận | Trạng thái |
|---|---|
| Lỗi "unknown" có trong mã gốc | không bị ảnh hưởng (đọc mã); **tần suất** thì có |
| BM25 phủ 95% | gần như không, trừ truy vấn do lead sinh |
| Reader phủ 88–89%, "BM25 hơn reader" | PENDING (S1, S3) |
| Đọc lại ít cho bằng chứng mới | PENDING (S2). Ở temperature 0, cùng prompt gần như luôn cho cùng câu trả lời, nên E2 không thể thấy lợi ích của đọc lặp |
| Tỉ lệ im lặng 62% | PENDING |
| B1, P4, P8 so sánh trong nội bộ | dùng được trong cấu hình này; không suy ra cấu hình gốc |
| Hướng từng bị hạ dựa vào E2: S (đổi cách đọc), P-2 | **để mở**, xét lại nếu S2 đạt |

## 7. Việc còn lại
- Sau B1 và P4: chạy lại `replay_e2.py`, `p4_recheck.py`, bộ test; kiểm `calls_meta.jsonl` xem có prompt bị cắt ở 112K.
- Trước khi quyết định dựa lại vào vòng 1–3: kiểm kết quả đó trước.
- Cổng tái lập E2 lệch nhiều yếu tố cùng lúc. Nếu trượt, phải tách nguyên nhân trước khi nói PARSER yếu.

## 8. Chạy lại kiểm toán (`supporting/audit/`, chỉ CPU, mỗi lệnh dưới 15 giây)
`test_correctness.py` · `test_p8_an.py` · `replay_e2.py` · `replay_fg.py` · `trace_check.py` · `recompute_coverage.py`. Phiên bản và mã băm: `audit/MANIFEST.md`. Báo cáo gốc của Codex: `codex_raw/L26–L28_answer.md`.

## 9. Kiểm toán cấu hình suy luận thực tế (26/12/2026, Codex lượt 33 độc lập, 35 phản biện)
Nguồn: request trong script, `/api/show`, nhật ký server, mã Ollama v0.40.21, mã PARSER, mã SGLang v0.5.10.post1. Bảng theo từng thí nghiệm: `supporting/runtime_manifests/`.

| Tham số | Ta gửi | Thực dùng ở ta | Bài gốc (reader) | Mức kiểm chứng |
|---|---|---|---|---|
| temperature | 0 | 0, lấy argmax sau khi trừ penalty | 0,7 | mã nguồn |
| presence_penalty | không gửi | **1,5**, từ tham số model | 0 (mặc định giao thức SGLang, model card không áp tự động) | `/api/show` + mã |
| Phạm vi penalty | — | **64 token gần nhất, tính cả đuôi prompt** | chỉ token đã sinh, không cửa sổ | mã nguồn |
| top_k / top_p | không gửi | 20 / 0,95; vô tác dụng ở temperature 0, **có tác dụng ở 0,7** | nhiều khả năng không cắt: HuggingFace không có generation_config.json | chưa chắc: thư mục model của tác giả có thể khác |
| min_p, repeat, frequency | không gửi | 0 / 1 / 0 | như nhau | mã |
| seed | 0 | không dùng ở temperature 0 | server tự sinh | mã |
| **num_ctx** | 16384 | **chỉ là gợi ý**; tiến trình chạy `--ctx-size 8192` | 5120 | nhật ký: 11 prompt trên 8192 token, dài nhất 12.686, được xử lý đủ |
| **stop** | `<\|im_end\|>` | **bị bỏ qua**; dừng nhờ token kết thúc | dừng ngay tại "unknown" | mã; 0/2.923 phản hồi reader E2 lọt token điều khiển |
| Template | raw, tự ghép | không áp template | template tokenizer, tắt suy nghĩ | đã đối chiếu mẫu chuỗi ở lần audit trước |
| Lượng tử hoá | — | nvfp4 | bf16 | `/api/show` |
| Cache | — | tự dùng lại tiền tố | radix cache | nhật ký |

**Ảnh hưởng tới kết luận cũ**
- **Không thấy prompt E2 nào bị cắt**, ghép từng request với số token của chính nó (`audit/truncation_e2.py`, 205 câu, 4.193 lượt): 7 prompt trên 8.192 token có tỉ lệ ký tự/token 3,62–4,19, không vọt lên như khi bị cắt. Cảnh báo "chạm num_ctx" trong `common.py` vì vậy là thừa. P7/P8 112K chưa chạy, phải kiểm lại sau.
- Penalty phạt cả token cuối prompt (có truy vấn), nên *có thể* cản chép tên trong truy vấn. Đây là cơ chế khả dĩ, chưa phải suy giảm đã đo. Mốc hiện có: 1.223 mảnh trích của E2, 83,6% khớp từng ký tự, 95,0% khớp khi bỏ dấu câu và hoa thường (`audit/fidelity_e2.py`).
- Ô c2 của phép độ nhạy vẫn cắt top_k 20 / top_p 0,95, nên **không hẳn là "gần bài gốc nhất"**. Giữ nguyên c2, thêm ô cP trong X1.
- Rút lại câu "mọi nhánh chung cấu hình nên so sánh nội bộ vẫn dùng được". Đúng hơn: B1, P4, P8 trả lời câu hỏi **tại cấu hình này**; P8 đặc biệt có thể lệch vì R5 không có reader. Chưa được khái quát sang cấu hình khác trước độ nhạy và X1.

**Chuyển sang RTX 5060 Ti:** cùng request sẽ đổi hành vi. Đường GGUF/llama.cpp *thực thi* num_ctx và stop, có thể mang tham số mặc định khác, lượng tử khác. Bắt buộc: gửi tường minh mọi tham số, chạy lại manifest, và so 24 câu độ nhạy trước khi gộp số liệu hai máy.

**Chưa xác minh được:** giá trị bên trong bộ lấy mẫu đang chạy (chỉ suy từ mã); bản cài có đúng bằng mã gắn thẻ hay không; bản model và phiên bản SGLang tác giả thật sự dùng khi đo; nguyên nhân 3/11 phản hồi temperature 0 không lặp lại (MLX có căn chỉnh điểm khôi phục cache nên chưa thể đổ cho cache).

**Lỗi tìm thấy ở thí nghiệm mới, đều sửa trước khi chạy:** X2 mở sai thư mục nên dừng ngay (CRITICAL, test của Claude không gọi nhánh này); mẫu phụ chọn bằng đáp án vàng bị dùng làm mẫu chính; đoạn BM25 điểm 0 vẫn góp vào phép lai; "dư địa" phồng khi baseline ngoài mẫu chọn sai; nhiễu nền in ra nhưng chưa đi vào phán quyết ở X1; nhánh "đạt" của X2 không thể xảy ra; hàng đợi vẫn phân tích khi bước chạy hỏng (Codex lượt 36).

## 10. Thuật toán belief, X1, X2 (26/12/2026, Codex lượt 37–40)
| Thành phần | Trạng thái | Căn cứ |
|---|---|---|
| Cập nhật belief `belief/bel.py` | VALID | khớp bản liệt kê độc lập, test ngẫu nhiên, biên, xác suất 0, ổn định số |
| So belief qua truy vấn, bản 1 và 2 | INVALID / SUPERSEDED | sai độ nhạy; sai đích của tỉ số khả dĩ. Giữ ở `belief/v1`, `belief/v2` |
| Bản 3 `belief/carry2.py` | PARTIALLY VALID | có đối chứng dương; mới chạy trên tập thăm dò; Codex chưa xem lại lần sửa cuối |
| X1, X2 | PENDING, chưa chạy | test đạt sau khi sửa; Codex chưa xem lại hai chốt cuối (nhóm Wiki, truy vấn rỗng) |

**Cập nhật sau Codex lượt 41–44**
| Thành phần | Trạng thái | Căn cứ |
|---|---|---|
| E2 | VALID tại cấu hình đang chạy | 256/256, 0 lỗi; phát lại trùng 256/256; cổng tái lập đạt |
| `belief/carry2.py`, `c58.py` trên 140–256 | VALID theo tiêu chí khoá | mở một lần; Codex 43 không thấy lỗi ở từng phán quyết |
| `belief/orc.py` | PARTIALLY VALID | nền khớp chéo khác M0; hai oracle dừng đã tính lại cùng nền, oracle "nhu cầu đổi" thì chưa |
| `belief/gstop.py` | VALID, chỉ là phát triển | Codex 44 không thấy rò nhãn; tự chạy Newton ra −7,7% / +3,8% (bản gốc chưa hội tụ hẳn, không đổi dấu); Codex 46 tính lại độc lập nền và oracle, khớp |

**Codex lượt 45–48**
| Thành phần | Trạng thái | Căn cứ |
|---|---|---|
| Thước "giữ vòng trúng" ở `repair.py`, `filt.py`, `orc.py`, `gstop.py`, `carry2.py` (C4) | PARTIALLY VALID (MAJOR) | tính đúng định nghĩa đã khoá, nhưng bỏ qua đoạn mới thứ hai trong cùng vòng; phán quyết khoá giữ nguyên, không dùng làm mức giữ thật |
| `stopping/strict_check.py`, `strict_h.py` | VALID, thăm dò | Codex 48 viết mã riêng, khớp |
| `stopping/late.py` | VALID | tái lập phản ví dụ của Codex |
| `stopping/cover.py` | VALID, thăm dò | Codex 49 kiểm bản cũ; Codex 51 viết lại và tái lập bản mới (−17,81% [−27,56; −0,88], seed khác) |
| ST-1 | PENDING, chưa chạy | test đạt, chạy thử model giả đủ 998 vòng; Codex 47, 48 bắt lỗi chi phí, nội suy, lưới, hàng đợi, đã sửa |
| `stopping/lossy.py`: "mở trúng 52" | PARTIALLY VALID (MAJOR) | đếm đúng theo khớp chuỗi, nhưng 45/59 vòng không có dữ kiện theo nghĩa; không dùng làm bằng chứng lợi ích |
| strict trên E2 | PARTIALLY VALID (MAJOR) | 31 câu đã trả lời bị chấm sai vì cách viết hoặc nhãn; so sánh cặp vẫn dùng được, mức tuyệt đối thì không |
| `actions/loop.py` | PENDING Codex | test đạt; phát lại cache trùng E2 255/256, B1 237/237 |
| `actions/ax1.py`, `an_ax.py` | PENDING Codex, chưa chạy | test đạt; tiêu chí khoá |
| `actions/loop.py` (look), `close/*.py`, DEV-1 | PENDING Codex | test đạt; chạy thử toàn tuyến bằng model giả |

**Codex lượt 53–55 (26/12, 21:40)**
| Thành phần | Trạng thái | Căn cứ |
|---|---|---|
| P4 | VALID | đủ 60 câu, 0 lỗi; kiểm lại bằng luật gán chặt cho cùng kết luận |
| `actions/loop.py` bản trước 20:47 | SUPERSEDED (CRITICAL) | gán nguồn quá lỏng; lượt xem lại ở lượt trần không đưa đoạn. Chưa phép vòng kín nào dùng nó |
| `actions/loop.py` hiện tại | VALID theo test | parity 255/256 và 256/256; Codex 55 xác nhận các sửa của lượt 53. Nhánh T5-last: Codex 56 thấy sai thứ tự mảnh, đã sửa |
| `ax1.py`, `an_ax.py` | VALID theo test, PENDING chạy | Codex 55: O/N đúng số đoạn cả 256 câu |
| `an_dev1.py`, `an_dev2.py` | VALID theo test, Codex 56 đã kiểm và các điểm nêu ra đã sửa | đã sửa độ phủ dùng thông tin tương lai, kiểm phần đầu, ID trùng, xung đột quy tắc |
| `close/fair_cap.py` | PARTIALLY VALID (MAJOR) | mốc trần dùng thông tin tương lai; quyết định về CLOSE hạ thành HOLD |
| `verify/ent.py`, `simple.py`, `gap_mq.py`, `dense.py` | VALID, thăm dò | Codex 55 tái lập 173, 211, 210, 208 trên 222 (BM25); `dense.py` chưa được kiểm |

## Bổ sung 26/12/2026 (Codex 58, 62, 65, 66)
| Phép | Trạng thái | Ghi chú |
|---|---|---|
| JR-1 bản đầu | SUPERSEDED | MAJOR: bỏ qua hằng chặng đầu, nhận bộ "NONE", chọn đường theo thứ tự hàng |
| JR-1b | PARTIALLY VALID | còn khớp tên lỏng; n = 16; kế hoạch vàng |
| MASK-1 | INVALID | thiếu ánh xạ hằng, không buộc trả mã |
| MASK-1b | PARTIALLY VALID | nhận nhiều mã, chặt thì 9/16 thay vì 10/16 |
| ORD-1 Claude | PARTIALLY VALID | trần token giữa nhánh chưa ngang nhau |
| SUP-1, ansq, gate_real, an_dev2 | PARTIALLY VALID | đã sửa sau L58/L62; chưa ghim phiên bản model Codex, khoá cache run_strong chưa gồm nội dung đề |
| Nối bản 2 (gap/join2.py) và bản tham chiếu Codex | VALID trong phạm vi thử | trùng trên 112 bảng thật và 5.000 bảng ngẫu nhiên; đặc tả còn mơ hồ khi bí danh gặp tên có dấu phẩy |
| Chấm lại 16 câu (gap/rescore.py) | PARTIALLY VALID | có danh sách tương đương duyệt tay sau khi thấy kết quả |
| Can thiệp vàng, cooc, bindctl | PARTIALLY VALID | chẩn đoán, n nhỏ, dùng nhãn vàng |
| JR-1b theo điểm cũ | SUPERSEDED | thay bằng bảng chấm lại ở tài liệu 46 |

## 27/12/2026 · Codex 73, 74 và Claude
| Thành phần | Trạng thái | Ghi chú |
|---|---|---|
| `strong/ground/run.py` (GROUND-1) | PARTIALLY VALID | MINOR: `score` coi thiếu tên sông là từ chối; STEPS không được chấm; bí danh hợp nhất trước khi lọc phủ định. Không thấy đảo kết quả Haiku; Opus chưa được soát từng câu bởi Codex |
| `strong/future/fut1_v1_chua_chay.py` | SUPERSEDED | Chưa từng chạy; 5 lỗi thiết kế (Codex 73) |
| `strong/future/fut1.py` (FUT-1) | PARTIALLY VALID | Mã đạt, nhưng điều kiện hợp lệ đã khoá không đạt; hàm `bm25` thực chất là tổng IDF nhị phân |
| `strong/future/simr.py` (SIM-R) | SUPERSEDED bởi `simr2.py` | MAJOR: sai đại lượng khoá; quyết định không đổi. `simr2.py` PENDING Codex |
| `strong/future/simv.py` (SIM-V) | VALID | Codex tái tính độc lập, khớp |
| `strong/an_sup1.py` | VALID sau sửa | Lỗi phép gán sau `continue`; PENDING Codex |
