# Tiêu chí ghi trước khi chạy (phương pháp: future-conditioned compression credit)
Đại lượng thật: A_t = V(m_t) - V(m_{t-1}), V(m)= trung bình p(y*|m_K) qua N continuation độc lập của chính policy.
Ước lượng so sánh, cùng các rollout, đều chuẩn hoá trong nhóm (câu hỏi, bước t) giữa G rollout:
 broadcast: p(y*|m_K) của rollout (outcome đã Rao-Blackwell; mạnh hơn R 0/1)
 myopic:    log p(y*|m_t) - log p(y*|m_{t-1})
 himpo:     log p(y*|c_t,m_t) - log p(y*|c_t,m_{t-1})   (Eq. 4 của HiMPO, bản rút gọn, KHÔNG có retrospective filter)
 fcc:       log p(y*|m_t, c_{t+1:K} gốc) - log p(y*|m_{t-1}, c_{t:K} gốc)
Chỉ số chính: Pearson giữa ước lượng và A_t sau khi trừ trung bình nhóm (câu hỏi, bước), bootstrap theo câu hỏi.
ĐẠT nếu r(fcc) - r(himpo) >= 0.10 và r(fcc) - r(broadcast) >= 0.10, cả hai CI95 loại 0. LOẠI nếu r(fcc) <= r(himpo).
Báo riêng bước cuối t=K (fcc và myopic trùng nhau về cấu trúc) và độ tin cậy split-half của A_t.
Hai thứ tự chuỗi: reverse (thành phố trước) và forward (công ty trước). Dữ liệu tổng hợp, một model; không suy ra lợi ích khi train.

# Sửa TRƯỚC khi chạy (sau khi đọc MGPO 2609.37930)
Thêm mgpo: sum_{j>=t} [log p(y*|m_t,c_j) - log p(y*|m_{t-1},c_j)] (Memory Gain chuyển sang bài chỉ có nhãn cuối; bản chuyển thể của tôi, không phải code gốc).
Đối thủ quyết định là mgpo, không phải himpo. ĐẠT chỉ khi, ở 3-hop (cần >=2 phần tương lai tại t=1), r(fcc)-r(mgpo) >= 0.10 với CI95 loại 0.
Đối chứng: 2-hop, nơi lý thuyết dự đoán hai cách xấp xỉ nhau. Nếu fcc cũng hơn nhiều ở 2-hop thì lời giải thích synergy SAI (lợi thế đến từ chỗ khác).
Nếu không đạt: loại hướng, không đổi chỉ số.
Giảm tải trước khi có số liệu: K=3 (thành phố / hôn nhân / người sáng lập), N=6, G=4, memory tối đa 3 fact, 16 câu mỗi điều kiện. V(m_0) là hằng số trong nhóm nên bỏ.
Hiệu chỉnh môi trường (chưa xem số liệu so ước lượng): qwen3.5:4b đọc 3-hop đủ tài liệu chỉ 0.39-0.47 nên đổi sang gemma3:4b (0.75 khi đảo thứ tự phần + gợi ý các hop). Thứ tự khi chấm: phần muộn trước, memory cuối (cho phép cache tiền tố lồng nhau). Mọi ước lượng dùng cùng khuôn prompt.
