# SDD — Grocerly

*Đặc tả thiết kế phần mềm (Software Design Document)*

**Đề tài:** Xây dựng website bán thực phẩm tích hợp trợ lý AI tự động đặt hàng
**Sinh viên:** Lê Đức Phát — 21139083 · **GVHD:** Hoàng Văn Dũng
**Đơn vị:** Trường ĐH Công nghệ Kỹ thuật TP.HCM — Khoa CNTT — Bộ môn Công nghệ Phần mềm

| | |
|---|---|
| Trạng thái | **Tài liệu sống** — mở cho chỉnh sửa |
| Nguồn gốc | Tách từ [`SRS.md`](SRS.md) Mục 7–9 ngày 11/09/2026 (P-07, D-011); nội dung gốc chuyển thể từ báo cáo TLCN `CLC_CNPM_1_LEDUCPHAT.pdf` |
| Cập nhật | 05/11/2026 |

> **Phạm vi của tài liệu này.** SDD trả lời câu hỏi *hệ thống được xây như thế
> nào*: mô hình dữ liệu, giao diện, công nghệ và thiết kế các thành phần. Còn *hệ
> thống phải làm gì* (tác nhân, yêu cầu chức năng/phi chức năng, use case) nằm ở
> [`SRS.md`](SRS.md).
>
> Cũng như SRS, file này phải **đúng như hiện trạng mã nguồn**, không phải như báo
> cáo cũ đã viết. Phát hiện chỗ nào lệch thì sửa thẳng file này và ghi lại lần sửa
> trong [`PLAN.md`](PLAN.md) §6 kèm lý do.
>
> File này chỉ có phần chữ. Sơ đồ thiết kế (lớp, tuần tự, trạng thái đơn, triển
> khai) vẽ trong báo cáo KLTN; bản nháp Mermaid để ở `docs/diagrams/`, không đưa
> vào Git (D-046).

---

## 1. Mô hình dữ liệu

14 bảng ở mức vật lý. Tên bảng theo Django app label.

| # | Bảng | Vai trò |
|---|---|---|
| 1 | `core_category` | Danh mục ngành hàng — có soft delete |
| 2 | `core_tag` | Thẻ phân loại (django-taggit) |
| 3 | `core_vendor` | Gian hàng / nhà cung cấp — có soft delete |
| 4 | `core_product` | Sản phẩm — có soft delete, trạng thái duyệt, tồn kho, HSD |
| 5 | `core_productimage` | Ảnh phụ của sản phẩm |
| 6 | `core_cartorder` | Đơn hàng: thông tin nhận hàng, thanh toán, vận chuyển |
| 7 | `core_cartorderitem` | Dòng chi tiết của đơn hàng: khóa ngoại `product` tới sản phẩm (`SET_NULL`), cột `item` giữ tên lúc mua (D-045) |
| 8 | `core_productreview` | Đánh giá + rating 1–5 |
| 9 | `core_wishlist` | Danh sách yêu thích |
| 10 | `core_address` | Địa chỉ giao hàng của người dùng |
| 11 | `core_coupon` | Mã giảm giá — có soft delete |
| 12 | `userauths_user` | Người dùng tùy biến — đăng nhập bằng email |
| 13 | `userauths_profile` | Hồ sơ mở rộng 1–1 với user |
| 14 | `userauths_contactus` | Tin nhắn liên hệ gửi ban quản trị |

### 1.1 Quy ước dữ liệu

- **Định danh công khai:** `Category.c_id`, `Vendor.v_id`, `Product.p_id`,
  `CartOrder.oid` là ShortUUID, dùng trong URL thay cho khóa chính số.
  `Product.sku` cũng là ShortUUID nhưng chỉ in ra làm mã sản phẩm trên trang chi
  tiết, không URL nào dùng. Chi tiết đơn của khách chuyển sang `oid` ngày
  04/11/2026 (L-32, D-047), chi tiết đơn ở trang nhân viên cũng vậy cùng ngày
  (L-44). Còn một URL dùng khóa chính số: `ajax-add-review/<int:p_id>/` (tên tham
  số là `p_id` nhưng nhận khóa chính).
