# Biên bản thực nghiệm NT4

- Ngày: tối 09/12/2026, sau buổi NT3.
- Người thử: NT4. Không ghi nơi thử, nhóm tuổi hay nghề nghiệp để giữ ẩn danh.
- Bản đang chạy: giống buổi NT3 (commit `975e95d`, đã có lượt sửa L-106).
- Trước buổi: sinh viên thử trước, trang chạy được và trợ lý trả lời nhanh.

## Làm quen
1. Hay đặt đồ ăn online, nhưng chưa mua thực phẩm qua mạng.
2. Thấy mua online tiện, đỡ phải ra khỏi nhà.
3. Chưa từng hỏi chatbot khi mua hàng.

## Dùng thử
- Kết quả: Thành công.
- Thời gian: dưới 2 phút.
- Có phải chỉ không: Không.
- Dùng trợ lý: có, cả hai sản phẩm đều thêm qua trợ lý; mã đơn: 64434386.
- Người thử gõ và bấm (theo ảnh chụp khung chat):
  - "cho mua 2 phần đùi bò và 1 phần dưa hấu" -> trợ lý: "Bạn có muốn thêm
    **2x Đùi bò 150g** vào giỏ hàng không? Đơn giá 40.000 ₫, thành tiền
    **80.000 ₫**. Bạn còn hỏi thêm **1x Dưa hấu đỏ trái khoảng 3kg**. Mình thêm
    từng sản phẩm một: bạn xác nhận món này xong thì mình hiện nút để thêm món
    tiếp theo nhé." (đúng)
  - Bấm xác nhận ("Có, thêm giúp mình nhé.") -> khung chat: "Giỏ hàng của bạn đã
    có **2x Đùi bò 150g**. Bạn còn hỏi thêm **1x Dưa hấu đỏ trái khoảng 3kg**, bấm
    nút bên dưới để thêm tiếp nhé." (đúng)
  - Bấm nút thêm tiếp -> dưa hấu vào giỏ ngay, khung chat: "Giỏ hàng của bạn đã có
    **1x Dưa hấu đỏ trái khoảng 3kg**. Bạn có muốn **thanh toán** luôn không, hay
    tìm thêm món khác?" (đúng, trợ lý không hỏi lại)
  - "ok thanh toán", rồi NT4 qua trang thanh toán và đặt xong đơn.
- Chỗ dừng lâu hay lúng túng: không có.
- Trợ lý trả lời nhanh: NT4 không nhắc tới tốc độ, sinh viên quan sát thấy nhanh.

## Cảm nhận
- Nhận xét: trang thông tin giao hàng chỉ có một ô địa chỉ, NT4 thấy không hay lắm,
  vì các trang lớn thường tách địa chỉ ra từng cấp. (ghi lại theo ý, không nguyên
  văn) Sinh viên trả lời ngay trong buổi rằng đây là rủi ro chấp nhận, vì đồ án có
  quy mô nhỏ.
- Điểm: 7/10

## Lỗi phát hiện
- Không có lỗi. Lượt sửa L-106 chạy đúng lần thứ hai với người dùng thật.
- Ô địa chỉ gộp: không phải lỗi, ghi vào hạn chế (SRS §8 mục 12).
