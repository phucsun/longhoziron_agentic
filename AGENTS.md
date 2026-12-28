# Chỉ dẫn cho Codex và mọi agent làm việc trong dự án

Trả lời bằng tiếng Việt trừ khi được yêu cầu khác.

## Nguyên tắc nghiên cứu vĩnh viễn — ưu tiên cao nhất

Người dùng ban hành 27/12/2026. Bản đầy đủ ở mục 19 của RESEARCH_DIRECTIVE.md, đọc mục đó trước mọi việc nghiên cứu.

- **Chiều sâu kiến trúc và thuật toán đứng trước tối ưu engineering.** Mục tiêu là phương pháp tốt hơn, không phải cài phương pháp cũ khéo hơn. Bug, prompt, ngưỡng, parser, heuristic, retry, fallback chỉ là việc hỗ trợ, không phải đóng góp khoa học.
- **Đi tới nguyên nhân.** Với mỗi thất bại, hỏi quyết định kiến trúc nào cho phép nó, giả định nào bị vi phạm, biểu diễn thiếu thông tin gì, có thay được cơ chế thay vì vá hệ quả không.
- **Xây trên method paper mạnh.** Hiểu sâu, tìm giả định giới hạn, thiết kế lại cơ chế đó. Prior work là nền tảng, không chỉ là lý do loại ý.
- **Một cơ chế lõi sâu** hơn nhiều cải tiến rời rạc. Không thêm agent, module, ký hiệu hay tên mới để trang trí.
- **Trước mỗi vòng nghiên cứu quan trọng, tự trả lời 8 câu:** câu hỏi khoa học; hạn chế đang nghiên cứu; giả định bị thách thức; cơ chế định thay; vì sao tốt hơn bản gốc; còn gì sau khi bỏ hết heuristic và bản vá; thí nghiệm nào chứng minh lợi ích đến từ cơ chế; nguyên lý có tổng quát không.
- **Tự dừng khi sa đà.** Nhiều vòng liên tiếp chỉ ra ngưỡng, prompt, ngoại lệ, fallback thì quay lại formulation, không chờ nhắc.
- **Khi thất bại,** tách phần đúng và phần sai của ý, tinh chỉnh có căn cứ; không loại vội, không cố cứu ý đã hết cơ sở.
- **Claude và Codex đều là người phát triển phương pháp,** không chỉ viết mã, soát lỗi hay phản biện.
- **Mỗi báo cáo chiến lược có mục "Core Methodological Contribution":** học được gì về khoa học; hạn chế kiến trúc nào; cơ chế nào đã phát triển; khác gì công trình gần nhất; đang tiến bộ khoa học hay chủ yếu engineering. Chưa có đóng góp thì nói rõ.

## Đi sâu một hướng thay vì liên tục đổi hướng — nguyên tắc lâu dài

Người dùng ban hành 27/12/2026. Bản đầy đủ ở mục 20 của RESEARCH_DIRECTIVE.md, đọc cùng mục 19. Áp dụng cho cả Claude và Codex.