- **Tiền tệ:** `DecimalField(max_digits=20, decimal_places=2)`, đơn vị VND.
- **Xóa mềm:** `core_category`, `core_vendor`, `core_product`, `core_coupon` mang
  cặp cờ `is_deleted` / `deleted_at`. `delete()` của bốn model này chỉ bật cờ, ở cả
  một dòng lẫn QuerySet; xóa hẳn phải gọi `hard_delete()` và không màn hình nào gọi
  nó (D-041). Khóa ngoại vẫn đọc được dòng đã xóa, nên chỗ nào đi từ khóa ngoại tới
  sản phẩm phải tự lọc: wishlist đi qua `wishlist_of()`. Xóa nhà cung cấp thì sản
  phẩm của họ bị xóa mềm theo, kể cả hai lệnh xóa hàng loạt trong Django admin:
  `SoftDeleteAdminMixin` gọi `soft_delete()` từng dòng thay cho một câu `UPDATE`
  (L-36). Trang sửa của Django admin chỉ hiện hai cờ ở dạng chỉ đọc, nên bật và tắt
  chúng chỉ đi qua hai action của trang danh sách (L-89).
- **Email của tài khoản:** cột `userauths_user.email` là `unique` nhưng database so
  chính xác từng chữ. Ứng dụng coi email không phân biệt chữ hoa: các form tạo hay sửa
  tài khoản lưu email chữ thường và chặn email trùng chỉ khác chữ hoa
  (`CaseInsensitiveEmailMixin`), còn `User.objects.get_by_natural_key`, hàm mà Django
  dùng để tìm tài khoản khi đăng nhập, so bằng `email__iexact` (L-85, D-071).
- **Trạng thái sản phẩm:** `draft | disabled | in_review | rejected | published`.
- **Dữ liệu từ form:** mọi form ghi vào database đi qua một Django Form, kể cả form gửi
  bằng AJAX; độ dài mỗi ô lấy từ `max_length` của cột, vì SQLite trong test không kiểm
  độ dài còn PostgreSQL trên host thì có (D-055). Form liên hệ, thông tin giao hàng ở
  `core/forms.py`; hồ sơ và đổi mật khẩu nhân viên ở `useradmin/forms.py`.
  `CartOrder.address` dài 255 ký tự từ migration `core/0009` (L-50). Lỗi của form in
  dưới từng ô bằng `templates/partials/field_errors.html` (D-054).

### 1.2 Trạng thái đơn hàng

`CartOrder.product_status` nhận bốn giá trị của `STATUS_CHOICES`, mặc định
`processing` lúc `save_checkout_info` tạo đơn. Mọi bước chuyển đi qua
`change_order_status` của trang nhân viên, tra bảng `NEXT_STATUS` (D-032, D-033):
đơn chỉ đi tới từng bước, hoặc bị hủy khi chưa giao xong. Tồn kho bị trừ đúng một
lần, lúc đơn vào `shipped`. `paid_status` là một cột riêng chứ không phải trạng
thái: đơn COD thành đã thanh toán khi giao xong, đơn online chỉ thành đã thanh toán
ở `vnpay_return` hay `vnpay_ipn`. `payment_method` mặc định `online` lúc tạo đơn,
trước khi khách chọn cách trả tiền; `place_cod_order` mới ghi `cod`. Vì vậy đơn
`online` chưa thanh toán là đơn khách chưa đặt xong: `change_order_status` không cho
nó vào `shipped` (L-87), còn đơn đã `cod` thì `checkout` và `vnpay_payment` chuyển
khách tới trang đặt hàng thành công, không áp mã hay đổi sang VNPay nữa, và
`_get_pending_order_from_session` không coi nó là đơn đang thanh toán (L-88). Trang
đơn trong Django admin chỉ đọc (L-69), nên không có lối nào khác đổi trạng thái.

---

## 2. Danh sách giao diện

27 màn hình đã thiết kế và cài đặt.

**Xác thực (1–3):** Đăng nhập · Đăng ký · Quên/Đặt lại mật khẩu
**Mua sắm (4–13):** Trang chủ · Cửa hàng · Chi tiết sản phẩm · Đánh giá sản phẩm ·
Giỏ hàng · Thanh toán–Thông tin giao hàng · Thanh toán–Cổng thanh toán · Thanh
toán thành công · Yêu thích · Liên hệ
**Tài khoản (14–17):** Quản lý tài khoản · Lịch sử đơn hàng · Danh sách nhà cung
cấp · Chi tiết nhà cung cấp
**Quản trị (18–23):** Đăng nhập QTV · Dashboard Admin · Quản lý Danh mục · Quản lý
Người dùng · Quản lý Nhà cung cấp · Quản lý Mã giảm giá
**Nhân viên cửa hàng (24–27):** Dashboard nhân viên · Sản phẩm của Cửa hàng · Thêm/Sửa Sản
phẩm · Quản lý Đơn hàng

