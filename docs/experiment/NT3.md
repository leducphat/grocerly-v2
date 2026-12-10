# Biên bản thực nghiệm NT3

- Ngày: tối 09/12/2026. Đơn đặt lúc 21:54 theo giờ trên host.
- Người thử: NT3. Không ghi nơi thử, nhóm tuổi hay nghề nghiệp để giữ ẩn danh.
- Bản đang chạy: commit `975e95d`, đã có lượt sửa L-106 (PR #42). NT3 là người
  thử đầu tiên dùng nút "Thêm tiếp" kiểu mới trên host.

## Làm quen
1. Hay đặt đồ ăn online qua app, nhưng chưa mua thực phẩm qua mạng.
2. Mua online tiện hơn mua trực tiếp, NT3 coi đó là điều hiển nhiên, không nêu
   điều gì phiền.
3. Chưa từng hỏi chatbot khi mua hàng.

## Dùng thử
- Kết quả: Thành công.
- Thời gian: dưới 2 phút.
- Có phải chỉ không: Không.
- Dùng trợ lý: có, cả hai sản phẩm đều thêm qua trợ lý; mã đơn: 95273952.
- Người thử gõ và bấm (theo ảnh chụp khung chat):
  - "cho tôi 2 phần đùi bò và 1 trái dưa hấu" -> trợ lý: "Bạn có muốn thêm
    **2x Đùi bò 150g** vào giỏ hàng không? Đơn giá 40.000 ₫, thành tiền
    **80.000 ₫**. Bạn còn hỏi thêm **1x Dưa hấu đỏ trái khoảng 3kg**. Mình thêm
    từng sản phẩm một: bạn xác nhận món này xong thì mình hiện nút để thêm món
    tiếp theo nhé." (đúng)
  - Bấm xác nhận -> khung chat: "Giỏ hàng của bạn đã có **2x Đùi bò 150g**. Bạn
    còn hỏi thêm **1x Dưa hấu đỏ trái khoảng 3kg**, bấm nút bên dưới để thêm tiếp
    nhé." (đúng)
  - Bấm nút thêm tiếp -> dưa hấu vào giỏ ngay, khung chat: "Giỏ hàng của bạn đã có
    **1x Dưa hấu đỏ trái khoảng 3kg**. Bạn có muốn **thanh toán** luôn không, hay
    tìm thêm món khác?" (đúng, trợ lý không hỏi lại)
  - "thanh toán" -> trợ lý: "Bạn có thể xem lại giỏ hàng và hoàn tất đơn hàng ở
    trang thanh toán."
- Chỗ dừng lâu hay lúng túng: không có.
- Trợ lý trả lời nhanh. Log của host không ghi model nào lỗi trong buổi này, và
  lúc bấm nút thêm tiếp khung chat không gọi tới trợ lý (log chỉ có một lần thêm
  vào giỏ, không có tin nhắn chat).
- Đối chiếu đơn trong database của host (09/12/2026, chỉ đọc): tài khoản nt3; Đùi
  bò 150g x2, 80.000 ₫; Dưa hấu đỏ trái khoảng 3kg x1, 33.000 ₫; tổng 113.000 ₫;
  trả tiền khi nhận hàng; Đang xử lý, chưa thanh toán.

## Cảm nhận
- Nhận xét: thấy trang web ổn. (ghi lại theo ý, không nguyên văn)
- Điểm: 8/10

## Lỗi phát hiện
- Không có. Lượt sửa L-106 chạy đúng với người dùng thật: bấm nút thêm tiếp là sản
  phẩm thứ hai vào giỏ, không phải xác nhận lần nữa.