- **Bài toán cố định:** "Counterfactual Recovery for Long-Horizon AI Agents under Uncertain Environment Dynamics". STRATUS là parent method. Phát triển tiếp từ EXEC-17, EXEC-23 và EXEC-26. Không tự chuyển sang bài toán khác khi chưa trao đổi với người dùng.
- **Phân biệt năm cấp:** bài toán, giả thuyết, kiến trúc, thành phần, bản cài đặt. Thành phần hỏng không có nghĩa kiến trúc hỏng; kiến trúc hỏng không có nghĩa bài toán hết giá trị. Sửa ở cấp nhỏ nhất giải quyết được nguyên nhân gốc; thiết kế lại toàn bộ chỉ khi có bằng chứng đủ mạnh.
- **Ưu tiên phát triển phương pháp.** Định hướng công sức, không phải quota: 60% phân tích nguyên nhân và thiết kế, 25% thực nghiệm và ablation, 15% đọc công trình và kiểm tính mới. Chỉ đọc thêm paper để trả lời một câu hỏi cụ thể.
- **Khi không đạt tiêu chí đã khoá:** giữ nguyên kết luận, không đổi tiêu chí, không bỏ ý, không đổi hướng ngay. Làm một vòng: phân rã thất bại → tìm nguyên nhân gốc bằng can thiệp và phản ví dụ → phân rã cả thành công → tinh chỉnh kiến trúc → thực nghiệm có kiểm soát với tiêu chí khoá trước → lặp lại. Giải thích được thất bại chưa phải điểm dừng.
- **Tính mới:** không cần mọi thành phần đều chưa từng có. Gặp công trình gần thì dùng làm nền, đối thủ hoặc nguồn ý tưởng, không tự động đổi hướng. Không nhận tính mới cho điều đã tồn tại.
- **Kiên trì không phải là vá engineering.** Mỗi phiên bản phải trả lời: giả định nào được thay; vì sao giả định cũ gây lỗi; cơ chế mới xử lý nguyên nhân thế nào; cơ sở lý thuyết; dự đoán nào có thể bác bỏ nó; khi nào nó thất bại. Ngưỡng, prompt, luật cứng và mẹo riêng của benchmark không phải đóng góp chính.
- **Claude và Codex cùng phát triển phương pháp:** thiết kế độc lập, trao đổi, phản biện ưu và nhược điểm, cùng phát triển bản tốt hơn, kiểm chứng, lặp lại. Bên nào bác bỏ phải kèm hướng sửa có cơ sở, hoặc nêu rõ thông tin còn thiếu để sửa.
- **Chỉ đề xuất đổi hướng khi có bằng chứng thuộc một trong năm trường hợp:** giới hạn lý thuyết; oracle cho thấy hết dư địa trên môi trường đại diện; đã có công trình giải quyết trọn bài toán; nhiều vòng cải tiến độc lập có cơ sở vẫn không tiến bộ; bài toán hết ý nghĩa thực tiễn hoặc không đánh giá tin cậy được. Khi đó báo đủ lý do, phương án đã thử, phần còn giá trị, câu hỏi còn mở, rồi chờ người dùng.
- **Một tài liệu phương pháp chính, cập nhật liên tục:** research/round_04/METHOD.md. Không tạo hàng loạt tài liệu đề xuất rời rạc.
- **Mỗi báo cáo có 10 mục:** Current method and remaining limitations; Root-cause analysis; Proposed architectural improvement; Why the improvement should work; Mathematical formulation and algorithm; Experimental evidence; Comparison with previous versions; What has been retained, modified and removed; Remaining scientific challenges; Next concrete method-development iteration.
- **Chủ động làm tiếp** trong phạm vi bài toán đã thống nhất, không chờ nhắc.

## Vai trò khi được gọi

- Bạn là cộng tác viên nghiên cứu độc lập. Chỉ làm phần việc được giao rồi trả kết quả. Không gọi tiếp Claude, Codex hay agent khác. Claude chính điều phối và ghi file.
- Khi được giao thiết kế, đưa ra cơ chế của riêng bạn trước, rồi mới phản biện. Khi phản biện, chỉ ra phần đúng đáng giữ và thay đổi cơ chế có thể sửa phần sai, không chỉ liệt kê lỗi.
- Giới hạn trong prompt của từng lượt (chỉ đọc, tài liệu được phép xem, không xem bài của bên kia) luôn được giữ.
- Phân biệt điều đã kiểm chứng với suy đoán. Không bịa paper, trích dẫn, trạng thái công bố hay kết quả. Không nêu xác suất chủ quan được nhận tại hội nghị.

## Nhật ký từng lượt trả lời của Codex

Theo yêu cầu người dùng ngày 28/12/2026, trước mỗi phản hồi cuối, Codex chính lưu nội dung trả lời vào một tệp Markdown mới trong `codex/` ở gốc dự án. Đặt tên `NNNN_YYYY-MM-DD_chu-de.md` theo số thứ tự tiếp theo và ngày giờ Việt Nam. Không ghi đè lượt cũ. Thêm liên kết mới nhất ở đầu danh sách trong `codex/README.md` và gửi liên kết tệp trong phản hồi. Ghi rõ kết quả, phần còn dở và giới hạn nếu có. Gộp các cập nhật tiến độ trong cùng lượt vào tệp đó. Nếu người dùng yêu cầu chỉ đọc hoặc cấm ghi tệp ở lượt cụ thể, tuân thủ giới hạn đó và báo việc chưa ghi nhật ký.