---

## 3. Công nghệ và dịch vụ tích hợp

| Tầng | Công nghệ |
|---|---|
| Front-end | HTML5, CSS3, JavaScript (AJAX), Bootstrap, jQuery |
| Back-end | Python, Django (kiến trúc MVT), Django REST Framework |
| CSDL | PostgreSQL, truy cập qua Django ORM |
| Giao diện quản trị | django-jazzmin |
| Trí tuệ nhân tạo | Google Gemini API (function calling) |
| Thanh toán | VNPay (Sandbox) + COD |
| Gửi thư | Brevo qua API HTTPS, bằng thư viện django-anymail, vì gói free của Render chặn cổng SMTP. Có `BREVO_API_KEY` thì gửi thật, không có thì in thư ra console. Hiện chỉ có thư đặt lại mật khẩu; Brevo không kết nối hay không trả lời kịp (10 giây mỗi bước) hay từ chối thì lỗi ghi vào log, khách vẫn thấy trang đã gửi (D-050) |
| Triển khai | Render (web service chạy `gunicorn`), tự build bằng `build.sh` (D-034); từ 05/12/2026 ở `grocerly-v2-kltn.onrender.com` (D-072); luồng deploy ở §3.2 |
| CI/CD | GitHub Actions, sáu chặng: build (cài thư viện, `manage.py check`, kiểm migration), lint và phân tích tĩnh, test kèm độ phủ, quét secret, quét thư viện có lỗ hổng trong `requirements.txt` bằng pip-audit (D-052; bỏ qua chín lỗ hổng của Django 5.2.17 theo D-076), deploy. Chặng deploy chỉ chạy khi `main` có commit mới: gọi deploy hook của Render rồi chờ tới khi `/api/v1/health/` trả đúng commit vừa test (D-019, D-034, D-036). Riêng workflow `health.yml` gọi `/api/v1/health/` mỗi giờ, host không trả lời đúng thì run đỏ và GitHub gửi thư (D-053) |
| Log ứng dụng | Logger `django` in ra stderr cả khi `DEBUG` tắt: lỗi 500 kèm traceback, 404 và 403 một dòng; logger `core` in cảnh báo của cửa hàng, hiện có một loại là số tiền VNPay báo khác giá đơn (L-34); xem và tìm ở trang Logs của Render (D-038) |
| CSDL đám mây | Neon (Serverless Postgres) |
| Lưu trữ media | Cloudinary (CDN) |

### 3.1 Thiết kế Trợ lý AI

Trợ lý được cấp **4 công cụ (function calling)**:

| Công cụ | Nhiệm vụ |
|---|---|
| `search_products(query)` | Tìm sản phẩm còn hàng có tên chứa đủ mọi chữ của từ khóa; không ra gì thì tìm theo tên danh mục (L-83, D-068). Trả tối đa 5 kết quả |
| `get_bestsellers()` | Trả sản phẩm nổi bật khi khách hỏi "nên mua gì" |
| `request_add_to_cart(product_url_id, qty)` | Kích hoạt luồng thêm vào giỏ |
| `request_checkout()` | Kích hoạt luồng dẫn tới trang thanh toán |

Hai công cụ ghi (`request_add_to_cart`, `request_checkout`) **không tự thực thi**:
chúng trả về một `action` để giao diện hiển thị bước xác nhận cho người dùng. Đây
là ràng buộc thiết kế có chủ đích — AI không được tự ý thay đổi giỏ hàng của khách.
Một tin nhắn đi qua các công cụ này thế nào mô tả ở §4.2.

### 3.2 Triển khai

Mã nguồn đi từ máy sinh viên lên `develop`, vào `main` qua PR (D-016). Mỗi lần
push hay mở PR, GitHub Actions chạy năm job kiểm tra; job `deploy` chỉ chạy khi
`main` có commit mới và năm job kia xanh, kể cả job quét thư viện có lỗ hổng
(D-052). Deploy hook chỉ mang mã commit: Render
tự lấy commit đó từ GitHub, chạy `build.sh` rồi mới chuyển sang server mới, nên job
`deploy` hỏi `/api/v1/health/` mỗi 20 giây, tối đa 15 phút, tới khi thấy đúng commit
(D-036). Khách đi qua VNPay bằng trình duyệt rồi quay về `vnpay_return`, còn IPN thì
VNPay gọi thẳng server.

