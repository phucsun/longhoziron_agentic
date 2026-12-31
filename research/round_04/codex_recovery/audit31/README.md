# #0031 · Kiểm toán lợi thế thuật toán

[Báo cáo](../../../../codex/0031_2026-12-29_advantage.md) · [Phương pháp và chứng minh](../../METHOD.md#audit31) · [Kế hoạch](protocol.md) · [Khóa kế hoạch](plan.lock)

Đây là phân tích thăm dò sau khi xem #0030. Chỉ đọc dữ liệu cũ. Không có tập xác nhận mới, thao tác cluster, model hay API. Các hàng ghép cặp là nhiều cách xử lý cùng 96 lịch, không phải hàng nghìn episode độc lập. Kế hoạch khóa sau điều tra năm lỗi và trước so sánh mới. Mã và số đo sau đó được lưu bằng manifest riêng. Không dùng manifest thay cho bằng chứng đăng ký trước.

## Đọc kết quả

* [Kiểm toán theo ID](identity.csv) từ [forensic.py](forensic.py) đối chiếu B, Enum, Frequency #0030 và DRD với số học phân số. P là gán phù hợp cả lịch sử và hiện tại, R bỏ ràng buộc lịch sử. Cột inP và inR do evaluator kiểm tra toàn đường đáp ứng và demand. Dùng chúng để phân tầng kết quả sau khi quyết định.
* [Năm lỗi](errors.csv) và [ép từng phép đo](forced.csv). Mỗi bộ trong prefix lần lượt là số biểu thức sau lịch sử, số gán còn phù hợp với hàng hiện tại, chỉ báo còn đường thật. Các chuỗi chữ số là tập đích đơn vị. X là tập rỗng. Kênh 7 là tải. guard ghi kênh rồi hành động, dấu gạch chỉ không đọc hoặc không quyết định. Phép ép thay thế truy vấn cũ. rejects_final kiểm tra riêng việc thêm câu trả lời sau truy vấn cũ. P_plus_oracle đưa cả họ thật vào để chẩn đoán.
* [Chính sách](policy31.py), [đối chứng](engines.py) và [replay](replay.py) tạo [6.912 dòng quyết định](traces.csv), [tổng hợp](panel.csv) và [bảng ngắn](panel.txt). Trong bảng ngắn mỗi ô là đúng / sai / hại thêm / số phép đo. Chi phí bằng số ký tự trong q. Bốn cột ứng với ngân sách 0–3. Hại thêm theo #0030 chỉ tính khi giá trị factual cuối vốn đúng bị sửa sai. Kênh đã đọc và đích r bị loại. Mọi arm dùng một callback chỉ trả lời sau lựa chọn.
* A và A.enum dùng R. B và enum dùng P. fast và grouped so khối lượng nhóm thuần, grouped bảo toàn bội số sau chiếu. Ascan áp dụng điểm này trên R. FreqP và FreqR dùng 1 cộng số cửa sổ khớp theo cú pháp. Pfirst và Rfirst chỉ chứng nhận trên R và thay thứ tự ưu tiên khi chọn phép đo. veto cần P và R cùng đồng thuận trên vết B. OrderFixed chọn phía trái trước nếu hữu ích, OrderUniform dùng số đường đơn điệu, OrderAll xét mọi kênh đáp ứng ở ngân sách một, OrderGuided ưu tiên gán được chuyển giao. Order chỉ giả định thứ tự, không giả định quan hệ với tải.
* [Tách bộ chọn và chứng nhận](cross.csv), [chênh lệch từng cặp](pairs.csv), [nội suy chi phí](frontier.csv) do [attribution.py](attribution.py). p_high là xác suất chọn ngân sách low+1 trước khi thấy ca. Risk nội suy là tỉ số số sai kỳ vọng trên số hành động kỳ vọng. Chỉ báo cáo điểm trong đoạn giữa hai ngân sách kề nhau. Các giao điểm là phân tích mô tả hậu nghiệm.
* [Tất cả câu trả lời hợp lệ](blindspots.csv) chỉ cho evaluator. [Đường đối chứng](witnesses.csv) khớp những gì đã đo và cho đích khác dưới giả định đơn điệu. [Kiểm tra giới hạn](limits.txt) gồm vét cạn miền 0..3, vi phạm đơn điệu và [so cây tối ưu](depth.csv) trên 84 ca chính xác. Chính sách thường lặp một bước khi ngân sách lớn hơn một. Chỉ depthDRD và depthEnum lập cây toàn độ sâu.
* [Bộ kiểm tra độc lập bằng stdlib](check31.py) dựng lại ngữ pháp, đáp ứng, trọng số, tính hợp lệ của quyết định và các cận bằng 1.716 đường đơn điệu. [Kết quả](check.txt) kiểm tra tối ưu bước tiếp theo cho các arm hữu hạn dùng khối lượng. MI và EC² được đối chiếu vết gốc ở b=1, không kiểm toán lại tối ưu điểm entropy hoặc cạnh cho từng bước sau. [Replay che dữ liệu](isolation.py) chỉ cấp đầu vào công khai và băng trả lời đúng thứ tự. [Kết quả](isolation.txt) kèm kiểm tra lịch sử trên một số ô chi phí. Cùng tác giả, chưa có kiểm toán bên ngoài hay cách ly hệ điều hành.

## Đọc bảng chi phí

[Đầu vào](inputs.py) · [Đo](scale.py) · [322 dòng tổng hợp](scale.csv) · [Ba lượt đo gốc](timing.csv) · [Kiểm tra đồng nhất](scale.txt)

Mỗi ô đại số có bốn chương trình nguồn, mỗi nguồn bốn yêu cầu. Đó là cùng các công thức và bộ tham số dùng lại giữa các ô nhằm đo chi phí. Giữ bốn công thức sinh trong từ điển để khảo sát trong lớp. Không cung cấp chỉ số chương trình thật. count lấy tập lồng nhau, ops đổi số toán tử. variables phân rã hệ số thành tổng nhiều biến địa phương nên có dư thừa. stages ghép thêm phép biến đổi phụ thuộc đầu ra trước và biến chung ở cùng 63 chương trình. product cho phép mọi tổ hợp, tối đa 1.008 chương trình. history lặp lịch hữu hạn khi dài. Tại archive, -1 chỉ số cửa sổ thay đổi, gồm hai lịch sử khác nhau và một trường hợp không có liên kết. Đơn vị chi phí nguồn là từng đáp ứng và từng tải được cấp. Không dùng các ô thời gian để khẳng định tổng quát hóa.

Mỗi lần đo chạy một lô tuần tự. Trung vị ba trung bình lô, thay thứ tự giữa các lượt. build_us là CPU tạo bảng chung, train_us là chuẩn bị và fit mỗi lịch sử kể cả tạo chỉ mục, us là CPU mỗi quyết định kể cả lọc và callback. Các cột wall dùng cùng đơn vị µs. Không tính import và chi phí sinh dữ liệu đánh giá. Kiểm tra bộ nhớ ở lượt riêng với tracemalloc, có thu gom rác trước khi dựng bảng và giữa các quyết định. extra_kib là đỉnh cấp phát Python tăng thêm trong lô, gồm dữ liệu fit và sổ vết. peak_bound_kib lấy tối đa giữa đỉnh dựng bảng và bảng còn cư trú cộng đỉnh tăng thêm. Không phải RSS. cpu_E lấy us cộng (build_us + train_us) / E. Ước tính giả định một lần dựng và một lần fit cho E yêu cầu cùng phân phối. Không giả định E lịch sử độc lập có thể dùng chung kết quả học.

assignments đếm gán đã tạo, checks đếm gán thử khi fit mỗi lịch sử, scanned là gán xét khi lọc mỗi yêu cầu hoặc số mục lấy ra từ chỉ mục, consistent là số khớp, input_rows là số dòng đưa vào bộ chọn trước khi solver xử lý nội bộ. Không cộng lẫn các lượt xem lại cùng gán. calibration là số phép đo mới dành cho hiệu chỉnh. source_rows tính riêng lượng lịch sử đã có mỗi nhóm, kể cả tải. scan so độ thuần trực tiếp và dừng khi gặp phép tách hoàn toàn, indexed lập chỉ mục cho hàng factual đầu. Bao gồm chi phí chỉ mục. Dữ liệu nhiễu có hai trường hợp hòa điểm bị phá khác do làm tròn ở A. Giữ vết gốc, đo thêm Ascan. Quyết định cuối của hai ca vẫn là từ chối.

## Tái lập

Dùng Python 3.14 và thư viện chuẩn, bắt đầu tại thư mục này. Chạy trong bản sao tạm, giữ nguyên mọi log gốc. So khớp tệp quyết định, không yêu cầu thời gian và byte cấp phát lặp lại. Bộ đo có thể mất hơn một phút.

```bash
set -eo pipefail
sha256sum --quiet -c plan.lock
sha256sum --quiet -c SHA256SUMS
( cd ../active30 && for f in SHA256SUMS dev.lock confirmation.lock native.lock; do sha256sum --quiet -c "$f"; done )
original="$PWD"
work=$(mktemp -d)
cp -R . "$work/audit31"
for name in active30 ident12 robust25 discover29; do ln -s "$original/../$name" "$work/$name"; done
cd "$work/audit31"
python3 -B forensic.py
python3 -B replay.py | diff - panel.txt
python3 -B blindspots.py | diff - blindspots.txt
python3 -B limits.py | diff - limits.txt
python3 -B attribution.py | diff - attribution.txt
python3 -B isolation.py | diff - isolation.txt
python3 -B scale.py | diff - scale.txt
python3 -B check31.py | diff - check.txt
for f in *.csv; do
    case "$f" in scale.csv|timing.csv) continue ;; esac
    cmp "$f" "$original/$f"
done
```
