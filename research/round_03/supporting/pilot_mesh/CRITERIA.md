Ghi trước khi chạy (vòng 3, phương pháp 5: mesh trên memory agent).
- Đại lượng: W[i,j]=pi(m_{k+1}^j | m_k^i, c)/mean_l pi(m_{k+1}^j | m_k^l, c); ESS_i=(sum_j W)^2/sum_j W^2, tối đa G.
- LOẠI bản likelihood thuần nếu median ESS <= 1.2 với G=6 (mỗi rollout chỉ còn con của chính nó).
- Kiểm tra đúng: chấm lại token-by-token phải khớp logprob lúc sinh.
- Token ngoài top-20: báo cả cận trên (logprob thấp nhất trong top-20) và cận dưới (-20).