Từ 05/12/2026 web service nằm trong tài khoản Render của TLCN, ở
`grocerly-v2-kltn.onrender.com`, vì Google từ chối gọi Gemini từ dịch vụ trong
tài khoản KLTN (L-98). Database, nơi lưu ảnh và biến môi trường vẫn là của KLTN.
Dịch vụ cũ `grocerly-v2.onrender.com` chỉ còn trả 307 sang địa chỉ mới (D-072).

> **Nợ thiết kế:** danh sách giao diện ở §2 và bảng công cụ ở §3.1 vẫn là bảng
> tóm tắt kế thừa từ TLCN, chưa kiểm lại từng dòng với mã nguồn. Xem
> [`PLAN.md`](PLAN.md) P-24.

---

## 4. Luồng xử lý chính

Hai luồng mà khách dùng nhiều nhất và có nhiều ràng buộc nhất.

### 4.1 Đặt hàng và thanh toán VNPay

`save_checkout_info` tính lại giá từ database bằng `_refresh_cart` (D-022), rồi ghi
đè đơn đang chờ trong session hoặc tạo đơn mới. VNPay báo kết quả qua hai kênh độc
lập: `vnpay_return` đi qua trình duyệt của khách, `vnpay_ipn` do VNPay gọi thẳng
server, và không kênh nào chắc tới trước. Cả hai chỉ đặt `paid_status` khi chữ ký
đúng, mã là `00` và số tiền khớp giá đơn lúc đó, qua cùng một hàm `_vnpay_amount`
(D-040), vì giá đơn đổi được sau khi khách đã mở link thanh toán. Mã IPN trả về
theo đúng thứ tự kiểm trong code: `99`, `97`, `01`, `04`, `02`, `00`.

### 4.2 Trợ lý AI thêm sản phẩm vào giỏ

Mỗi tin nhắn là một request `POST /api/v1/chat/` mang theo lịch sử lưu ở
`sessionStorage`; server không lưu hội thoại. `ai_chat` cho Gemini gọi công cụ tối
đa ba lượt nối nhau trong một tin nhắn (L-30). Một câu trả lời của Gemini có thể chứa
nhiều lời gọi, ví dụ tìm hai món khách nêu cùng lúc; server trả lời từng lời gọi và
gửi lại tất cả trong một lần (L-104, D-075). Mọi lời gọi Gemini, cả tin nhắn lẫn từng
câu trả lời công cụ, đi qua `GeminiChat.send` (D-060). Hàm thử lần lượt các model trong
`GEMINI_MODELS` (3.5 flash lite, 3.1 flash lite, 3.6 flash, 3.5 flash), mỗi lần tối đa
8 giây và không để thư viện tự gọi lại. Model báo quá tải (503), hết quota (429), lỗi
500, quá hạn hay "User location is not supported" (400 `FailedPrecondition`, L-98) thì được ghi vào cache 5 phút và bị xếp xuống cuối ở các tin nhắn sau; chat mở lại
trên model kế tiếp với lịch sử của chat cũ, rồi gửi lại đúng phần vừa hỏng, nên vòng
công cụ đi tiếp bình thường. Lỗi khác (sai tên model, sai key) dừng ngay. Cả tin nhắn
có mốc 25 giây, xong trước mốc 30 giây của gunicorn; hết mốc hay hết model thì lỗi
cuối rơi vào câu báo trục trặc kết nối hoặc câu báo hết quota. Tìm kiếm
chạy ngay trên server, còn
`request_add_to_cart` chỉ kiểm sản phẩm, tồn kho và số đã có trong giỏ (`cart_problem`)
rồi trả một đề nghị, giỏ chưa đổi gì. Đề nghị có hai dạng (D-048):

