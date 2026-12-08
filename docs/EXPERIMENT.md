# Kế hoạch thực nghiệm người dùng

Thiết kế buổi thực nghiệm, viết xong trước buổi đầu tiên: đo cái gì, kịch bản và
mẫu biên bản. Lý do của từng lựa chọn ở D-065; số người theo D-017, việc gộp
phỏng vấn vào buổi thử theo D-013.

- **Lịch:** 07/12 - 13/12/2026 (Tuần 13): hai người tối 07/12, một hoặc hai người
  ngày 08/12. GVHD nhắn ngày 07/12/2026 cần bản báo cáo hoàn thiện cuối tuần này
  hoặc tuần sau, nên lịch cũ "xong trước 20/12" dồn lại. Bản đầu định chạy ở Tuần
  11 nhưng chưa tìm được người. Lỗi người thử gặp thì ghi vào `ISSUES.md` và sửa
  nếu kịp; không có vòng đo lại.
- **Hình thức:** gặp trực tiếp, người thử dùng laptop của sinh viên, thử trên bản
  đang chạy tại https://grocerly-v2-kltn.onrender.com. Bản kế hoạch đầu ghi
  https://grocerly-v2.onrender.com; host chuyển địa chỉ ngày 05/12/2026, trước
  buổi thử đầu tiên (D-072).
- **Rút gọn ngày 06/12/2026** (D-065): còn một tác vụ là nhờ trợ lý AI đặt hàng,
  3 câu hỏi làm quen thay cho 6 câu phỏng vấn, bỏ phiếu SUS 10 câu, thay bằng câu
  hỏi cảm nhận và một câu chấm điểm từ 1 tới 10. Buổi còn khoảng 15 phút.

## 1. Đo cái gì

Ngưỡng lấy từ bản cam kết (`COMMITMENT.md` §5.2, §5.3) và không đổi sau khi đo;
đo lệch xa thì ghi vào hạn chế.

| Chỉ số | Cách tính | Ngưỡng cam kết |
|---|---|---|
| Số người thử thuộc nhóm đối tượng | Đếm theo danh sách ẩn danh | ≥ 3, nhắm 5 |
| Người thử tự đặt xong đơn (KPI), cũng là tỉ lệ hoàn thành tác vụ | Số người làm thành công tác vụ / số người thử | ≥ 60% |
| Thời gian tìm hàng tới đặt hàng (KPI) | Trung vị thời gian của những người làm thành công | ≤ 5 phút |
| Điểm hài lòng | Trung bình câu chấm 1 - 10 cuối buổi | Không đặt ngưỡng |
| Bên liên quan được phỏng vấn | Số người có ghi chép phần làm quen | ≥ 1, nhắm 3 |

Mỗi người làm một tác vụ, nên tỉ lệ hoàn thành tác vụ của TC2.7 trùng KPI tự đặt
xong đơn: 3 người thì cần ít nhất 2 người làm được. Không có phiếu SUS, nên phần
đánh giá của người thử là nhận xét định tính được ghi chép, đúng điều kiện Mức 3
của TC2.7; câu chấm 1 - 10 chỉ là số liệu kèm theo, không phải thang đo chuẩn.

## 2. Người tham gia

- **Tiêu chí:** từ 18 tuổi; tự đi mua thực phẩm cho bản thân hoặc gia đình, ở chợ,
  siêu thị hay qua mạng đều được; chưa xem hay góp ý cho dự án. Không quá một nửa là
  bạn cùng lớp. Bản đầu đòi đã đặt mua thực phẩm qua mạng trong 3 tháng gần đây; nới
  ngày 08/12/2026 sau buổi NT1 (D-065).
- **Ẩn danh:** mã NT1, NT2... theo thứ tự buổi. Repo chỉ lưu mã; tên thật, nơi thử,
  nhóm tuổi và nghề nghiệp không đưa vào repo. Bản đầu định lưu nhóm tuổi và nghề
  nghiệp chung, sau buổi NT1 (07/12/2026) sinh viên bỏ cho chắc ẩn danh.
- **Đồng ý:** người thử nghe lời mở đầu ở mục 4 rồi mới bắt đầu. Không quay video,
  không ghi âm, dừng lúc nào cũng được.

## 3. Chuẩn bị

**Một lần, trước buổi đầu:**

- Tạo trên host một tài khoản khách cho mỗi người thử bằng trang Đăng ký, email dạng
  `nt1.grocerly@...`. Hồ sơ để trống. Trang thông tin giao hàng tự điền họ tên theo
  tên tài khoản và email, số điện thoại không bắt buộc, nên người thử chỉ phải gõ
  địa chỉ.
- Kiểm tồn kho đùi bò còn ít nhất 2 phần và dưa hấu ít nhất 1 trái cho mỗi người
  thử. Đơn Đang xử lý chưa trừ kho (D-032), nên buổi trước không làm hụt hàng của
  buổi sau.

**Trước mỗi buổi, khoảng 15 phút:**

1. Mở https://grocerly-v2-kltn.onrender.com/vi/ để đánh thức host (lần mở đầu có
   thể mất gần một phút), rồi mở `/api/v1/health/`, phải thấy `"status":"ok"`.
