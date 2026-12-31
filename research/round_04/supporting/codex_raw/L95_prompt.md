Bạn là người phản biện độc lập và là nhà phát triển phương pháp. Tuân theo mục 19 của RESEARCH_DIRECTIVE.md. Chỉ đọc, không sửa file, không gọi tác nhân khác, không API trả phí. Được chạy Python đọc (stdout).
YÊU CẦU GỐC: đánh giá lại kiến trúc sau EXEC-26; người dùng nghi thông tin phục hồi bị mất do kiến trúc chỉ phục hồi sau lỗi; so A thụ động, B tương tác sau lỗi, C nhận biết phục hồi khi thực thi; không mặc định C; oracle công bằng; giải thích vì sao đa số thắng; hoàn tất H2 với 120 mẫu; 13 mục đầu ra; nói thẳng nếu chưa có đóng góp.
KIỂM research/round_04/48_architecture_research_proposal.md cùng supporting/stratus/arch/ (tran.py/.txt, tran_rong.py/.txt, tran_e15.txt, tran_e23.txt, abc.py/.txt, dabo.py/.txt), supporting/claude_L94_doc_lap.md, supporting/codex_raw/L94_answer.md (lượt độc lập trước của Codex).
1. tran.py và tran_rong.py: hậu nghiệm có đúng không, có rò rỉ đáp án ngoài phần đã khai (biết họ luật) không? Lập luận "nút thắt là không gian giả thuyết, không phải mất thông tin" có vững không? Phản ví dụ mạnh nhất. Bảng 1.2 có quy nguyên nhân quá mức không?
2. abc.py: mô hình có thiên vị cho C, B hay A không; "chừa lại", "che thông tin", dq, bất khả đảo có đúng nghĩa không; T1–T6 đúng chưa; số trong mục 8.1 có khớp file không.
3. dabo.py và mục 8.2, 8.3: kết luận "đa số khai thác prior của bộ sinh" có được dữ liệu ủng hộ không.
4. Bảng mục 4: sai hoặc quá mức ở đâu (ghi rõ phần bạn chưa xác minh).
5. Khuyến nghị mục 13 có hợp lý không? Hai phép phân xử có bác bỏ được thật không? Lối 9.1 có phải chỉ là CEGIS/tổng hợp chương trình đổi tên không?
Trả lời tiếng Việt, ngắn. Mỗi lỗi: mức độ, bằng chứng, cách tái hiện, sửa tối thiểu. Được phép kết luận chưa thấy lỗi nếu có căn cứ.
