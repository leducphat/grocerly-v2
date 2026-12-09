# Biên bản thực nghiệm NT1

- Ngày: tối 07/12/2026. Đơn đặt lúc 00:05 ngày 08/12/2026 theo giờ trên host.
- Người thử: NT1. Không ghi nơi thử, nhóm tuổi hay nghề nghiệp để giữ ẩn danh.
- Trước buổi: health ok; câu thử trợ lý trả lời nhanh.

## Làm quen
1. Mua thực phẩm ở Bách hóa Xanh, chỉ mua trực tiếp, chưa mua online.
2. Mua online thì chưa quen, vì từ trước tới giờ toàn đi chợ hoặc tới Bách hóa Xanh.
3. Chưa từng hỏi chatbot khi mua hàng.

## Dùng thử
- Kết quả: Thành công.
- Thời gian: dưới 3 phút.
- Có phải chỉ không: Không.
- Dùng trợ lý: có, cả hai sản phẩm đều thêm qua trợ lý; mã đơn: 00523894.
- Người thử gõ:
  - "cho tui 2 phần đùi bò và 1 phần dưa hấu nha" -> trợ lý: "Bạn có muốn thêm
    **2x Đùi bò 150g** vào giỏ hàng không? Đơn giá 40.000 ₫, thành tiền
    **80.000 ₫**." (sai một nửa: đúng đùi bò, bỏ mất dưa hấu mà không nói gì)
  - "cho thêm 1 phần dưa hấu nữa" -> trợ lý: "Bạn có muốn thêm **1x Dưa hấu đỏ
    trái khoảng 3kg** vào giỏ hàng không? Đơn giá 33.000 ₫, thành tiền
    **33.000 ₫**." (đúng)
- Chỗ dừng lâu hay lúng túng: sau câu đầu, NT1 lúng túng vì xin hai món mà trợ lý
  chỉ hỏi một món, phải tự gõ thêm câu thứ hai để xin dưa hấu.
- Đối chiếu đơn trên host (08/12/2026, tài khoản nt1, chỉ đọc): Đùi bò 150g x2,
  80.000 ₫; Dưa hấu đỏ trái khoảng 3kg x1, 33.000 ₫; tổng 113.000 ₫; Đang xử lý,
  chưa thanh toán. Trang của khách không hiện phương thức thanh toán; đọc database
  của host ngày 09/12/2026 (chỉ đọc) thấy đơn trả tiền khi nhận hàng.

## Cảm nhận
- Nhận xét: thấy cũng ổn, chỉ bị mỗi chỗ nhờ trợ lý thêm 2 món cùng lúc mà trợ lý
  đưa có 1 món. (ghi lại theo ý, không nguyên văn)
- Điểm: 7/10

## Lỗi phát hiện
- Xin hai sản phẩm trong một tin nhắn thì trợ lý chỉ đề nghị sản phẩm đầu, không
  nhắc sản phẩm sau -> `ISSUES.md` L-104.