2. Gửi trợ lý một câu thử, ví dụ "có bán dưa hấu không". Trợ lý báo hết lượt hoặc
   quá tải thì dời buổi. Hai buổi cùng ngày cách nhau ít nhất một giờ, vì Gemini
   gói miễn phí giới hạn lượt theo phút và theo ngày.
3. Đăng nhập bằng tài khoản của người thử sắp tới; kiểm giỏ trống, tiếng Việt, cửa
   sổ chat đóng, trình duyệt phóng to 100%. Để màn hình ở trang chủ.

## 4. Trình tự một buổi (khoảng 15 phút)

**Mở đầu (1 phút).**

> "Mình làm khóa luận về một web bán thực phẩm có trợ lý AI, nhờ bạn dùng thử rồi cho
> mình biết cảm nhận. Mình chỉ ghi chép, không quay, không ghi tên bạn. Bạn dừng
> lúc nào cũng được."

**Làm quen (3 phút).** Hỏi như nói chuyện, ghi lại ý chính:

1. Bạn có hay mua thực phẩm online không, thường mua ở đâu?
2. Mua online có gì làm bạn thấy phiền không?
3. Bạn từng hỏi chatbot khi mua hàng chưa, thấy sao?

**Dùng thử (5 - 10 phút).** Đọc câu dưới:

> "Bạn thử nhờ trợ lý AI mua 2 phần đùi bò với 1 trái dưa hấu, rồi đặt hàng, chọn
> trả tiền khi nhận hàng nhé. Tới chỗ địa chỉ thì bạn ghi đại một địa chỉ nào đó,
> đừng ghi địa chỉ thật."

- **Bấm giờ** từ lúc đọc xong, màn hình ở trang chủ, tới lúc trang đặt hàng thành
  công hiện ra. **Tối đa** 10 phút.
- **Thành công:** đơn có đúng 2 đùi bò và 1 dưa hấu, trả tiền khi nhận hàng. Người
  thử cho hàng vào giỏ bằng nút thường, không qua trợ lý, thì vẫn tính đặt xong
  đơn nhưng ghi "không dùng trợ lý".
- **Thất bại:** quá 10 phút, người thử bỏ cuộc, sai sản phẩm hay số lượng, hoặc
  phải chỉ cách làm. Đã chỉ thì ghi chỉ gì, để người thử làm tiếp cho xong, nhưng
  thời gian không vào trung vị. Trợ lý báo hết lượt hay quá tải cũng tính thất bại
  và ghi nguyên nhân.
- Không chỉ chỗ bấm. Người thử hỏi thì đáp: "Bạn cứ làm theo cách bạn nghĩ là
  đúng."
- **Ghi:** người thử gõ gì cho trợ lý, trợ lý đáp đúng hay sai; chỗ người thử dừng
  lâu hay lúng túng; mã đơn.

**Cảm nhận (2 phút).**

1. "Bạn thấy sao, chỗ nào thích, chỗ nào khó chịu?" Ghi gần nguyên văn.
2. "Bạn chấm trang này mấy điểm, từ 1 tới 10?"

## 5. Mẫu biên bản

Mỗi buổi một file `docs/experiment/NTx.md`, điền theo ghi chép trên giấy ngay
trong ngày.

```markdown
# Biên bản thực nghiệm NTx

- Ngày, giờ: dd/mm/2026, hh:mm - hh:mm
- Người thử: NTx
- Trước buổi: health ok; câu thử trợ lý trả lời trong ... giây

## Làm quen
1. ...
2. ...
3. ...

## Dùng thử
- Kết quả: Thành công / Thất bại (lý do: ...)
- Thời gian: m:ss
- Có phải chỉ không: Không / Có: ...
- Dùng trợ lý: có / không; mã đơn: ...
- Người thử gõ: "..." -> trợ lý: "..." (đúng / sai)
- Chỗ dừng lâu hay lúng túng: ...

## Cảm nhận
- Nhận xét: "..."
- Điểm: .../10

## Lỗi phát hiện
- <mô tả> -> ISSUES.md L-..., hoặc "không phải lỗi, ghi vào hạn chế"
```

## 6. Sau mỗi buổi

1. Điền biên bản; đối chiếu mã đơn: đúng sản phẩm, số lượng, trả tiền khi nhận
   hàng.
2. Nhân viên chuyển đơn thử sang Đã hủy. Đơn hủy từ Đang xử lý không đụng tồn kho
   (D-032, D-033) và không vào doanh thu (`revenue_orders()`), nhưng số đơn và danh
   sách đơn mới trên trang thống kê vẫn có các đơn này.
3. Lỗi của hệ thống ghi vào `ISSUES.md` kèm mã người thử; chỗ khó dùng mà không
   phải lỗi thì ghi vào phần hạn chế của báo cáo.

Sau buổi cuối, lập `docs/experiment/README.md`: mỗi người thử một dòng (kết quả,
thời gian, có dùng trợ lý không, điểm 1 - 10), dòng cuối là các chỉ số ở mục 1 so
với ngưỡng. Từ bảng này viết chương 5 của báo cáo và báo cáo thực nghiệm nộp trên
portal.