- `action: confirm_add_cart` kèm một `product`: câu hỏi xác nhận do server viết, có
  đơn giá và thành tiền tính từ giá trong database. Quá `LARGE_QTY` (10) đơn vị thì
  câu mở đầu bằng lời hỏi lại và nút ghi đúng con số. Tin nhắn có lần tìm thì kết
  quả tìm đi kèm trong `hidden_context`, để khách sửa số lượng ở tin nhắn sau mà
  Gemini vẫn có mã sản phẩm (L-38).
- `action: choose_product` kèm `choices`: lần `search_products` gần nhất trong cùng
  tin nhắn đã tìm ra sản phẩm Gemini chọn, và ra từ hai sản phẩm trở lên thêm được
  số lượng đó, nên server bỏ sản phẩm Gemini chọn và đưa cả danh sách cho khách. Kết
  quả tìm vẫn về `hidden_context` để khách trả lời bằng chữ được.

Gemini xin thêm nhiều sản phẩm trong một câu trả lời thì server đề nghị sản phẩm
đầu như trên, và `later_products_note` thêm vào câu hỏi số lượng, tên các sản phẩm
còn lại để khách nhắn tiếp (AC-17.10). Sản phẩm đầu không thêm được thì các lời gọi
còn lại nhận `ONE_AT_A_TIME`, để Gemini nói với khách cả hai việc. Các sản phẩm còn
lại cũng đi kèm đề nghị trong trường `later`: mỗi phần tử có `text` ("1x Tên") và,
nếu sản phẩm thêm được đúng số lượng xin (qua `cart_problem`, không trên `LARGE_QTY`),
`product` là một đề nghị như trên với `label` "Thêm tiếp: 1x Tên - thành tiền". Khách
bấm xác nhận thì khung chat tự trả lời mà không hỏi Gemini, nên nó dùng `later` để
nhắc lại các sản phẩm đó thay cho lời mời thanh toán (L-105), rồi `showNextButton` hiện
nút cho sản phẩm kế. Có `product` thì nút gọi thẳng `aiConfirmCartAdd` như nút xác
nhận, với các sản phẩm sau nữa làm `later` mới (L-106); không có thì nút điền sẵn tin
nhắn xin chúng rồi gửi như khách tự gõ.

Mỗi đề nghị (`product` hay một phần tử của `choices`) có `id`, `pid`, `title`, `qty`,
`price`, `total`, `large_qty` và `label` là chữ trên nút. Bộ kịch bản đánh giá AI
(P-42 phần d) đọc các trường này. Khung chat hiện một nút cho mỗi đề nghị; bấm một nút
thì mọi nút của câu trả lời ấy tắt. Giỏ chỉ đổi khi khách bấm: khung chat gọi
`/add-to-cart/` giống nút Add ở trang sản phẩm, nên giá và tồn kho vẫn đi qua
`_refresh_cart`, và câu báo sau đó đọc số lượng giỏ thật sự giữ (D-044).

`request_checkout` chỉ trả `action: confirm_checkout`, tức nút dẫn tới giỏ hàng để
thanh toán, khi giỏ trong session có hàng. Giỏ trống thì Gemini nhận lỗi công cụ
`The cart is empty` và nhắc khách chọn hàng (L-41).

**Đo độ chính xác (P-42 phần d, D-062).** `grocerly/ai_eval/` không phải test và
không chạy trong CI. `cases.py` khai báo một danh mục 14 sản phẩm và 30 câu mẫu, mỗi
câu kèm đáp án: thêm sản phẩm nào, bao nhiêu; cho khách chọn giữa những sản phẩm
nào; hay không đề nghị gì. `run_eval.py` dựng danh mục trong SQLite bộ nhớ của
`settings_test`, gửi từng câu tới `/api/v1/chat/` qua Django test client như khung
chat gửi (mỗi câu một session mới, câu hai lượt giữ lịch sử và `hidden_context`),
để Gemini thật trả lời, rồi so `action`, `pid`, `qty` với đáp án. Script thay
`GeminiChat` bằng một lớp con chỉ ghi lại model nào trả lời, còn mọi bước kiểm của
máy chủ giữ nguyên. Kết quả in ra màn hình và lưu ở `ai_eval/results/<ngày_giờ>.json`.

---

## 5. Lịch sử chỉnh sửa

Nhật ký các lần sửa file này được ghi chung với `SRS.md` tại [`PLAN.md`](PLAN.md)
§6. Khi sửa bất kỳ mục nào ở trên, thêm một dòng vào bảng đó: sửa gì, vì sao, và
commit tương ứng.
