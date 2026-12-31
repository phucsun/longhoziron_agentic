# Phản biện bản tích hợp F1–F4

**Kết luận:** EXEC-17 đạt cả bốn tiêu chí đã khóa, nhưng chưa đủ cơ sở gọi kết quả của F4 là chứng nhận có bảo đảm. Lỗ hổng nghiêm trọng nhất nằm ở cách hình thành tập giả thuyết trước khi thực thi phản thực.

## 1. Nghiêm trọng nhất — F2 loại mất cơ chế thật ngay khi học

**Đã chạy.** `f2exec.py:73–76,96–101`.

Xét chương trình dự đoán \(P_\theta=[x\ge\theta]\). Luật thật dùng \(\theta=1\), có ngoại lệ \(z\ge1\) thì ghi 0.

| x | z | Nhật ký | Luật thật |
|---|---|---|---|
| 1 | 1 | 0 | 0 |
| 2 | 0 | 1 | 1 |
| 1 | 0 | Phản thực | 1 |

Chạy `learn2` trên hai hàng đầu rồi `outs` trên hàng cuối, nhận được:

```text
box={0:(1,2)}, X={}, ref=0
prediction=0
```

Luật thật thuộc đúng lớp F2, có nhân chứng ngoại lệ, nhưng bị loại vì một ngưỡng khác giải thích được nhật ký. Ngay cả khi có sai lệch, lựa chọn `min(mis)` vẫn loại các giải thích cần nhiều ngoại lệ kích hoạt hơn.

**Sửa cơ chế:** học đồng thời ngưỡng, điều kiện, nội dung và biến kích hoạt ngoại lệ tại từng quan sát. Giữ mọi tổ hợp thỏa nhật ký, kể cả khi tồn tại nghiệm không ngoại lệ. Occam chỉ dùng để xếp hạng. Nếu quá ngân sách, trả xấp xỉ bao ngoài hoặc TOP.

Đây là phản ví dụ mạnh hơn ngoại lệ chưa từng xuất hiện trong `doc15.txt`. Nó bác bỏ tính đầy đủ ngay trong lớp có nhân chứng.

## 2. Nghiêm trọng — phép chép quan sát chưa bảo toàn tính đúng

**Đã chạy.** `f2exec.py:6–31`, `f3exec.py:22–29`, `f4exec.py:14–18`.

Tái hiện bằng `query4`, chế độ `khong`:

```text
s0.item.A = {status:"off", y:0}
agent ghi status="on"
w(input={i:"A"}) ghi y=int(status=="on")
skip={agent}
```

Kết quả thực thi là `{status:"off",y:1}`. Đúng phải là `y:0`. `units` bỏ trường chuỗi của dòng, nên `base` vẫn bằng nhau và chép sai. Luật này tất định, cục bộ, có dấu chân đã thấy.

**Các lỗi bổ sung qua đọc mã:**

| Vị trí | Nguy cơ và sửa tối thiểu |
|---|---|
| `f2exec:6–14` | Chỉ giữ một dòng mỗi bảng, sâu tối đa hai, bỏ `ord/po`. Cần biểu diễn tập đọc theo đầy đủ bảng, khóa, trường, giá trị và sự tồn tại. |
| `f4exec:14–23` | Chép trước khi kiểm TOP. TOP dạng chuỗi có thể biến mất khỏi `base`. Kiểm bất định của tập đọc trước phép chép. |
| `f4exec:62–67` | Dấu chân chỉ lấy mẫu từng thấy, dùng `s0` thay vì trạng thái trước sự kiện. Nhánh tạo dòng chưa thấy có thể bị chứng nhận vắng mặt sai. Cần bao ngoài miền địa chỉ ghi, kể cả dòng có thể sinh. |
| `f2exec:21`, `f4exec:35–40` | Ghép theo hậu tố rồi đặt ghi chép trước ghi phân kỳ. Cần phân hoạch ghi duy nhất, đọc cùng snapshot và ghi rời nhau hoặc bảo toàn thứ tự xung đột. |
| `f4exec:48–54` | Gộp bất đồng thành TOP và đặt lại hộp là nới lỏng hợp lý nếu miền dòng cố định. Dòng có thể vắng cần biến tồn tại riêng, nếu không lần duyệt sau có thể sinh ghi giả. |

