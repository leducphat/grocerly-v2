# Quy ước mã nguồn - Grocerly (KLTN)

Các quy ước đang áp dụng cho mã nguồn trong repo, gom lại từ `CLAUDE.md` §7 và §8,
`grocerly/ruff.toml` và các quyết định trong [`DECISIONS.md`](DECISIONS.md). Phần nào
máy kiểm được thì CI kiểm; phần còn lại kiểm lúc review.

| | |
|---|---|
| Cập nhật | 12/12/2026 |
| Ngôn ngữ | Python 3.12, Django; template HTML và JavaScript thuần |
| Công cụ | Ruff 0.16.8, jscpd 5.2.1 (ghim trong `requirements-dev.txt`) |

## 1. Phần CI kiểm tự động

Ruff chạy theo `grocerly/ruff.toml` và phải ra 0 lỗi, nếu không CI đỏ và không
deploy được. Bốn nhóm luật đang bật:

| Nhóm | Bắt lỗi gì |
|---|---|
| `E4`, `E7`, `E9`, `F` | Lỗi cú pháp, tên chưa định nghĩa, import thừa, `except:` trần |
| `B` | Mã chạy được nhưng nhiều khả năng sai |
| `DJ` | Quy ước của Django cho model và form |
| `S` | Lỗ hổng bảo mật thường gặp |

Chỉ bật nhóm bắt được lỗi thật. Độ dài dòng, thứ tự import và cách đặt tên không có
luật tự động, vì sửa hết phần kế thừa từ TLCN là một diff lớn mà không đổi hành vi
nào. `DJ001` tắt vì sửa nó là đổi schema (D-029). Muốn bỏ qua một luật ở một dòng thì
ghi rõ mã luật, ví dụ `# noqa: F405`, không viết `# noqa` trống.

Mã Python trùng lặp không quá 3% số dòng, đo bằng jscpd, không tính test và migration
(D-031). Đổi model thì commit migration trong cùng lượt: CI chạy
`makemigrations --check`. CI cũng quét secret trên toàn bộ lịch sử Git (D-030) và quét
thư viện có lỗ hổng (D-052).

Kiểm ở máy trước khi đẩy lên, chạy trong `grocerly/`:

```bash
ruff check .
jscpd .
pytest
```

## 2. Đặt tên và trình bày

Theo PEP 8: thụt lề 4 dấu cách, hàm và biến `snake_case`, class `PascalCase`, hằng số
`CHU_HOA`. Tên, comment và commit message viết tiếng Anh; riêng `useradmin` còn nhiều
comment tiếng Việt. Comment giải thích vì sao làm vậy, kèm mã quyết
định nếu có, không kể lại dòng code đang làm gì.

Ngoại lệ là mã VNPay (`core/vnpay.py` và hai view nhận kết quả trong `core/views.py`).
Class `vnpay` và các biến như `inputData`, `vnp_ResponseCode` giữ kiểu tên của VNPay
để dễ so với tài liệu của họ.

## 3. Quy ước cho Django

- `core` và `useradmin` dùng function-based view, `store_api` dùng Django REST
  Framework.
- Không import `User` của `django.contrib.auth.models`. Dự án có model riêng đăng
  nhập bằng email, lấy qua `settings.AUTH_USER_MODEL` hoặc `get_user_model()`. Trong
  `core/models.py` có import thẳng `userauths.models.User`, vẫn là model đó.
- Tiền lưu bằng `DecimalField(max_digits=20, decimal_places=2)`, đơn vị VND, và tính
  bằng `Decimal`. Với tiền, `float` chỉ dùng khi đọc khoảng giá của bộ lọc và khi đưa
  số liệu ra biểu đồ.
- Trang khách xem dùng mã ShortUUID trên URL (`p_id`, `c_id`, `v_id`, `oid`), không
  dùng khóa chính số. Còn một ngoại lệ từ TLCN là đường dẫn gửi đánh giá.
- `Category`, `Vendor`, `Product`, `Coupon` chỉ xóa mềm. Cần thấy bản ghi đã xóa thì
  dùng `all_objects`.
- Đọc rồi ghi lại cùng một bản ghi, như đổi trạng thái đơn, thì đặt trong
  `transaction.atomic` và khóa dòng bằng `select_for_update`.
- Giỏ hàng, danh sách yêu thích và form liên hệ chỉ nhận POST có CSRF token (D-043).
  View nhận kết quả VNPay gửi thẳng tới máy chủ được miễn CSRF, vì nó kiểm chữ ký.
- Trang của nhân viên có `@admin_required`. Đường dẫn cho nhân viên nằm ngoài
  `/useradmin/` thì phải thêm vào danh sách của `RestrictStaffMiddleware`.

## 4. Chuỗi hiển thị, template, JavaScript

Chữ người dùng nhìn thấy đi qua `gettext`, có đủ bản dịch `vi` và `en`. Dữ liệu từ
database hay từ trợ lý AI khi in ra trang phải là chữ, không phải HTML: template để
Django tự escape, JavaScript dùng `textContent` hoặc `escapeHtml` trước khi gán
`innerHTML` (D-037). Danh mục đã có sẵn trong mọi template, view không truy vấn lại.

## 5. Lỗi, log và secret

Bắt đúng loại lỗi có thể xảy ra, không nuốt lỗi im lặng. Ghi log bằng `logging`, không
dùng `print` trong mã ứng dụng; còn sót một chỗ ở `store_api/views.py`, lúc khởi tạo
Gemini. Cấu hình và khóa chỉ đọc từ biến môi trường, không commit `.env`, không in
khóa ra log.

## 6. Test

Dùng pytest, đặt trong `tests/` của từng app. Tên test nói rõ hành vi, ví dụ
`test_add_to_cart_rejects_quantity_above_stock`; thân test theo thứ tự chuẩn bị, thực
hiện, kiểm tra. Sửa lỗi thì viết test cho đỏ trước rồi mới sửa. Test không gọi dịch vụ
thật (D-018).

## 7. Git

Làm trên nhánh `develop`, đưa vào `main` qua Pull Request (D-016). Commit message theo
dạng `loại: mô tả`, loại là một trong `feat`, `fix`, `refactor`, `docs`, `test`, `ci`,
`chore`, `style`; sửa lỗi trong sổ thì ghi mã ở cuối, ví dụ
`fix: remind the products still to come after the chat confirmation click (L-105)`.
Quy ước này có từ khi bắt đầu KLTN, commit thời TLCN không theo.
