# Biên bản thực nghiệm NT2

- Ngày: tối 08/12/2026. Đơn đặt lúc 00:42 ngày 09/12/2026 theo giờ trên host.
- Người thử: NT2. Không ghi nơi thử, nhóm tuổi hay nghề nghiệp để giữ ẩn danh.
- Bản đang chạy: đã có hai lượt sửa L-104 và L-105. Lượt sửa L-105 merge lúc 00:35
  ngày 09/12/2026 (PR #41), bảy phút trước khi đơn được đặt; khung chat trong ảnh
  chụp đúng là hành vi mới (nhắc dưa hấu, có nút thêm tiếp).

## Làm quen
1. Có mua online nhưng chỉ đặt đồ ăn, chưa mua thực phẩm qua mạng.
2. Thấy mua online tiện, không nêu điều gì phiền.
3. Chưa từng hỏi chatbot khi mua hàng.

## Dùng thử
- Kết quả: Thành công.
- Thời gian: dưới 2 phút.
- Có phải chỉ không: Không.
- Dùng trợ lý: có, cả hai sản phẩm đều thêm qua trợ lý; mã đơn: 86886689.
- Người thử gõ và bấm (theo ảnh chụp khung chat):
  - "tôi muốn mua 2 phần đùi bò và 1 dưa hấu" -> trợ lý: "Bạn có muốn thêm
    **2x Đùi bò 150g** vào giỏ hàng không? Đơn giá 40.000 ₫, thành tiền
    **80.000 ₫**. Bạn còn hỏi thêm **1x Dưa hấu đỏ trái khoảng 3kg**. Mình thêm
    từng sản phẩm một: bạn xác nhận món này xong thì nhắn mình để thêm món tiếp
    theo nhé." (đúng, nhắc cả món thứ hai)
  - Bấm xác nhận ("Có, thêm giúp mình nhé.") -> khung chat: "Giỏ hàng của bạn đã
    có **2x Đùi bò 150g**. Bạn còn hỏi thêm **1x Dưa hấu đỏ trái khoảng 3kg**, bấm
    nút bên dưới để thêm tiếp nhé." (đúng)
  - Bấm nút thêm tiếp, khung chat gửi "Thêm 1x Dưa hấu đỏ trái khoảng 3kg vào giỏ
    giúp mình" -> trợ lý: "Bạn có muốn thêm **1x Dưa hấu đỏ trái khoảng 3kg** vào
    giỏ hàng không? Đơn giá 33.000 ₫, thành tiền **33.000 ₫**." (đúng, nhưng hỏi
    xác nhận thêm một lần)
  - Bấm xác nhận -> khung chat: "Giỏ hàng của bạn đã có **1x Dưa hấu đỏ trái
    khoảng 3kg**. Bạn có muốn **thanh toán** luôn không, hay tìm thêm món khác?"
  - "thanh toán đi" -> trợ lý: "Bạn có thể xem lại giỏ hàng và hoàn tất đơn hàng
    ở trang thanh toán."
- Chỗ dừng lâu hay lúng túng: NT2 tưởng bấm nút thêm tiếp là dưa hấu vào giỏ luôn,
  nhưng trợ lý lại hỏi xác nhận dưa hấu thêm một lần; NT2 thấy như vậy cồng kềnh.
  Hai câu trả lời đầu của trợ lý lâu.
- Đối chiếu đơn trên host (09/12/2026, tài khoản nt2, chỉ đọc): Đùi bò 150g x2,
  80.000 ₫; Dưa hấu đỏ trái khoảng 3kg x1, 33.000 ₫; tổng 113.000 ₫; Đang xử lý,
  chưa thanh toán. Phương thức trả tiền khi nhận hàng kiểm trên trang nhân viên
  lúc hủy đơn, như NT1.

## Cảm nhận
- Nhận xét: thêm hai món phải xác nhận hai lần cho món thứ hai, bấm nút thêm tiếp
  rồi còn phải bấm xác nhận nữa nên cồng kềnh; hai câu trả lời đầu của trợ lý hơi
  lâu. (ghi lại theo ý, không nguyên văn)
- Điểm: 7/10

## Lỗi phát hiện
- Trợ lý đề nghị đủ hai món, đơn đúng. Bước hỏi xác nhận lần nữa sau nút thêm tiếp
  đúng với đặc tả lúc đó (nút gửi tin nhắn như khách tự gõ), nhưng NT2 thấy thừa ->
  `ISSUES.md` L-106, đã sửa ngày 09/12/2026: bấm nút thêm tiếp là sản phẩm vào giỏ
  luôn.
- Trợ lý trả lời chậm ở hai lượt đầu: không phải lỗi, ghi vào hạn chế.
