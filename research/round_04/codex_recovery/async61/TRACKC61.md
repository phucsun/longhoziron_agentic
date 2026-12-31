# Track C (#0061): ánh xạ cơ chế Kubernetes sang (họ hàm F, log đầy đủ/thiếu, k_c)

Chỉ đọc tài liệu và hiểu biết về ngữ nghĩa Kubernetes, không chạy cluster. **Đây là phân tích định tính.** Chưa có số đo k_c trên trace thật; đó là điểm yếu nghiêm trọng còn lại.

| Cơ chế | Latch / level | F | Giá trị factual có trong log thường gặp? | Ai đọc (ràng buộc) | Đóng góp vào k_c |
|---|---|---|---|---|---|
| env từ ConfigMap/Secret (đọc lúc container khởi động) | latch copy, độ sâu 1 | copy ⊆ M ∩ L | **Thiếu**: pod spec chỉ ghi tham chiếu, không ghi giá trị đã giải; phải `exec env` mới thấy | tiến trình ứng dụng; hành vi (health, lỗi) được quan sát | +1 cho mỗi pod khởi động trong vòng δ quanh một lần cập nhật ConfigMap, nếu hành vi của pod đó được quan sát |
| ConfigMap gắn qua volume | level có trễ Λ (chu kỳ đồng bộ kubelet cộng cache TTL) | copy | Thiếu: nội dung file trong pod không được log | ứng dụng đọc lại theo chu kỳ | thời điểm đọc mơ hồ trong cửa sổ Λ+δ; thường ứng dụng là người đọc duy nhất, nên thành phần tách rời |
| ResourceQuota admission | latch so ngưỡng đọc level `status.used` | ngưỡng đơn điệu ⊆ M | Kết quả admit/reject có trong event (quan sát); usage tại lúc đọc thì không | nhiều lần admission đọc chung một level | **ghép**: k_c tăng theo số admission đồng thời trong cửa sổ trễ. Log đầy đủ thì thuộc T4 (P); log thiếu thì khó theo H nhưng chỉ có một bộ đếm |
| Scheduler (filter + score + topology spread) | latch nhiều đầu vào, đọc cache | filter đơn điệu; score argmax **không** đơn điệu, ⊄ M, ⊄ L | event Scheduled ghi kết quả; trạng thái cache thì không | các pod sau đọc phân bổ do pod trước tạo | có thể lớn khi có nhiều pod Pending; đây là ứng viên thuộc vùng khó cả khi log đầy đủ (Định lý D) |
| StatefulSet tạo pod theo thứ tự | AND readiness của pod trước | ⊆ M | readiness có trong status (gần đầy đủ) | chuỗi | nhỏ |
| Restart / probe | latch đọc lại mọi đầu vào | copy, ngưỡng | event restart có; giá trị đọc thì không | — | mỗi lần restart là một lượt đọc mới, nên thêm lựa chọn |

## Hệ quả cho phương pháp (giả thuyết, chưa kiểm)

1. **Phần lớn cơ chế cấu hình là copy hoặc ngưỡng đơn điệu.** Nếu log đầy đủ, chúng thuộc vùng dễ của Định lý D (M).
2. **Log Kubernetes thường thiếu chính các giá trị đã đọc**, ví dụ env đã giải hay usage tại lúc admission. Vì vậy chế độ thực tế là log thiếu, đúng phạm vi của H/E/S′.
3. **Cấu trúc ghép mạnh nhất là quota và scheduler**: nhiều người đọc chung một level. Env và volume thường là lá có một người đọc, nên k_c nhỏ.
4. **Kiểm chứng cần có (#0062 hoặc sau):** đếm, trên trace `.pilot50` / `.pilot53` hoặc audit log có sẵn, số lần đọc rơi vào cửa sổ δ quanh một lần ghi, có người đọc được quan sát. Đây là ước lượng k_c thực nghiệm. Hiện chưa làm vì các trace này không ghi thời điểm đọc hay giá trị đã giải; cần xác minh trường dữ liệu trước.

## Đo proxy trên trace có sẵn (`kc_proxy61.py`, kết quả ở `conf/kc_proxy.txt`)

**Dữ liệu.** Trace Jaeger DeathStarBench social-network trong `.pilot53/lab/trace_output/`. Các file là ảnh chụp tích lũy, nên chỉ dùng file cuối. Span không ghi giá trị (`response` = Unknown), tức log factual thiếu.

**Cách đo.** Một lần đọc store được tính là mơ hồ nếu nó bắt đầu trong khoảng [start của write, max(end, start + δ)] của một write cùng store. Ghép theo store, không theo khóa, nên đây là cận trên.

| δ | home-timeline redis | user-timeline redis | user-timeline mongo | post-storage mongo |
|---|---|---|---|---|
| 0 → 1 s | 0/24 | 0/29 | 0/29 | 0/53 |
| 10 s | 0/24 | 21/29 | 21/29 | 21/53 |

**Diễn giải.**
- Ở tải thấp của workload này, không có lần đọc nào mơ hồ ở thang trễ RPC. Khi đó k_c ≈ 0 và L1 (hoặc S′ với k_c = 0) áp dụng.
- Mơ hồ chỉ xuất hiện khi trễ ở thang giây, tức cache, TTL hay đồng bộ kubelet. Đó chính là thang của ConfigMap volume và ResourceQuota.

**Giới hạn.**
- Một workload, tải thấp, đọc rất ít (135 span đọc).
- Không có khóa, nên không biết hai thao tác có chạm cùng bản ghi hay không.
- Chưa có trace của các cơ chế cấu hình k8s.

**Kết luận về relevance.** *Chưa có bằng chứng workload thật nằm trong vùng khó.* Bằng chứng hiện có nghiêng về vùng dễ (k_c nhỏ). Kết luận này giới hạn tầm quan trọng thực tiễn của các kết quả khó và phải được nói rõ.
