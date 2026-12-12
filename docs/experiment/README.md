# Kết quả thực nghiệm người dùng

Tổng hợp năm buổi thử theo kế hoạch ở [`EXPERIMENT.md`](../EXPERIMENT.md), từ
07/12 tới 10/12/2026, trên bản đang chạy tại https://grocerly-v2-kltn.onrender.com.
Mỗi người làm một tác vụ: nhờ trợ lý AI mua 2 phần đùi bò và 1 trái dưa hấu, rồi
đặt hàng trả tiền khi nhận. Biên bản từng buổi: [NT1](NT1.md), [NT2](NT2.md),
[NT3](NT3.md), [NT4](NT4.md), [NT5](NT5.md).

| Người thử | Ngày | Kết quả | Thời gian | Phải chỉ | Dùng trợ lý | Điểm 1 - 10 | Mã đơn |
|---|---|---|---|---|---|---|---|
| NT1 | 07/12/2026 | Thành công | dưới 3 phút | Không | Có | 7 | 00523894 |
| NT2 | 08/12/2026 | Thành công | dưới 2 phút | Không | Có | 7 | 86886689 |
| NT3 | 09/12/2026 | Thành công | dưới 2 phút | Không | Có | 8 | 95273952 |
| NT4 | 09/12/2026 | Thành công | dưới 2 phút | Không | Có | 7 | 64434386 |
| NT5 | 10/12/2026 | Thành công | dưới 3 phút | Không | Có | 8 | 09557208 |

Ba đơn đầu đã đối chiếu trong database của host ngày 09/12/2026: đúng 2 đùi bò và 1
dưa hấu, 113.000 ₫, trả tiền khi nhận hàng. Buổi NT4 ghi theo ghi chép của sinh viên
và ảnh chụp khung chat. Đơn của NT5 đối chiếu trong database ngày 10/12/2026, cũng
đúng 2 đùi bò, 1 dưa hấu, 113.000 ₫, trả tiền khi nhận hàng.

## So với ngưỡng cam kết

| Chỉ số | Đo được | Ngưỡng | Đạt |
|---|---|---|---|
| Số người thử thuộc nhóm đối tượng | 5 | ≥ 3, nhắm 5 | Đạt |
| Người thử tự đặt xong đơn (KPI) | 5/5 = 100% | ≥ 60% | Đạt |
| Thời gian tìm hàng tới đặt hàng, trung vị (KPI) | dưới 2 phút | ≤ 5 phút | Đạt |
| Điểm hài lòng, trung bình | 7,4/10 | Không đặt ngưỡng | - |
| Bên liên quan được phỏng vấn | 5 | ≥ 1, nhắm 3 | Đạt |

Thời gian ghi theo ước lượng của sinh viên lúc thử ("dưới 2 phút"), không bấm giây.
Cả năm người đều chưa từng hỏi chatbot khi mua hàng. NT1 đến NT4 chưa từng mua thực
phẩm qua mạng; NT5 thỉnh thoảng đặt ở Bách Hóa Xanh nhưng phần lớn vẫn đi chợ cho rẻ.
NT1 chỉ mua trực tiếp; NT2 tới NT5 hay đặt đồ ăn qua app.

## Lỗi và hạn chế tìm ra

Hai buổi đầu tìm ra lỗi của trợ lý, cộng một lỗi sinh viên thấy khi thử lại bản sửa
trên host; cả ba sửa xong trước buổi kế tiếp:

- NT1: xin hai món trong một tin nhắn thì trợ lý bỏ mất món thứ hai (L-104). Khi thử
  lại bản sửa trên host, sinh viên thấy khung chat không nhắc món còn lại sau khi
  bấm xác nhận (L-105).
- NT2: nút "Thêm tiếp" bắt khách xác nhận món thứ hai thêm một lần (L-106). NT3 dùng
  bản sửa và không gặp lại, NT4 và NT5 cũng vậy.
- NT2 thấy trợ lý trả lời chậm ở câu đầu: không phải lỗi, ghi vào hạn chế (SRS §8
  mục 11).
- NT4 không gặp lỗi, nhưng thấy trang thông tin giao hàng chỉ có một ô địa chỉ là
  chưa hay: ghi vào hạn chế (SRS §8 mục 12).
- NT5 không gặp lỗi và không chê chỗ nào.