**Điểm đúng cần giữ:** đơn vị phân kỳ không còn ghi sẽ giữ giá trị trước sự kiện trong trạng thái phản thực. `put` không áp lại ghi thật, nên trường hợp này đúng nếu mô hình bao phủ hành vi thật. Đơn vị chưa giải cần TOP trên toàn bộ tập có thể ghi.

Chưa xác minh các phản ví dụ tổng quát trên có xảy ra trong EXEC-17. Bộ sinh `exec15.rules` hạn chế đáng kể các trường hợp này.

## 3. Đánh giá và rò rỉ

**Đã kiểm tra mã và tính lại bootstrap.**

- `rt` không đi vào `query4`. Tuy nhiên `f4exec:69–74` dùng khóa từ `rt` để lập `K` và `ce`. Đây là phụ thuộc nhãn trong miền đánh giá, ảnh hưởng `cert`, `sai`, `het`. Nên tách bộ chấm và miền địa chỉ triển khai.
- `can` đúng theo định nghĩa khoảng cách ô giữa `st` và replay bỏ agent, kể cả ô vắng, nếu ký hiệu `∅` được dành riêng.
- `mot` dùng cùng phép chép và bác bên ghi, nhưng `point+occam` chưa được kiểm tra tái tạo nhật ký trong F4. Một điểm lấy từ hộp bao có thể bất khả thi. Cần đối chứng một nghiệm thực sự thỏa toàn bộ nhật ký.
- `khong` hợp lý để đo lợi ích thêm mô hình. Chưa đủ để chứng minh lợi ích riêng của F2. Cần thêm F1 cùng cơ chế chép và TOP.

| Tiêu chí | Xác nhận |
|---|---|
| M1 | Đạt, 0/1540 sửa sai |
| M2 | Đạt, +44,6 điểm, CI hiệu **[28,6;62,0]** |
| M3 | Đạt, 3,21% so với 1,44% |
| M4 | Đạt, 0/30860 ô sai |

`mien` vẫn chứng nhận sai một ô. `tap` sai 5/69 ca chứng nhận trọn. Không nên suy rộng M1 thành tính đúng tuyệt đối.

## Core Methodological Contribution

[RETRO, OSDI 2010](https://www.usenix.org/legacy/event/osdi10/tech/full_papers/Kim.pdf) đã có tái thực thi chọn lọc theo phụ thuộc. [Lally và cộng sự](https://arxiv.org/abs/2610.20210) nghiên cứu phản thực dưới bất định thống kê và nhân quả trong MDP.

Chép phần bất biến và lan TOP tự thân chưa tạo đóng góp thuật toán đủ khác biệt. Phần đáng phát triển là **nhận dạng từng phần của chương trình bên ghi không quan sát được, dưới can thiệp làm mất bằng chứng phân biệt các chương trình**. Hiện F2 chưa duy trì đúng tập chương trình đó. Chưa xác minh toàn diện novelty với CPR và VarFix.

## 4. Định lý và thí nghiệm quyết định

**Định lý đề xuất:** với lớp chương trình hữu hạn, tất định, tập đọc đầy đủ và ghi độc lập, nếu mọi lựa chọn đầu ra cục bộ tương thích nhật ký đều có thể ghép thành một chương trình chung tương thích, thì thực thi phân kỳ theo tập cục bộ cho đúng tập trạng thái phản thực. Khi bỏ điều kiện ghép, phép thực thi chỉ bảo đảm bao ngoài. Chứng minh bằng quy nạp và dựng chương trình nhân chứng cho từng đường chạy. Điều kiện ghép đặc biệt quan trọng khi nhiều sự kiện chia sẻ ngưỡng.

**Thí nghiệm bác bỏ rẻ nhất:** vét cạn miền nhỏ \(x,z,\theta\), giữ nguyên chương trình đầu vào, so F2 với tập nghiệm chính xác bằng liệt kê. Tách ba nhóm ngoại lệ chưa thấy, đã thấy nhưng bị ngưỡng giải thích thay, và bắt buộc phải mở. Đo tỷ lệ loại luật thật, chứng nhận sai và độ phủ.

Ưu tiên thí nghiệm này trước vòng sinh chương trình mới. Nó phân biệt trực tiếp thiếu thông tin không thể khắc phục với mất thông tin do thuật toán học.