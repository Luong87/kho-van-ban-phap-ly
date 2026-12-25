# Kho văn bản pháp lý (lao động, BHXH, thuế TNCN)

Lưu bản gốc các văn bản pháp luật mà dự án Luong-bhxh-tncn-Claude căn cứ vào, để không mất khi trang nguồn đổi địa chỉ, và làm nền cho nghiên cứu, hỏi đáp tình huống, đánh giá rủi ro.

- `danh_muc.tsv`: mỗi tệp nguồn một dòng (số hiệu, ngày ban hành/hiệu lực, link gốc, SHA-256, trạng thái).
- `pdf/<ma>_<so-hieu>.pdf`: bản PDF gốc, chỉ lấy từ trang chính thức (chinhphu.vn, vbpl.vn, công báo).
- `ban_chu/<ma>.md`: bản chữ máy đọc được, chia theo Điều/Khoản; trang OCR được đánh dấu.
- Chỉ lưu văn bản chính thức, không lưu bài bình luận của trang thứ ba.
- Trạng thái: `can_tai` → `da_tai` (đã kiểm SHA-256) → `co_ban_chu` → `da_doi_chieu`.
- Văn bản có nhiều tệp dùng chung `so_hieu`. Thông tư 80/2021/TT-BTC gồm VB-035 và VB-042 đến VB-048 theo thứ tự số Công báo.
- Giữ mã và liên kết cũ của dòng `trung` (xem mã chính ở `ghi_chu`) và dòng `tham_chieu` (bảng tra cứu). Hai loại này không lưu PDF riêng và không tính vào số tệp cần tải.
- Không chứa dữ liệu cá nhân.
