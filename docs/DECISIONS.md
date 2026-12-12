# DECISIONS — Grocerly (KLTN)

Nhật ký các quyết định quan trọng của đồ án. Mỗi quyết định ghi lại **bối cảnh**,
**phương án đã cân nhắc**, **lựa chọn** và **lý do**.

Vì sao cần: rubric KLTN yêu cầu sinh viên giải thích được *vì sao* hệ thống được
làm như vậy, nêu được các phương án thay thế, và ghi nhận lý do cho mọi thay đổi
thiết kế (TC2.1 Mức 5, TC5). Trí nhớ không tái tạo được điều đó sau vài tháng —
file này thì có.

**Quy ước:**
- Mã `D-00x`, tăng dần, **không tái sử dụng** mã đã cấp.
- Trạng thái: `Đề xuất` → `Đã chốt` → (có thể) `Thay thế bởi D-0yy`.
- Quyết định đã chốt **không sửa nội dung**; muốn đổi thì thêm quyết định mới và
  đánh dấu cái cũ là bị thay thế. Lịch sử sai lầm cũng là bằng chứng.
- Quyết định ảnh hưởng tới đặc tả thì sửa thẳng [`SRS.md`](SRS.md) (yêu cầu) hoặc
  [`SDD.md`](SDD.md) (thiết kế), và ghi lần sửa đó vào [`PLAN.md`](PLAN.md) §6.
- Số tuần trong các quyết định ghi trước 02/10/2026 theo lịch cũ, lớn hơn số
  tuần của khoa một đơn vị (Tuần 7 ở đó là Tuần 6 bây giờ). Khoa dời mốc Tuần 1
  sang 14/09/2026; xem [`PLAN.md`](PLAN.md) §2. Link rubric ở D-001 là bản cũ, bản
  khoa gửi lại cũng nằm ở §2 đó.

---

## D-001 · Áp dụng Spec Driven Development cho KLTN

- **Ngày:** 10/09/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** KLTN kế thừa codebase TLCN đã hoàn chỉnh. Rubric KLTN
([link rubric](https://docs.google.com/document/d/17evZf7TPiTJqw-4n0xH_9l0PQuXZAKcc))
chấm theo minh chứng quá trình: thiếu minh chứng thì tiêu chí không được xếp từ
Mức 4 trở lên, và nội dung không giải thích được bị coi là đạo văn bất kể do AI
hay người viết.

**Phương án đã cân nhắc**

1. *Code trước, viết báo cáo sau* — cách làm ở TLCN. Nhanh lúc đầu, nhưng minh
   chứng quá trình phải dựng lại vào cuối kỳ, mà rubric yêu cầu nhiều thứ không
   back-fill được (tỉ lệ tuần có commit, lịch sử CI, số lần deploy).
2. *Spec Driven Development* — đặc tả dẫn đường, tài liệu sinh ra cùng lúc với code.
3. *Dùng công cụ quản lý dự án ngoài* (Jira/Notion) — minh chứng nằm ngoài repo,
   khó đối chiếu với lịch sử Git khi bảo vệ.

**Quyết định.** Chọn (2). Đặc tả, kế hoạch và quyết định nằm trong `docs/` cùng
repo, versioned bằng Git.

**Lý do.** Đặt minh chứng cạnh mã nguồn khiến chúng được cập nhật cùng nhịp với
code, và cho phép hội đồng đối chiếu trực tiếp tài liệu ↔ commit ↔ mã nguồn — đúng
cách rubric kiểm tra. Đây cũng là hàng rào chống việc "AI viết hộ mà không hiểu":
mọi thay đổi đều phải đi qua một dòng đặc tả do sinh viên viết ra.

---

## D-002 · Tách hoàn toàn hạ tầng KLTN khỏi hạ tầng TLCN

- **Ngày:** 10/09/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** `grocerly/.env` hiện vẫn trỏ tới production của TLCN: host PaaS,
database Postgres đám mây và tài khoản Cloudinary đã dùng cho bài đã chấm điểm.

**Phương án đã cân nhắc**

1. *Dùng chung hạ tầng TLCN* — không tốn công thiết lập, nhưng mọi `migrate`,
   seed dữ liệu hay upload ảnh của KLTN sẽ ghi đè lên dữ liệu của bài đã nộp; ảnh
   và đơn hàng của hai đồ án trộn lẫn, không tách được minh chứng.
2. *Tách hoàn toàn* — host riêng, database riêng, image storage riêng.
3. *Dùng chung database nhưng khác schema* — vẫn chung một điểm hỏng, và một lệnh
   `migrate` sai schema là đủ để hỏng dữ liệu TLCN.

**Quyết định.** Chọn (2). KLTN dùng host, database và image storage riêng. Các key
phải trỏ lại: `DJANGO_SECRET_KEY` (sinh mới), `DJANGO_ALLOWED_HOSTS`,
`DATABASE_URL`, `CLOUDINARY_URL`; cùng `GEMINI_API_KEY` và nhóm `VNPAY_*` nếu dùng
tài khoản khác.

**Lý do.** TLCN đã được chấm điểm — dữ liệu của nó là bằng chứng của một bài nộp
đã hoàn tất và không được phép thay đổi. Tách hạ tầng cũng cho phép KLTN tự do
thử nghiệm (reset DB, đổi schema, seed dữ liệu test) mà không sợ hỏng gì.

**Hệ quả.** Trước mỗi lần `migrate` hoặc deploy phải xác nhận `.env` đang trỏ hạ
tầng KLTN. `grocerly/.env.example` hiện thiếu nhóm `VNPAY_*` mà `settings.py` có
đọc — cần bổ sung khi dựng env mới.

---

## D-003 · `AGENTS.md` là file hướng dẫn agent duy nhất, `CLAUDE.md` chỉ trỏ tới nó

- **Ngày:** 10/09/2026
- **Trạng thái:** ~~Đã chốt~~ → **Thay thế bởi D-006** (cùng ngày)

**Bối cảnh.** Đồ án dùng nhiều công cụ AI khác nhau. Mỗi công cụ có quy ước file
hướng dẫn riêng (`CLAUDE.md`, `AGENTS.md`, `.github/copilot-instructions.md`).

**Phương án đã cân nhắc**

1. *Mỗi công cụ một file đầy đủ* — thực tế đã cho thấy hậu quả:
   `.github/copilot-instructions.md` viết từ giai đoạn đầu nay đã sai nhiều chỗ
   (nói dự án có 2 app trong khi thực tế có 4, nói "chưa có requirements.txt",
   ghi `decimal_places=3` trong khi mã nguồn dùng `2`, nói "không dùng DRF" trong
   khi `store_api` chạy trên DRF).
2. *Một file canonical + các file khác trỏ vào* — chỉ có một chỗ để cập nhật.

**Quyết định.** Chọn (2). `AGENTS.md` giữ toàn bộ nội dung; `CLAUDE.md` chỉ trỏ
tới nó cộng vài ghi chú riêng cho Claude Code.

**Lý do.** Tài liệu hướng dẫn sai còn nguy hiểm hơn không có tài liệu — nó khiến
agent tự tin làm sai. Một nguồn sự thật duy nhất khiến việc cập nhật rẻ đến mức
người ta thực sự chịu cập nhật.

**Hệ quả.** `.github/copilot-instructions.md` bị coi là lỗi thời. Cần cập nhật lại
hoặc xóa — theo dõi trong [`PLAN.md`](PLAN.md).

---

## D-004 · Giữ nguyên đặc tả TLCN làm baseline, thay đổi ghi thành delta

- **Ngày:** 10/09/2026
- **Trạng thái:** ~~Đã chốt~~ → **Thay thế bởi D-007** (cùng ngày)

**Bối cảnh.** Báo cáo TLCN đã đặc tả 26 use case, ERD 14 bảng, 27 màn hình và đã
được bảo vệ. KLTN cùng đề tài, cùng GVHD.

**Phương án đã cân nhắc**

1. *Viết lại đặc tả từ đầu cho KLTN* — tốn thời gian cho phần đã được chấp nhận,
   và tạo rủi ro đặc tả mới lệch khỏi mã nguồn đang chạy.
2. *Giữ baseline, ghi thay đổi thành delta* trong `SRS.md` §12.

**Quyết định.** Chọn (2).

**Lý do.** Hội đồng sẽ đối chiếu sơ đồ với mã nguồn tại buổi bảo vệ; đặc tả bám
sát code hiện có là điều kiện để đạt tỉ lệ khớp cao. Ghi delta còn cho thấy rõ
KLTN đã thêm được gì so với TLCN — chính là câu hỏi hội đồng sẽ hỏi.

---

## D-005 · Ưu tiên gỡ các "quy tắc chặn điểm" trước khi làm tính năng mới

- **Ngày:** 10/09/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** Rà soát repo ngày 10/09/2026 cho thấy đồ án đang vướng ba quy tắc
chặn điểm của rubric: **G5** (không có kiểm thử tự động — cả 4 `tests.py` đều là
stub 3 dòng), **G6** (không có CI/CD — `.github/` chỉ có file hướng dẫn Copilot,
không có `workflows/`), **G7** (chưa có thực nghiệm người dùng thật). Ngoài ra
lịch sử commit dồn cục theo đợt thay vì đều theo tuần.

**Phương án đã cân nhắc**

1. *Làm tính năng mới trước* (full-text search, live chat, ML recommendation) rồi
   bổ sung test và CI sau — trực quan hơn khi demo, nhưng ba gate kia chặn trần
   điểm bất kể tính năng tốt tới đâu.
2. *Gỡ gate trước, tính năng sau.*

**Quyết định.** Chọn (2): CI/CD + kỷ luật commit hằng tuần + AI Usage Log làm
trước, kế đến là bộ test tự động kèm coverage, rồi mới tới thực nghiệm người dùng
và các tính năng mới.

**Lý do.** Ba gate này chặn trần khoảng 9/20 điểm ở TC2.5 + TC2.6 + TC2.7 trước
khi hội đồng nhìn tới dòng code nào. Quan trọng hơn: chúng cần *thời gian tích
lũy* chứ không cần nhiều công. Pipeline dựng tuần cuối vẫn chỉ có vài lần chạy,
trong khi rubric đòi ≥10 lần deploy "trải đều theo tiến độ" — dựng sớm thì bằng
chứng tự sinh ra trong lúc mình làm việc khác.

---

## D-006 · `AGENTS.md` và `CLAUDE.md` là hai bản song sinh, mỗi bản tự đứng vững

- **Ngày:** 10/09/2026
- **Trạng thái:** Đã chốt — *thay thế D-003*

**Bối cảnh.** D-003 chọn cách để `AGENTS.md` giữ toàn bộ nội dung còn `CLAUDE.md`
chỉ trỏ vào. Cách đó tránh được việc trùng lặp, nhưng khiến `CLAUDE.md` không đọc
độc lập được: agent nào chỉ nạp `CLAUDE.md` sẽ chỉ thấy một cái con trỏ. Đồ án
cũng đã bỏ Copilot, nên chỉ còn hai file này cần đồng bộ với nhau.

**Phương án đã cân nhắc**

1. *Giữ nguyên D-003* — không trùng lặp, nhưng `CLAUDE.md` rỗng nghĩa nếu đọc một
   mình.
2. *Hai file nội dung đầy đủ, giống hệt nhau từ dòng 2* — mỗi file tự đứng vững;
   đổi lại phải sửa hai chỗ mỗi lần.
3. *Symlink `CLAUDE.md` → `AGENTS.md`* — Git trên Windows xử lý symlink không nhất
   quán, dễ biến thành file text chứa đường dẫn.

**Quyết định.** Chọn (2). Hai file giống hệt nhau từ dòng 2 trở đi, chỉ khác dòng
tiêu đề. Quy tắc đồng bộ ghi ngay đầu mỗi file kèm lệnh kiểm tra.

**Lý do.** Rủi ro thật của việc trùng lặp là *drift trong im lặng* — hai bản lệch
nhau mà không ai biết. Ở đây rủi ro đó kiểm tra được bằng một lệnh:

```bash
diff <(tail -n +2 AGENTS.md) <(tail -n +2 CLAUDE.md)
```

Trùng lặp mà phát hiện được bằng máy thì chấp nhận được; đánh đổi lấy việc mỗi
file đọc một mình vẫn đủ nghĩa là xứng đáng.

**Hệ quả.** Sửa một file thì phải sửa file kia trong cùng commit. Khi dựng CI
(P-10) nên thêm lệnh `diff` trên vào một chặng để máy tự canh thay cho con người.

---

## D-007 · `SRS.md` là tài liệu sống, sửa được; nhật ký sửa nằm trong `PLAN.md`

- **Ngày:** 10/09/2026
- **Trạng thái:** Đã chốt — *thay thế D-004*

**Bối cảnh.** D-004 coi đặc tả TLCN là bất biến và chỉ cho ghi thêm delta. Nhưng
đặc tả đó chưa hề được kiểm chứng lại với mã nguồn hiện tại, và nhiều khả năng có
chỗ sai hoặc đã lỗi thời — chính repo này đã có một ví dụ: file hướng dẫn Copilot
viết cùng thời kỳ ghi sai số lượng app, sai `decimal_places`, và nói dự án không
dùng DRF.

**Phương án đã cân nhắc**

1. *Đóng băng đặc tả, chỉ ghi delta* (D-004) — giữ được tính "nguyên bản", nhưng
   khóa luôn cả những chỗ sai, và người đọc phải ghép hai chỗ mới hiểu hệ thống
   thật sự làm gì.
2. *Cho sửa trực tiếp, ghi nhật ký sửa* — `SRS.md` luôn phản ánh hiện trạng; lịch
   sử thay đổi nằm ở nhật ký và ở Git.

**Quyết định.** Chọn (2). Sửa thẳng `SRS.md` cho đúng hiện trạng; mỗi lần sửa ghi
một dòng vào [`PLAN.md`](PLAN.md) §6 gồm sửa gì, vì sao, commit nào.

**Lý do.** Tại buổi bảo vệ, hội đồng đối chiếu ngẫu nhiên sơ đồ và đặc tả với mã
nguồn — thứ được chấm là *mức khớp*, không phải mức trung thành với báo cáo cũ.
Một đặc tả sai được giữ lại vì "báo cáo cũ viết vậy" là điểm trừ hai lần: sai ở
tài liệu, và cho thấy sinh viên chưa rà lại hệ thống của chính mình.

Đặt nhật ký sửa trong `PLAN.md` thay vì trong `SRS.md` để `SRS.md` chỉ trả lời một
câu hỏi duy nhất — *hệ thống làm gì* — còn mọi thứ mang tính tiến trình thì tập
trung một chỗ.

---

## D-008 · KLTN không mở rộng tính năng; ý tưởng mới đưa vào "hướng phát triển mở rộng"

- **Ngày:** 10/09/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** TLCN đã liệt kê bốn hạn chế kèm hướng khắc phục: tìm kiếm full-text,
thống kê đa chiều, live chat thời gian thực, gợi ý bằng Machine Learning. Nhìn qua
thì đó là danh sách tính năng sẵn có để làm tiếp cho KLTN. Thời gian thực hiện là
15 tuần, từ 10/09/2026 đến 24/12/2026.

**Phương án đã cân nhắc**

1. *Làm 2–3 tính năng mới* — demo bắt mắt, nhưng mỗi tính năng lại kéo theo phần
   đặc tả, kiểm thử, tài liệu và thực nghiệm của riêng nó; trong khi bốn gate
   G3/G5/G6/G7 vẫn đang chặn ~11 điểm và không hề được gỡ.
2. *Không làm tính năng mới; dồn sức cho chất lượng phần cốt lõi* — kiểm thử, CI/CD,
   đặc tả, thực nghiệm người dùng.

**Quyết định.** Chọn (2). Các ý tưởng mở rộng được viết ở mục *"Các hướng phát
triển mở rộng"* cuối báo cáo (P-31), không cài đặt trong KLTN.

**Lý do.** Rubric không cho điểm cho số lượng tính năng. Điểm nằm ở mức hoàn thiện
so với **những gì đã cam kết** (TC2.2), ở kiểm thử, CI/CD và thực nghiệm người
dùng. Một hệ thống 26 use case chạy chắc, có test, có CI, có UAT sẽ ăn đứt hệ
thống 30 use case mà không có gì trong số đó.

Còn một rủi ro nữa: rubric ghi rõ nội dung không giải thích được là đạo văn, và
hai chỗ như vậy là 0 điểm toàn bài. Tính năng làm vội (nhất là phần ML) chính là
loại code dễ rơi vào tình trạng "chạy được nhưng không giải thích nổi".

**Hệ quả.** Có tính năng mới nào muốn thêm thì phải qua một quyết định mới ở file
này, và phải nêu rõ đánh đổi với thời gian còn lại.

---

## D-009 · Đặt tên tài liệu đặc tả là `SRS.md` thay vì `PRD.md`

- **Ngày:** 10/09/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** Tài liệu đặc tả ban đầu được đặt tên `PRD.md` (Product Requirements
Document). Rubric KLTN, Mục 8 — Danh mục hồ sơ minh chứng bắt buộc — ghi nguyên
văn: *"Tài liệu đặc tả yêu cầu và thiết kế (SRS/SDD) kèm theo các sơ đồ thiết kế"*,
phục vụ TC2.1.

**Phương án đã cân nhắc**

1. *Giữ tên `PRD.md`* — quen thuộc trong ngành phần mềm thương mại, nhưng không
   khớp thuật ngữ mà rubric và hội đồng dùng.
2. *Đổi thành `SRS.md`* — đúng tên trong danh mục hồ sơ, và đúng bản chất nội dung.

**Quyết định.** Chọn (2). Đổi `docs/PRD.md` → `docs/SRS.md`, cập nhật toàn bộ 26
dòng tham chiếu trong `AGENTS.md`, `CLAUDE.md`, `PLAN.md`, `DECISIONS.md` và
`weekly_report/`.

**Lý do.** PRD và SRS trả lời hai câu hỏi khác nhau: PRD nghiêng về *vì sao làm*
(thị trường, chân dung người dùng, mục tiêu kinh doanh), SRS nghiêng về *hệ thống
phải làm gì* theo cách kiểm chứng được (FR, NFR, use case, acceptance criteria).
Nội dung file này vốn đã là loại thứ hai, nên tên cũ vừa sai bản chất vừa lệch
thuật ngữ của hội đồng. Khi hội đồng rà hồ sơ minh chứng, họ tìm "SRS".

**Hệ quả.** Ranh giới SRS/SDD được ghi chú ngay đầu `SRS.md`: file hiện gộp cả yêu
cầu (Mục 1–6) lẫn thiết kế (Mục 7–9). Việc tách được chốt riêng ở D-010.

---

## D-010 · Tách tài liệu đặc tả thành `SRS.md` (yêu cầu) và `SDD.md` (thiết kế)

- **Ngày:** 10/09/2026
- **Trạng thái:** ~~Đã chốt — thực hiện ở P-27, sau P-24~~ → **Thay thế bởi D-011** (cùng ngày)

**Bối cảnh.** `SRS.md` hiện gộp hai loại nội dung khác bản chất: Mục 1–6 là *yêu
cầu* (hệ thống phải làm gì), Mục 7–9 là *thiết kế* (mô hình dữ liệu, giao diện,
công nghệ — hệ thống được xây thế nào). Rubric Mục 8 liệt kê hồ sơ là "SRS/SDD",
tức là chấp nhận cả hai dạng, nhưng TC2.1 Mức 5 lại đòi **≥ 4 loại sơ đồ thiết kế**
khớp 100% với mã nguồn — phần thiết kế sẽ phình ra đáng kể khi làm P-24.

**Phương án đã cân nhắc**

1. *Giữ một file gộp* — ít file hơn, nhưng khi thêm đủ 4 loại sơ đồ thì tài liệu
   thành một khối lẫn lộn, và người đọc muốn tra một yêu cầu phải lội qua sơ đồ.
2. *Tách ngay bây giờ* — sạch về mặt cấu trúc, nhưng Mục 7–9 hiện mới là bảng tóm
   tắt kế thừa từ TLCN, chưa rà lại; tách lúc này chỉ là chuyển chỗ mấy cái bảng.
3. *Tách sau khi rà xong phần thiết kế* (P-24) — tách một lần, đúng lúc nội dung
   đã đủ hình hài.

**Quyết định.** Chọn (3). `SRS.md` giữ Mục 1–6 (yêu cầu); `SDD.md` nhận Mục 7–9
cùng các sơ đồ thiết kế được cập nhật ở P-24. Thực hiện tại P-27.

**Lý do.** Hai tài liệu trả lời hai câu hỏi cho hai người đọc khác nhau: SRS trả
lời *"hệ thống phải làm gì"* — dùng để viết acceptance criteria và test; SDD trả
lời *"xây thế nào"* — dùng khi hội đồng đối chiếu sơ đồ với mã nguồn. Gộp lại thì
mỗi lần sửa một bên đều đụng vào file của bên kia, và lịch sử Git khó đọc.

Chọn tách *sau* P-24 thay vì ngay bây giờ vì tách một tài liệu chưa rà lại chỉ tạo
ra hai tài liệu chưa rà lại — công việc thật nằm ở khâu kiểm chứng nội dung với mã
nguồn, không nằm ở khâu chia file.

**Hệ quả.** Khi tách, cập nhật tham chiếu ở `AGENTS.md`/`CLAUDE.md`, `PLAN.md`,
`AI_USAGE_LOG.md`, `weekly_report/`, và ghi một dòng vào `PLAN.md` §6.

---

## D-011 · Tách `SRS.md` và `SDD.md` ngay từ đầu, trước khi rà soát nội dung

- **Ngày:** 10/09/2026
- **Trạng thái:** Đã chốt — *thay thế D-010*

**Bối cảnh.** D-010 chọn hoãn việc tách tới sau P-24 với lý do "tách một tài liệu
chưa rà lại chỉ tạo ra hai tài liệu chưa rà lại". Nhưng Giai đoạn 2 có hai việc
lớn chạy song song trên đúng hai nửa của file: rà soát đặc tả + viết acceptance
criteria (P-23, nửa yêu cầu) và cập nhật sơ đồ thiết kế (P-24, nửa thiết kế).

**Phương án đã cân nhắc**

1. *Tách sau P-24* (D-010) — tách một lần khi nội dung đã đủ hình hài, nhưng mọi
   lần sửa ở P-23 và P-24 đều dồn vào một file; tới lúc tách, lịch sử Git của
   phần thiết kế bị cắt ở ngày tách, và dấu vết quá trình rà soát (chính là minh
   chứng) nằm lẫn trong lịch sử của `SRS.md`.
2. *Tách ngay từ đầu* (Giai đoạn 0) — việc tách chỉ là chuyển Mục 7–9 sang file
   mới, rất ít công; từ đó mỗi việc chỉ đụng tới một file.

**Quyết định.** Chọn (2). Tách tại P-07, trước P-23 và P-24. `SRS.md` giữ Mục 1–6
(yêu cầu); `SDD.md` nhận Mục 7–9 (thiết kế).

**Lý do.** Rubric chấm quá trình qua lịch sử Git. Khi hai tài liệu tách riêng từ
đầu, `git log docs/SDD.md` cho thấy trọn vẹn quá trình thiết kế được rà lại và
bổ sung sơ đồ, `git log docs/SRS.md` cho thấy quá trình sửa yêu cầu và viết AC —
mỗi bên đọc được độc lập. Chi phí tách lúc này thấp nhất vì chưa có nội dung mới
nào phải di chuyển theo.

**Hệ quả.** P-27 bị bỏ, thay bằng P-07 ở Giai đoạn 0. Khi tách, cập nhật tham
chiếu ở `AGENTS.md`/`CLAUDE.md` (§1 bảng tài liệu điều hướng), `PLAN.md`,
`AI_USAGE_LOG.md`, `weekly_report/`, bỏ ghi chú "sẽ tách" ở đầu `SRS.md`, và ghi
một dòng vào `PLAN.md` §6.

---

## D-012 · Làm một mình vẫn làm việc theo nhánh và tự tạo Pull Request

- **Ngày:** 10/09/2026
- **Trạng thái:** ~~Đã chốt~~ → **Thay thế bởi D-016** (11/09/2026)

**Bối cảnh.** KLTN do một sinh viên thực hiện. Rubric TC2.4 Mức 5 yêu cầu
*"≥ 90% thay đổi đi qua Pull Request có review"* (Mức 4: ≥ 60%, Mức 3: ≥ 30%), và
mô tả Mức 3 là *"chủ yếu làm việc trên một nhánh, ít review"*. Rubric không miễn
tiêu chí này cho đồ án một người: Bước 1 ghi "số lượng sinh viên dự kiến", Bước 2
chỉ đặt yêu cầu phân công cho *"nhóm nhiều sinh viên"* — tức là có tính tới trường
hợp làm một mình. Mặt khác, GitHub không cho tác giả PR tự bấm *Approve*.

**Phương án đã cân nhắc**

1. *Commit thẳng lên `main`* — nhanh nhất, nhưng TC2.4 khó vượt Mức 3, và CI
   không có chỗ để chạy kiểm tra *trước khi* thay đổi vào `main`.
2. *Nhánh + PR, mời GVHD review* — đúng nghĩa "có review" nhất, nhưng không thực
   tế nếu mỗi tuần có nhiều PR.
3. *Nhánh + tự tạo PR, định nghĩa rõ "review" cho đồ án một người* — mỗi PR phải
   qua CI xanh, checklist tự review, và một lượt review bằng AI đăng thành comment.

**Quyết định.** Chọn (3). Mỗi việc P-xx làm trên một nhánh riêng, merge vào `main`
qua PR. Cách hiểu "review" ở trên được ghi vào bản cam kết P-03 để GVHD ký xác
nhận — rubric Mục 5 cho phép điều chỉnh ngưỡng metric tại Bước 3.

**Lý do.** Chi phí mỗi PR chỉ vài phút, trong khi một PR đồng thời sinh minh chứng
cho ba tiêu chí: TC2.4 (tỉ lệ thay đổi qua PR), TC2.6 (lịch sử CI chạy trên từng
PR) và TC2.3 (checklist kiểm soát đầu ra AI được áp dụng có hệ thống, xem
`AI_USAGE_LOG.md` §3). Ghi cách hiểu "review" vào bản cam kết để hội đồng không
bắt bẻ được việc tự review.

**Hệ quả.** Bật branch protection cho `main` (bắt buộc qua PR, bắt buộc CI xanh)
khi đã có CI ở P-10. Nếu repo để private thì cần GitHub Pro — có miễn phí trong
GitHub Student Developer Pack.

---

## D-013 · Gộp khảo sát bên liên quan (TC1) vào buổi thực nghiệm người dùng (TC2.7)

- **Ngày:** 10/09/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** TC1 cần tiếp xúc bên liên quan thực tế: 0 người thì rơi xuống Mức 2
("nhu cầu chỉ dựa trên suy đoán"), ≥ 1 → Mức 3, ≥ 2 → Mức 4, ≥ 3 hoặc ≥ 30 phiếu →
Mức 5. Đồ án một người, quy mô nhỏ, khó tìm riêng 2–3 người để khảo sát. Trong
khi đó TC2.7 (P-25) vẫn bắt buộc phải có ≥ 10 người dùng thật thuộc nhóm mục tiêu.

> *Đính chính 15/09/2026:* câu trên chưa chính xác — ≥ 10 người là ngưỡng Mức 5 của
> TC2.7, không phải điều kiện bắt buộc (≥ 3 người đã là Mức 3). Số người thực
> nghiệm được chốt lại ở D-017.

**Phương án đã cân nhắc**

1. *Hai đợt riêng: khảo sát sớm (P-22) và thực nghiệm sau (P-25)* — dữ liệu nhu
   cầu có sớm để làm căn cứ chốt KPI, nhưng phải tìm người hai lần.
2. *Bỏ khảo sát* — TC1 chặn ở Mức 2 (tối đa 5,5/10).
3. *Gộp vào P-25* — mỗi buổi thực nghiệm dành ~5 phút đầu phỏng vấn thói quen mua
   thực phẩm, rồi mới làm tác vụ và đo SUS. Tìm người một lần, dùng cho cả hai
   tiêu chí.

**Quyết định.** Chọn (3). P-22 gộp vào P-25. Biên bản mỗi buổi ghi tách hai phần:
phỏng vấn nhu cầu (minh chứng TC1) và kết quả tác vụ + SUS (minh chứng TC2.7).

**Lý do.** Khó khăn thật là tìm được người, và việc đó dù sao cũng phải làm cho
P-25. Gộp lại thì TC1 có dữ liệu mà không tốn thêm lượt tìm người nào; nếu P-25 đạt
≥ 3 người thì TC1 cũng đủ ngưỡng Mức 5 về số bên liên quan.

**Hệ quả.** Dữ liệu nhu cầu tới muộn (Tuần 12), sau mốc chốt KPI ở P-03 (Tuần 7).
KPI nghiệp vụ vì vậy phải chốt dựa trên bài toán đã nêu trong TLCN, và phần phỏng
vấn ở P-25 đóng vai trò *kiểm chứng lại* KPI đó. Khi bảo vệ, nếu hội đồng hỏi
"vì sao khảo sát sau khi chốt KPI" thì câu trả lời nằm ở đây.

---

## D-014 · Không đưa công cụ agent (`.claude/`) vào repository

- **Ngày:** 10/09/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** Bộ công cụ ECC (everything-claude-code) cho Claude Code được cài vào
`.claude/` của repo: 818 file, khoảng 165.000 dòng (agent, skill, rule, hook,
khoảng 200 script). Nó từng được commit ở một nhánh local nhưng chưa push. Đây là
môi trường làm việc cá nhân của sinh viên, không phải một phần của sản phẩm.

**Phương án đã cân nhắc**

1. *Commit `.claude/` vào repo* — ai clone về cũng có cùng bộ công cụ. Nhưng
   repo là hồ sơ minh chứng số 4 (rubric Mục 8): linter và phân tích tĩnh (TC2.4)
   sẽ quét cả khối script bên thứ ba này, làm sai lệch tỉ lệ lỗi lint và tỉ lệ
   trùng lặp; và hội đồng có thể chọn ngẫu nhiên một file trong đó để hỏi — nội
   dung không giải thích được bị tính là đạo văn (Mục 6).
2. *Ignore `.claude/` trong repo* — công cụ vẫn nằm trên máy và vẫn chạy, repo
   chỉ chứa sản phẩm và tài liệu của đồ án.
3. *Cài ECC ở cấp người dùng (`~/.claude`)* — sạch nhất, nhưng phải cài lại bộ
   công cụ và sửa đường dẫn hook; không cần thiết khi (2) đã đạt mục tiêu.

**Quyết định.** Chọn (2). Thêm `.claude/` vào `.gitignore`; bỏ commit cài ECC chưa
push, giữ nguyên file trên đĩa.

**Lý do.** Mọi thứ nằm trong repo đều là thứ sinh viên phải bảo vệ được. Công cụ
hỗ trợ làm việc thì cần *kê khai*, không cần *nộp*: việc dùng Claude Code và ECC
được ghi trong `AI_USAGE_LOG.md`, còn các quy ước thật sự ràng buộc dự án đã nằm
trong `AGENTS.md`/`CLAUDE.md` — hai file này vẫn được commit.

**Hệ quả.** Các rule trong `.claude/rules/` không được version bằng Git; quy ước
nào cần ràng buộc dự án thì phải đưa vào `AGENTS.md`/`CLAUDE.md`. Máy khác clone
repo về sẽ không có bộ công cụ này — chấp nhận được vì đồ án chỉ có một người làm.

---

## D-015 · Grocerly là mô hình một nhà bán, không phải marketplace nhiều người bán

- **Ngày:** 11/09/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** Đặc tả TLCN mô tả tác nhân A3 là "Người bán" vận hành *gian hàng
riêng* với thống kê riêng, và `README.md` quảng cáo "Multi-Vendor System". Mã
nguồn không làm như vậy: không có vai trò người bán riêng; mọi tài khoản
`is_staff` vào `/useradmin/` đều thấy toàn bộ sản phẩm, đơn hàng và doanh thu.
Model `Vendor` chỉ là hồ sơ nhà cung cấp (tên, ảnh, địa chỉ, liên hệ) gắn vào sản
phẩm. Khi soạn bản cam kết P-03 phải chốt theo một phía (chỗ lệch L-1).

**Phương án đã cân nhắc**

1. *Làm marketplace đúng như đặc tả TLCN* — thêm vai trò người bán, lọc sản phẩm/
   đơn hàng/doanh thu theo người bán, đăng ký gian hàng. Đây là tính năng mới đụng
   tới phân quyền và mọi truy vấn ở `useradmin` — ngoài phạm vi KLTN (D-008).
2. *Giữ mô hình một nhà bán, sửa đặc tả cho khớp mã nguồn* — một cửa hàng bán hàng
   của nhiều nhà cung cấp; A3 là nhân viên của cửa hàng đó.

**Quyết định.** Chọn (2).

**Lý do.** Đây là mô hình mã nguồn đang chạy thật, và đúng với bài toán đề tài
đặt ra (một cửa hàng thực phẩm cần công cụ bán online + trợ lý AI). Sửa đặc tả
khiến hội đồng đối chiếu thấy khớp; làm marketplace thì tốn công cho một tính năng
không ai yêu cầu, trong khi các gate G5/G6/G7 vẫn đang chặn điểm.

**Hệ quả.**
- `SRS.md`: A3 đổi thành *Nhân viên cửa hàng*; các chỗ "người bán / gian hàng" đổi
  thành "nhân viên / cửa hàng". Mã yêu cầu `FR-V-xx` giữ nguyên để không gãy truy vết.
- `README.md` bỏ mô tả "Multi-Vendor".
- "Nhà cung cấp" (`Vendor`) giữ nguyên nghĩa là nguồn hàng, không phải tài khoản.
  Trường `Vendor.user` là phần sót lại từ template gốc, chưa có vai trò nghiệp vụ.
- Marketplace đưa vào mục "Các hướng phát triển mở rộng".

---

## D-016 · Làm việc trên nhánh `develop`, merge vào `main` qua Pull Request

- **Ngày:** 11/09/2026
- **Trạng thái:** Đã chốt — *thay thế D-012*

**Bối cảnh.** D-012 chọn mỗi việc P-xx một nhánh riêng tách từ `main`. Sau hai PR
đầu tiên, cách này lộ hai vấn đề. Một: mỗi việc nhỏ đều phải tạo nhánh, PR, merge,
xóa nhánh — tốn công so với một đồ án một người. Hai: thực tế công việc không chia
gọn theo P-xx; nhánh `docs/product-commitment` (PR #2) cuối cùng chứa ba việc khác
nhau là D-015, bản cam kết P-03 và đề cương KLTN, nên tên nhánh không còn đúng với
nội dung.

**Phương án đã cân nhắc**

1. *Giữ D-012* — mỗi PR gọn một việc, dễ truy vết; nhưng tốn công, và như PR #2
   cho thấy, nhánh vẫn trôi khỏi phạm vi ban đầu.
2. *Commit thẳng lên `main`* — nhanh nhất, nhưng mất tỉ lệ thay đổi qua PR mà
   TC2.4 chấm (Mức 3 trở xuống), và CI không có chỗ chạy trước khi vào `main`.
3. *Một nhánh `develop` sống lâu dài* — mọi việc commit trên `develop`, định kỳ mở
   PR `develop` → `main`.
4. *Git Flow đầy đủ* — nhánh tính năng tách từ `develop` rồi mới lên `main`; còn
   nhiều bước hơn cả D-012.

**Quyết định.** Chọn (3). Mọi thay đổi commit trên `develop`; `main` chỉ nhận thay
đổi qua PR từ `develop`, merge bằng *merge commit* (không squash/rebase).

**Lý do.** Mọi commit vào `main` vẫn đi qua PR, nên tỉ lệ thay đổi qua PR mà TC2.4
đo vẫn là 100%; CI vẫn có chỗ chạy trước khi vào `main`. Đổi lại chỉ còn một nhánh
phải quản lý. Merge commit giữ nguyên hash của từng commit — cần thiết vì
`AI_USAGE_LOG.md` đối chiếu từng phiên với hash commit.

Đánh đổi là mỗi PR sẽ to hơn và gồm nhiều việc, khó review hơn. Khắc phục bằng
cách merge đều đặn (xem Hệ quả) để PR không phình ra.

**Hệ quả.**
- Nhánh `develop` tạo từ `main` ngày 11/09/2026.
- Mở PR `develop` → `main` **ít nhất mỗi tuần một lần**; mô tả PR liệt kê các việc
  P-xx và quyết định có trong đó.
- Cách hiểu "review" cho đồ án một người giữ nguyên như D-012: CI xanh, checklist
  tự review, một lượt review bằng AI đăng thành comment — áp dụng cho từng PR
  `develop` → `main`. Ghi vào bản cam kết P-03.
- Khi có CI (P-10): bật branch protection cho `main` (bắt buộc qua PR, bắt buộc CI
  xanh); `develop` không cần khóa.

---

## D-017 · Thực nghiệm người dùng với khoảng 3–5 người

- **Ngày:** 15/09/2026
- **Trạng thái:** Đã chốt — rủi ro chấp nhận (*accepted risk*)

**Bối cảnh.** Đề cương, P-25 và D-013 đặt mục tiêu ≥ 10 người dùng thật cho thực
nghiệm. Khi soạn đề cương nộp GVHD, SV chốt lại con số khoảng 3–5 người. Đọc lại
rubric thì ≥ 10 người không phải điều kiện bắt buộc như D-013 viết, mà là ngưỡng
Mức 5 của TC2.7. Theo ngưỡng tham chiếu ở Mục 5 của rubric: ≥ 3 người là Mức 3,
≥ 5 người là Mức 4, ≥ 10 người là Mức 5; và SV cùng GVHD được phép điều chỉnh
ngưỡng khi chốt bản cam kết (Bước 3).

**Phương án đã cân nhắc**

1. *Giữ ≥ 10 người* — mở đường tới Mức 5 của TC2.7, nhưng phải tìm đủ hơn 10 người
   đúng nhóm đối tượng và tổ chức từng buổi trong Tuần 10–12, một mình.
2. *Khoảng 3–5 người* — làm được chắc chắn hơn; theo ngưỡng tham chiếu, TC2.7 dừng
   ở Mức 3 (3–4 người) hoặc Mức 4 (5 người).
3. *Ghi 3–5 người ở đề cương nhưng giữ ≥ 10 người ở kế hoạch* — tài liệu tự mâu
   thuẫn, hội đồng đối chiếu là thấy.

**Quyết định.** Chọn (2). Đề cương và P-25 ghi khoảng 3–5 người dùng thật thuộc
nhóm đối tượng mục tiêu.

**Lý do.** 3–5 người là con số SV dự tính làm được; 10 người là hơi quá. SV chấp
nhận rủi ro về điểm (*accepted risk*): theo ngưỡng tham chiếu, TC2.7 mất tối đa
khoảng 0,75 điểm (5 người, Mức 4) đến 1,5 điểm (3–4 người, Mức 3) so với Mức 5. TC1 không bị ảnh hưởng: 3 người phỏng vấn đã đủ ngưỡng
Mức 5 về số bên liên quan (D-013).

**Hệ quả.**
- Sửa `DE_CUONG.md` (§1, §2.2, bảng kế hoạch §5) và P-25 trong `PLAN.md`.
- D-013 giữ nguyên văn, thêm ghi chú đính chính trỏ về đây.
- Khi soạn bản cam kết P-03, ghi rõ ngưỡng số người dùng thực nghiệm đã thống nhất
  với GVHD.

---

## D-018 · Kiểm thử tự động chạy trên settings riêng, SQLite trong bộ nhớ, không gọi dịch vụ ngoài

- **Ngày:** 16/09/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** P-12 dựng bộ test tự động đầu tiên. `AGENTS.md`/`CLAUDE.md` §8 đã
chọn pytest + pytest-django; còn phải chốt test chạy trên database nào, tách dịch
vụ ngoài ra sao, và xử lý các lỗi đã biết (L-x) thế nào. Ràng buộc: `settings.py`
chép **mọi** key của `.env` vào `os.environ`, ghi đè cả biến môi trường đã đặt sẵn,
mà `.env` hiện vẫn trỏ tới database, Cloudinary và khóa Gemini production của TLCN
(D-002).

**Phương án đã cân nhắc**

1. *Database cho test*
   - (a) Dùng `settings.py`, đổi database bằng biến môi trường — không làm được vì
     `.env` ghi đè; sơ suất một lần là pytest-django tạo database `test_…` ngay trên
     server production.
   - (b) File `grocerly/settings_test.py` import `settings.py` rồi ghi đè
     `DATABASES` sang SQLite trong bộ nhớ — nhanh, không cần cài thêm gì, chạy được
     cả khi không có `.env` (CI). Đánh đổi: SQLite khác PostgreSQL của production ở
     vài chỗ (so khớp không phân biệt hoa thường với chữ có dấu, kiểu Decimal), có
     thể che lỗi chỉ xảy ra trên PostgreSQL.
   - (c) PostgreSQL riêng cho test (Docker) — giống production nhất, nhưng lần chạy
     test nào trên máy cá nhân cũng phải bật Docker.
2. *Lỗi đã biết nhưng chưa sửa*
   - (a) Chưa viết test cho tới khi sửa — lỗi không được chứng minh bằng test.
   - (b) Viết test và để đỏ — bộ test đỏ thường trực, không phân biệt được lỗi cũ
     với lỗi mới phát sinh.
   - (c) Viết test mô tả hành vi **đúng**, đánh dấu `xfail` kèm mã L-x, bật
     `xfail_strict` — bộ test vẫn xanh, lỗi được tái hiện; khi sửa xong, test
     chuyển XPASS làm bộ test đỏ, buộc gỡ dấu `xfail`, test đó thành regression test.
3. *Dữ liệu test* — fixture pytest viết tay, hoặc thư viện factory_boy /
   model_bakery. Fixture viết tay không thêm thư viện, đọc là hiểu.

**Quyết định.** Chọn 1(b), 2(c), fixture viết tay. Kèm theo:
- **Gemini:** `settings_test.py` xóa trắng `GEMINI_API_KEY`; test cần câu trả lời
  thì thay model bằng `MagicMock` — không test nào gọi được Gemini thật.
- **VNPay:** merchant và secret giả; test tự ký phản hồi VNPay bằng HMAC-SHA512,
  viết độc lập với `core/vnpay.py` để không dùng lại chính đoạn code đang kiểm.
- **File upload:** `InMemoryStorage`, không lên Cloudinary, không ghi `media/`.
- **Chốt chặn:** `grocerly/conftest.py` dừng pytest nếu database không phải SQLite
  — chặn trường hợp chạy nhầm `pytest --ds=grocerly.settings`.
- **Thư viện test** nằm trong `grocerly/requirements-dev.txt` (kế thừa
  `requirements.txt`), không vào image production.

**Lý do.** Ưu tiên số một là không chạm vào hạ tầng TLCN (D-002) và chạy được trên
CI không có `.env` (P-10). Hai điều này đã kiểm chứng ngày 16/09/2026: chốt chặn
dừng đúng khi trỏ settings sang PostgreSQL; bộ test chạy xanh trên bản sao mã nguồn
không có `.env`. Rủi ro lệch SQLite/PostgreSQL được chấp nhận ở giai đoạn này; xem
lại khi dựng CI — có thể thêm một job chạy trên PostgreSQL.

**Hệ quả.**
- Chạy test: `cd grocerly && pytest`; kèm độ phủ: `pytest --cov`.
- Viết test phát hiện thêm ba chỗ lệch L-8, L-9, L-10 — ghi vào `COMMITMENT.md` §3.
- Khi sửa một lỗi L-x: gỡ `xfail` của test tương ứng **trong cùng commit sửa**.
- Cập nhật `AGENTS.md`/`CLAUDE.md` §6, §8, §9.

---

## D-019 · CI chạy trên GitHub Actions, dựng dần từng chặng theo backlog

- **Ngày:** 17/09/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** Gate G6 chặn TC2.6 ở 2,75/5 khi repo không có CI. Mức 5 cần pipeline
≥ 6 chặng (build → lint → test → quét secret → đóng gói → deploy) và lịch sử chạy
tích lũy theo thời gian (AGENTS.md §4c). Hiện chỉ có đủ điều kiện cho một phần: bộ
test đã chạy được không cần `.env` (D-018), nhưng chưa có linter (P-14), chưa cấu
hình gitleaks (P-15), chưa có hạ tầng KLTN để deploy (P-11, D-002).

**Phương án đã cân nhắc**

1. *Nền tảng CI*
   - (a) **GitHub Actions** — repo đã ở GitHub, không cần tài khoản thêm; miễn phí
     cho repo public, repo private có hạn mức phút chạy; kết quả gắn thẳng vào
     commit và PR, là minh chứng hội đồng xem được ngay.
   - (b) GitLab CI, CircleCI, Jenkins — phải mirror repo hoặc tự vận hành server;
     không đem lại gì thêm cho đồ án một người.
2. *Thời điểm dựng*
   - (a) Chờ đủ lint, quét secret, hạ tầng rồi dựng một lần đủ 6 chặng — mất vài
     tuần lịch sử chạy CI không back-fill được.
   - (b) Dựng ngay với các chặng đã làm được, mỗi việc P-14, P-15, P-11 xong thì
     thêm chặng tương ứng vào cùng file workflow.

**Quyết định.** Chọn 1(a), 2(b). File `.github/workflows/ci.yml`, chạy khi push lên
`develop`, `main` và khi mở PR vào `main`. Bản đầu gồm hai job:
- `twin-files` — so `AGENTS.md` với `CLAUDE.md` từ dòng 2 (thực hiện hệ quả của D-006).
- `test` — trên Python 3.12 (cùng bản với `Dockerfile`), với `grocerly.settings_test`:
  cài `requirements-dev.txt` (build) → `manage.py check` → `makemigrations --check
  --dry-run` (model đổi mà thiếu migration thì đỏ) → `pytest --cov` → ghi bảng độ phủ
  vào trang tóm tắt của lần chạy và lưu `coverage.xml` làm artifact (P-13).

Workflow chỉ có quyền đọc repo (`permissions: contents: read`) và không dùng secret
nào của repository.

**Lý do.** Lịch sử CI là minh chứng tích lũy; dựng sớm với 2 job chạy thật có giá
trị hơn một pipeline đủ chặng dựng muộn. Chưa thêm job PostgreSQL mà D-018 để ngỏ:
chưa có lỗi nào chỉ xảy ra trên PostgreSQL, thêm vào lúc này là thêm thứ phải giải
thích mà chưa cần — xem lại khi có hạ tầng KLTN (P-11).

**Hệ quả.**
- Chạy thử toàn bộ các bước trên bản sao sạch (không `.env`, Python 3.12) ngày
  17/09/2026: xanh, 43 passed + 5 xfailed, độ phủ 66%.
- Chặng kiểm tra migration phát hiện ngay model `CartOrder` lệch migration — xem D-020.
- Thêm chặng khi xong P-14 (lint), P-15 (gitleaks), P-11 (đóng gói image + deploy).
- Bật branch protection cho `main`, bắt buộc CI xanh (D-016) — SV thao tác trong
  phần cài đặt repo trên GitHub.
- Cập nhật `AGENTS.md`/`CLAUDE.md` §6, §8.

---

## D-020 · Thêm migration xóa cột `stripe_payment_intent` cho khớp model

- **Ngày:** 17/09/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** Chặng `makemigrations --check` của CI (D-019) báo model và migration
lệch nhau. Commit TLCN `51c4b96` (*Add VNPay payment integration*, 15/06/2026) bỏ
Stripe, xóa trường `stripe_payment_intent` khỏi model `CartOrder` nhưng không sinh
migration. Mọi database đã `migrate` vẫn còn cột này (kiểu chuỗi, cho phép `NULL`);
code không còn đọc hay ghi nó nên chưa gây lỗi.

**Phương án đã cân nhắc**
1. *Sinh migration `0005` xóa cột* — model và schema khớp lại; migration chỉ có tác
   dụng khi chạy `migrate`, nên không đụng database TLCN đang chạy. Đánh đổi: dữ liệu
   cũ trong cột (nếu có) mất khi migrate — không đáng kể vì Stripe đã bỏ.
2. *Thêm lại trường vào model* — giữ cột thừa của một cổng thanh toán không còn dùng.
3. *Bỏ chặng kiểm tra migration khỏi CI* — mất cơ chế phát hiện đúng loại lỗi này
   về sau.

**Quyết định.** Chọn 1. File `core/migrations/0005_remove_cartorder_stripe_payment_intent.py`
do `makemigrations` sinh, chạy với `grocerly.settings_test` (không kết nối database nào).

**Lý do.** Stripe đã được thay bằng VNPay từ TLCN; cột thừa là nợ kỹ thuật, và chặng
kiểm tra migration chỉ có ý nghĩa nếu nó xanh ngay từ lần chạy đầu.

**Hệ quả.**
- Chưa `migrate` lên database nào. Migration được áp khi dựng database KLTN (P-11);
  không chạy lên database TLCN (D-002).
- Không phải sửa đặc tả: `SRS.md` và `SDD.md` không nhắc tới trường này (đã kiểm
  17/09/2026).

---

## D-021 · Không lưu báo cáo tuần trong repo

- **Ngày:** 21/09/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** Mỗi tuần có hai bản báo cáo cùng nội dung: thư mục
`docs/weekly_report/` trong repo và bản đã nộp trên portal projects-fit.hcmute.edu.vn.
Bản trên portal mới là bản chính thức — có dấu thời gian nộp và có ý kiến GVHD ghi
ngay dưới đó. Rubric cũng đo tần suất báo cáo theo sổ theo dõi của GVHD, và chỉ đòi
repository có **đầy đủ lịch sử commit**, không đòi file báo cáo.

**Phương án đã cân nhắc**

1. *Giữ nguyên* — hai nguồn sự thật cho cùng một nội dung, phải đồng bộ tay mỗi tuần.
2. *Rút gọn từng file, vẫn commit* — ngắn hơn nhưng vẫn còn hai bản.
3. *Gitignore cả thư mục* — portal là bản duy nhất.

**Quyết định.** Chọn (3). Thêm `docs/weekly_report/` vào `.gitignore` và gỡ thư mục
khỏi vùng theo dõi. Thư mục vẫn dùng để soạn thảo trên máy, chỉ không commit; nội
dung cũ vẫn còn trong lịch sử Git.

**Lý do.** Rút gọn và làm sạch repo. Báo cáo đã nộp trên portal của trường rồi nên
giữ thêm một bản trong repo không thêm minh chứng nào, chỉ thêm việc đồng bộ.

**Hệ quả.**
- Lịch 15 tuần và hạn nộp từng tuần chuyển sang [`PLAN.md`](PLAN.md) §2.
- Quy ước viết văn bản nộp cho GVHD chuyển sang `AGENTS.md`/`CLAUDE.md` §3.
- Phần tóm tắt dán lên portal bỏ link "Báo cáo đầy đủ trên GitHub" — không còn
  file để trỏ tới, nên ô *Nội dung* phải tự đứng vững một mình.
- Tuần nào chỉ có mỗi việc viết báo cáo thì tuần đó không có commit. Rubric đòi
  ≥ 90% số tuần có commit cho Mức 5, nên vẫn phải có việc thật mỗi tuần.
- Đề cương KLTN (`DE_CUONG.md`) chuyển vào chính thư mục này cùng ngày, vì cùng một
  lý do: bản GVHD đọc là bản DOCX/PDF đã nộp trên portal, giữ thêm bản Markdown trong
  repo chỉ tạo ra nguồn thứ hai phải đồng bộ. [`COMMITMENT.md`](COMMITMENT.md) thì
  **ở lại** repo — §3 của nó định nghĩa các mã L-x mà test (`xfail`), `pytest.ini` và
  §8 của `AGENTS.md`/`CLAUDE.md` đang trỏ tới.
- Không ảnh hưởng D-001: đặc tả, kế hoạch và quyết định vẫn nằm trong repo.

---

## D-022 · Giá của giỏ hàng luôn đọc lại từ database, không tin giá trình duyệt gửi

- **Ngày:** 21/09/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** L-6 trong [`COMMITMENT.md`](COMMITMENT.md): trang sản phẩm gọi
`/add-to-cart/` kèm tham số `price`, và server lưu thẳng con số đó vào session.
`save_checkout_info` cộng tổng đơn hàng từ chính con số đó rồi gửi sang VNPay.
Khách sửa tham số trên URL là đặt được hàng với giá bất kỳ. Tiền lại tính bằng
`float`, trái với quy ước dùng `Decimal` của đồ án.

Không bỏ được tham số `price` khỏi request, vì cả trang sản phẩm lẫn trợ lý AI đều
đang gửi nó; giỏ hàng lại nằm trong session nên còn những session cũ đang mang giá
kiểu `float`.

**Phương án đã cân nhắc**

1. *Chỉ kiểm tra lúc tạo đơn* — so giá trong session với `Product.price`, lệch thì
   báo lỗi. Ít chạm code, nhưng giỏ hàng vẫn hiện giá sai cho tới lúc thanh toán,
   và phải nghĩ ra thông báo lỗi cho tình huống người dùng thật không bao giờ gặp.
2. *Bỏ hẳn giá khỏi session, cần thì truy vấn lại* — sạch nhất, nhưng template giỏ
   hàng và mini-cart đang đọc `item.price` từ session, nên phải sửa cả bốn view lẫn
   ba template.
3. *Giữ giá trong session nhưng coi nó là bản sao của database* — mỗi lần đụng tới
   giỏ thì ghi đè lại bằng giá hiện tại trong `Product`.

**Quyết định.** Chọn (3). Thêm `_refresh_cart(request)` trong `core/views.py`: hàm
này ghi đè giá của từng dòng giỏ bằng `Product.price`, bỏ dòng nào không còn sản
phẩm, và trả về tổng tiền kiểu `Decimal`. Bốn view giỏ hàng cùng
`save_checkout_info` đều gọi nó. `add_to_cart` tra sản phẩm theo `id`, không thấy
thì trả 404, và dựng dòng giỏ hoàn toàn từ bản ghi `Product` — tên, giá lẫn ảnh.
Sau đó `/add-to-cart/` chỉ còn nhận hai tham số: `id` và `qty`.

**Lý do.** Cách này bịt lỗ hổng ở đúng một chỗ thay vì rải kiểm tra khắp nơi: sau
khi `_refresh_cart` chạy thì mọi con số phía sau nó đã là giá của hệ thống, nên
`save_checkout_info` không cần biết gì về chuyện chống giả mạo. Nó cũng gộp luôn
bốn vòng lặp cộng tổng giống hệt nhau đang nằm rải trong `core/views.py`. Giá vẫn
nằm trong session nên template và JavaScript không phải sửa.

**Hệ quả.**
- Giá trong session đổi từ số `float` sang chuỗi thập phân, ví dụ `"25000.00"` —
  session lưu bằng JSON nên không chứa được `Decimal`. Bộ lọc `vnd`, `mul` và hàm
  `formatVnd` đều đã nhận chuỗi, nên giao diện không đổi; session cũ tự chuẩn hóa
  ở lần đụng tới giỏ kế tiếp.
- Sản phẩm bị xóa mềm hoặc gỡ bán trong lúc khách còn để trong giỏ thì dòng đó biến
  mất khỏi giỏ. Đây là hành vi mới với người dùng — đã ghi vào [`SRS.md`](SRS.md) §6.1.
- Hai đoạn JavaScript gọi `/add-to-cart/` trong `partials/base.html` (nút Thêm vào
  giỏ và nút xác nhận của trợ lý AI) bỏ gửi `price`, `title`, `pid`, `image` — server
  không đọc tới nữa. Kéo theo đó, bốn `<input type="hidden">` chỉ tồn tại để nuôi
  đoạn JS này được xóa khỏi 5 template (`index.html`, `product-detail.html`,
  `wishlist.html`, `async/product-list.html`, `async/wishlist-list.html`); hai input
  còn lại là `product-id-` và `product-quantity-`. Xóa luôn đoạn chuẩn hóa chuỗi giá
  kiểu `120.000` và mấy dòng `console.log` trong handler, vì không còn giá để gửi.
- `safe_float` giờ chỉ còn `safe_int` gọi tới. Giữ nguyên vì nó vẫn là chỗ xử lý
  chuỗi số kiểu `120.000` gửi lên từ trình duyệt.
- L-7 (không kiểm tồn kho) sẽ sửa ngay trong `_refresh_cart` — cùng một chỗ đã nắm
  sẵn cả dòng giỏ lẫn bản ghi `Product`.

---

## D-023 · Chỉ VNPay mới xác nhận được đơn đã thanh toán

- **Ngày:** 21/09/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** L-8 trong [`COMMITMENT.md`](COMMITMENT.md): `payment_completed_view`
tự đặt `paid_status = True` cho mọi đơn `online` còn chưa thanh toán. Đây là trang
mà `vnpay_return` chuyển tới sau khi thanh toán xong, nhưng nó không kiểm tra gì
cả — khách đặt hàng xong rồi mở thẳng `/payment-completed/<oid>/` là đơn thành đã
thanh toán mà chưa trả đồng nào. Cùng kiểu lỗi với L-6: tin vào thứ trình duyệt
gửi lên thay vì tin vào nguồn dữ liệu của hệ thống.

Hai chỗ đổi `paid_status` một cách hợp lệ là `vnpay_return` và `vnpay_ipn`, cả hai
đều gọi `validate_response` để kiểm chữ ký HMAC trước.

**Phương án đã cân nhắc**

1. *Chỉ bỏ hai dòng gán `paid_status`* — đúng phần lỗ hổng, nhưng template
   `payment-completed.html` vẫn in "Payment Completed" cho mọi đơn không phải COD,
   nên đơn chưa trả tiền vẫn được báo là thanh toán xong.
2. *Bỏ hai dòng gán, rồi sửa template hiển thị theo `paid_status`* — thành ba trạng
   thái phải viết chữ cho cả hai bản dịch, trong khi đơn chưa thanh toán thì việc
   cần làm là quay lại trả tiền chứ không phải đọc thông báo.
3. *Bỏ hai dòng gán, và đưa đơn online chưa thanh toán về trang thanh toán.*

**Quyết định.** Chọn (3). `payment_completed_view` không còn ghi vào `paid_status`;
đơn `online` mà `paid_status` còn `False` thì view đẩy về `core:checkout` kèm
`messages.warning` nhắc thanh toán. Đơn COD vẫn vào được trang hoàn tất với
`paid_status = False`, vì COD trả tiền khi nhận hàng.

**Lý do.** Cách này để việc xác nhận thanh toán nằm đúng ở hai view đã kiểm chữ ký,
đúng như mô tả luồng VNPay trong [`SDD.md`](SDD.md). Nó cũng không đẻ thêm màn hình
mới: `core:checkout` sẵn có nút thanh toán lại, và bản thân view đó đã tự đẩy đơn
đã thanh toán ngược về trang hoàn tất nên không có vòng lặp chuyển hướng.

**Hệ quả.**
- Đơn online chưa thanh toán không còn bị xóa giỏ hàng trong session, vì view thoát
  ra trước đoạn dọn session. Khách bỏ dở lần thanh toán vẫn giữ nguyên giỏ.
- Test `test_payment_completed_page_does_not_mark_unpaid_order_as_paid` đã gỡ
  `xfail`; thêm hai test cho hai lối vào hợp lệ của trang này — đơn online đã được
  VNPay xác nhận, và đơn COD chưa thanh toán.
- `vnpay_ipn` vẫn trả `RspCode 00` cho giao dịch thất bại. Đây là chỗ đáng xem lại
  nhưng không thuộc L-8, chưa sửa trong lần này.

---

## D-024 · Giỏ hàng hạ số lượng xuống bằng tồn kho thay vì từ chối

- **Ngày:** 21/09/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** L-7 trong [`COMMITMENT.md`](COMMITMENT.md): `add_to_cart`,
`update_cart` và `save_checkout_info` đều nhận số lượng từ tham số của request mà
không đối chiếu với `Product.stock_count`. Trang sản phẩm chỉ đặt `min="1"` cho ô
nhập, không có chặn trên, nên khách gõ hay sửa URL là đặt được 999 hộp sữa trong
khi kho còn 10. `SRS.md` §6.1 đã ghi ràng buộc này từ thời TLCN, code chưa làm.

Sau D-022, `_refresh_cart` là chỗ duy nhất viết lại từng dòng giỏ theo dữ liệu
trong database, nên việc kiểm tra tồn kho đặt ở đó là gọn nhất.

**Phương án đã cân nhắc**

1. *Trả lỗi và giữ nguyên giỏ* — đúng nghĩa "báo lỗi" mà đặc tả TLCN viết, nhưng
   `add_to_cart` và `update_cart` trả JSON cho AJAX, JavaScript hiện chỉ đọc
   `totalcartitems` và phần HTML kèm theo, nên muốn khách thấy lỗi thì phải sửa
   cả ba chỗ JavaScript trong `base.html`.
2. *Chặn trên ở ô nhập số lượng (`max`)* — dễ, nhưng đó chỉ là ràng buộc phía
   trình duyệt, đúng loại ràng buộc mà L-6 vừa cho thấy là vô nghĩa.
3. *Giữ chỗ tồn kho khi khách bỏ vào giỏ* — đúng nhất về nghiệp vụ, nhưng phải có
   thời hạn giữ chỗ, có việc chạy nền trả hàng về kho; quá tầm một lỗi cần sửa.
4. *Hạ số lượng xuống đúng bằng tồn kho ở `_refresh_cart` và báo cho khách.*

**Quyết định.** Chọn (4). `_refresh_cart` đọc luôn `stock_count` cùng với giá: dòng
nào xin nhiều hơn tồn kho thì bị hạ xuống bằng tồn kho kèm `messages.warning`; sản
phẩm hết sạch hàng thì dòng đó rời khỏi giỏ, giống cách xử lý sản phẩm bị gỡ bán.
`add_to_cart` gọi `_refresh_cart` trước khi trả JSON nên số lượng gửi về cho trang
là số đã hạ.

**Lý do.** Một chỗ kiểm tra duy nhất phủ cả ba lối vào — thêm vào giỏ, sửa số
lượng, tạo đơn — nên không có lối nào sót, và cũng không phải sửa JavaScript.
Với khách, hạ số lượng dễ hiểu hơn là báo lỗi rồi bắt tự nhập lại: giỏ hiện ra
con số mua được thật. Chỗ lệch với chữ "báo lỗi" trong đặc tả TLCN đã sửa lại ở
`SRS.md` §6.1 cho khớp hành vi này.

**Hệ quả.**
- Việc kiểm tra chạy lại mỗi lần mở giỏ hay trang thanh toán, nên tồn kho tụt sau
  lúc khách bỏ vào giỏ thì đơn tạo ra vẫn không vượt kho.
- Hệ thống *không* giữ chỗ tồn kho: hai khách cùng mua nốt món cuối thì người bấm
  thanh toán sau bị hạ số lượng. Chấp nhận, ghi lại ở đây để nói được khi bảo vệ.
- Test `test_add_to_cart_does_not_keep_quantity_above_stock` đã gỡ `xfail`; thêm
  bốn test ca biên (số lượng đúng bằng tồn kho, sửa số lượng vượt kho, tổng tiền
  của giỏ, dòng hết hàng bị bỏ) và một test cho lúc tạo đơn.

## D-025 · Trợ lý AI và API dùng đúng điều kiện hiển thị của cửa hàng

- **Ngày:** 22/09/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** L-9 và L-10 trong [`COMMITMENT.md`](COMMITMENT.md). Model `Product`
mang tới ba cột nghe như nhau: `product_status` (`in_review` / `published` /
`disabled`), và hai cờ boolean `status`, `in_stock`. Các trang cửa hàng trong
`core/views.py` lọc theo đúng một điều kiện `product_status='published'`. Trong
khi đó `store_api/views.py` — công cụ `search_products`, `get_bestsellers` và API
`/api/v1/products/` — lọc theo `status=True, in_stock=True` và không đụng tới
`product_status`. Hệ quả: sản phẩm quản trị viên đã gỡ bán biến mất khỏi cửa hàng
nhưng trợ lý AI vẫn tìm thấy, vẫn báo giá và vẫn đề nghị thêm vào giỏ (L-10).

Đọc kỹ thì hai cờ đó **không có chỗ nào ghi**: form thêm/sửa sản phẩm của nhân
viên (`useradmin/forms.py`) không liệt kê chúng, không view nào gán, `ProductAdmin`
cũng không đưa vào `list_display`. Chúng luôn giữ giá trị mặc định `True` trên mọi
sản phẩm, nên điều kiện lọc kia thực chất không lọc gì cả. Cái cửa hàng thật sự
cập nhật là `product_status` và `stock_count`.

Cùng chỗ này còn L-9: nhánh `request_add_to_cart` trong `ai_chat` tìm sản phẩm
bằng `Product.objects.filter(p_id=...)` trần, không hỏi tồn kho, nên AI đề nghị
thêm cả món đã hết hàng — trái với ràng buộc UC-17 đã viết trong `SRS.md` §6.1 từ
thời TLCN.

**Phương án đã cân nhắc**

1. *Thêm `product_status='published'` vào ba câu truy vấn, giữ nguyên hai cờ cũ* —
   sửa nhanh nhất, nhưng để lại hai cột trông như cờ hiển thị mà không ai ghi:
   người đọc sau vẫn có thể tin vào chúng và đặt lại đúng cái bẫy này.
2. *Xóa hẳn hai cột khỏi model* — sạch nhất, nhưng là thay đổi schema kèm
   migration, và `in_stock` đang nằm trong `ProductSerializer` trả ra cho API.
   Quá tầm một lỗi cần sửa.
3. *Cho cửa hàng đọc thêm `status` để hai bên bằng nhau* — làm hai bên giống nhau
   bằng cách hạ cửa hàng xuống, thêm một điều kiện vô nghĩa vào mười câu truy vấn.
4. *Đặt điều kiện hiển thị vào một chỗ dùng chung trong `store_api`, dựa trên
   `product_status` và `stock_count`; ghi chú hai cờ cũ là không dùng.*

**Quyết định.** Chọn (4). `store_api/views.py` có hai hàm nhỏ:
`published_products()` trả về `product_status='published'` — đúng câu hỏi mà các
trang cửa hàng hỏi — và `buyable_products()` lọc thêm `stock_count__gt=0`. Công cụ
tìm kiếm, công cụ hàng bán chạy và API sản phẩm dùng `buyable_products()`. Nhánh
`request_add_to_cart` dùng `published_products()`, rồi tách hai trường hợp: không
tìm thấy thì trả `Product not found` cho Gemini như cũ, tồn kho bằng 0 thì trả
`Product is out of stock` để AI nói đúng lý do thay vì bịa (L-9). Hai cờ `status`
và `in_stock` giữ nguyên trong database nhưng không còn chỗ nào đọc; đã ghi chú
ngay tại `core/models.py` rằng chúng là di sản TLCN không ai ghi.

**Lý do.** Cùng một câu hỏi — *khách có được thấy sản phẩm này không* — thì phải
hỏi bằng cùng một cột, nếu không sẽ lại lệch ở lần sửa sau. Đặt tên hàm theo nghĩa
nghiệp vụ (`published_products`, `buyable_products`) khiến ba chỗ gọi đọc được
thành câu tiếng Anh và không còn ai phải nhớ cờ nào là cờ thật. Không xóa cột vì
việc đó không cần thiết để bịt lỗ hổng, còn ghi chú tại model thì đủ để người đọc
sau không rơi vào bẫy cũ.

**Hệ quả.**
- Sản phẩm ở trạng thái `in_review` từ nay không lọt ra API công khai nữa — trước
  đây lọt, vì `status` mặc định `True`. Đây là thay đổi hành vi thấy được, đã ghi
  vào `SRS.md` §6.1.
- Công cụ tìm kiếm của AI cũng bỏ qua sản phẩm hết hàng, giữ nguyên ý định của
  điều kiện `in_stock=True` cũ nhưng đọc `stock_count` là cột được cập nhật thật.
  Đổi lại, AI không trả lời được câu "món này còn hàng không" cho món đã hết —
  nó báo không tìm thấy. Chấp nhận, ghi lại ở đây để nói được khi bảo vệ.
- AI không kiểm tra số lượng khách xin so với tồn kho, chỉ kiểm tra còn hàng hay
  không. Giỏ hàng đã hạ số lượng xuống bằng tồn kho lúc khách bấm xác nhận
  (D-024), nên thêm một chỗ kiểm tra nữa ở đây là thừa.
- Hai test `test_search_tool_does_not_return_product_hidden_from_store` và
  `test_ai_add_to_cart_refuses_out_of_stock_product` đã gỡ `xfail` — bộ test không
  còn `xfail` nào. Thêm sáu test: hàng bán chạy và thêm vào giỏ với sản phẩm đã gỡ
  bán, lý do trả về cho Gemini, và bốn test cho `/api/v1/products/` trong file mới
  `store_api/tests/test_product_api.py`.
- Hai test cũ phải sửa dữ liệu đầu vào: chúng tạo sản phẩm mà không đặt
  `product_status`, tức để mặc định `in_review`, nên trước đây vẫn tìm thấy được.
  Chính chỗ đó cho thấy điều kiện lọc cũ hở tới mức nào.


## D-026 · Đơn đã giao là điểm dừng của luồng trạng thái

- **Ngày:** 23/09/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** L-5 trong [`COMMITMENT.md`](COMMITMENT.md): `change_order_status`
trong `useradmin/views.py` ghi thẳng giá trị nhân viên gửi lên vào
`order.product_status`, không hỏi trạng thái hiện tại là gì. `SRS.md` §6.1 đã ghi
từ thời TLCN rằng đơn đã `Delivered` không đổi được trạng thái nữa; code chưa làm.

Hậu quả nặng hơn một dòng lịch sử bị viết lại: nhánh trừ tồn kho chạy mỗi lần
trạng thái chuyển sang `shipped` từ một trạng thái khác, nên đưa đơn từ `delivered`
về `shipped` là trừ tiếp số lượng đó lần nữa. Lặp lại vài lần là tồn kho về 0 trong
khi hàng vẫn nằm trong kho.

Viết test cho chỗ này thì lộ thêm một đường vào nữa: ô chọn trạng thái trong
`templates/useradmin/order_detail.html` có dòng nhắc đầu tiên là
`<option value="pending">`, mà `pending` không nằm trong `STATUS_CHOICES`. Nhân
viên bấm Save khi chưa chọn gì là đơn rơi vào trạng thái không có trong hệ thống:
trang đơn hàng không lọc ra nữa, khách cũng không tra được.

**Phương án đã cân nhắc**

1. *Chỉ bỏ `disabled` cho ô chọn phía giao diện* — giấu được nút, nhưng view vẫn
   nhận mọi POST. Đúng loại ràng buộc chỉ-ở-trình-duyệt mà L-6 vừa cho thấy là vô
   nghĩa.
2. *Viết một bảng chuyển trạng thái đầy đủ* (processing → shipped → delivered,
   cấm mọi chiều ngược) — chặt chẽ nhất, nhưng nghiệp vụ thật có lúc phải lùi
   `shipped` về `processing` vì giao hụt, và chưa ai chốt những lối lùi nào được
   phép. Cấm hết bây giờ là quyết thay người dùng.

   > *Ghi chú 30/09/2026:* lối lùi để ngỏ ở đây làm tồn kho bị trừ hai lần (L-11).
   > SV đã chốt cấm mọi chiều ngược, tức chính phương án này - xem D-032.
3. *Chặn đúng hai điều kiện ở máy chủ: trạng thái gửi lên phải thuộc
   `STATUS_CHOICES`, và đơn đã `delivered` thì không đổi nữa.*

**Quyết định.** Chọn (3). `change_order_status` kiểm tra hai điều kiện đó trước
mọi việc khác, sai thì báo `messages.error` và quay về trang chi tiết đơn mà không
ghi gì. Dòng nhắc trong ô chọn đổi sang `value=""` để nó không còn là một trạng
thái gửi được.

**Lý do.** Hai điều kiện này là phần ai cũng đồng ý, không cần hỏi thêm: `delivered`
là điểm dừng thì đặc tả đã viết sẵn, còn trạng thái ngoài `STATUS_CHOICES` thì không
ai muốn có trong database. Những lối lùi còn lại để nguyên vì chưa có căn cứ nghiệp
vụ để cấm. Chặn ở view chứ không ở template vì view là chỗ duy nhất mọi đường đi
đều phải qua.

**Hệ quả.**
- Nhân viên lỡ đánh dấu giao xong một đơn thì không tự sửa được nữa, phải nhờ
  quản trị viên đổi trong Django admin. Đúng ý định của đặc tả, nhưng là một ràng
  buộc mới với người dùng nên ghi lại ở đây.
- Đơn COD chuyển sang `delivered` vẫn được đánh dấu đã thanh toán như cũ; chỉ lần
  đầu tiên, vì sau đó không đổi trạng thái được nữa.
- Thư mục test đầu tiên cho `useradmin` (`useradmin/tests/`) với sáu test, trong đó
  ba ca âm. Đây là module có độ phủ thấp nhất (21% ở lần đo 16/09/2026).
- Chưa đụng tới một chỗ yếu khác của chính hàm này: nó tìm sản phẩm để trừ kho
  bằng `Product.objects.filter(title=item.item)`, tức so theo tên. Đổi tên sản phẩm
  là đơn cũ không tìm ra nữa. Ghi lại để không quên, chưa sửa vì đó là thay đổi
  mô hình dữ liệu chứ không phải một chỗ chặn thiếu.

## D-027 · Chỉ khách đã nhận sản phẩm mới đánh giá được

- **Ngày:** 23/09/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** L-3 trong [`COMMITMENT.md`](COMMITMENT.md): `ajax_add_review` tạo
`ProductReview` từ `request.user` và `request.POST` mà không kiểm tra gì cả — không
hỏi đã đăng nhập chưa, không hỏi đã mua hàng chưa, cũng không hỏi đã đánh giá lần
nào chưa. Toàn bộ phần chặn nằm ở template: `product-detail.html` chỉ hiện biểu
mẫu khi `make_review` đúng, mà `make_review` lại chỉ đếm xem người này đã đánh giá
sản phẩm ấy chưa. Bất kỳ ai gửi thẳng POST tới `/ajax-add-review/<id>/` đều ghi
được đánh giá, bao nhiêu lần cũng được. `SRS.md` §6.1 (UC-14) ghi rõ chỉ đánh giá
được sản phẩm đã mua.

`request.user` với khách vãng lai là `AnonymousUser`, không lưu vào `ForeignKey`
được, nên trước đây lỗi này hiện ra thành lỗi 500 chứ không phải một lời từ chối.

**Phương án đã cân nhắc**

1. *Chỉ thêm `@login_required`* — bịt được lỗi 500, nhưng ai có tài khoản vẫn đánh
   giá được mọi sản phẩm, đúng phần đặc tả muốn cấm.
2. *Lưu cờ `đã mua` lên chính `ProductReview`* — nhanh khi hiển thị, nhưng thêm một
   cột phải tự giữ đồng bộ, đúng loại dữ liệu trùng mà L-10 vừa cho thấy hậu quả.
3. *Hỏi thẳng `CartOrderItem` mỗi lần: khách này có đơn nào chứa sản phẩm này đã
   rời kho chưa.*

**Quyết định.** Chọn (3). `core/views.py` có thêm hàm `has_received_product(user,
product)` trả về đúng câu hỏi đó. `ajax_add_review` có `@login_required`, rồi lần
lượt từ chối ba trường hợp: chưa nhận hàng (403), đã đánh giá rồi (403), dữ liệu
không hợp lệ (400, qua `ProductReviewForm` thay cho `request.POST['review']` đọc
trực tiếp). `product_detail_view` dùng chính hàm đó cho `make_review`, nên giao
diện và máy chủ nói cùng một điều kiện.

**Lý do.** Đơn hàng là nguồn sự thật sẵn có, không cần dựng thêm dữ liệu để trả lời
câu hỏi này. Để giao diện và view dùng chung một hàm thì không xảy ra cảnh nút bị
giấu nhưng POST vẫn qua, hoặc ngược lại. Dùng `ProductReviewForm` để kiểm tra dữ
liệu vì form ấy đã có sẵn và đang được dùng để vẽ chính biểu mẫu đó.

**Hệ quả.**
- Đặc tả TLCN viết điều kiện là đơn ở trạng thái `Shipped`. Làm đúng như vậy thì
  khách nhận được hàng rồi (đơn sang `Delivered`) lại mất quyền đánh giá — vô lý.
  Nhận cả hai trạng thái và sửa lại câu đặc tả (`SRS.md` §6.1, ghi ở `PLAN.md` §6).
- Những đánh giá cũ do người chưa mua viết vẫn nằm trong database; quyết định này
  chỉ chặn từ nay. Dữ liệu KLTN sẽ dựng lại trên hạ tầng riêng (D-002) nên không
  viết migration dọn dẹp.
- Việc đối chiếu dòng đơn theo `item` (tên sản phẩm) kế thừa cách `CartOrderItem`
  lưu dữ liệu: nó không có khóa ngoại tới `Product`. Đổi tên sản phẩm thì khách mua
  trước đó không đánh giá được nữa — cùng một điểm yếu đã ghi ở D-026.
- Thêm `core/tests/test_reviews.py` với chín test, sáu trong đó là ca âm.


## D-028 · Bỏ bước duyệt sản phẩm và bỏ CRUD đánh giá khỏi đặc tả

- **Ngày:** 23/09/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** Hai chỗ lệch cuối cùng trong [`COMMITMENT.md`](COMMITMENT.md) §3, cả
hai đều là đặc tả mô tả một sản phẩm rộng hơn cái đã làm, chứ không phải code thiếu
chỗ chặn:

- **L-2:** đặc tả viết sản phẩm do người bán tạo nằm ở `in_review` cho tới khi Admin
  duyệt. `add_product` trong `useradmin/views.py` gán thẳng `published`.
- **L-4:** đặc tả gọi UC-14 là đánh giá *CRUD*. Khách chỉ tạo được; sửa và xóa chỉ
  làm được trong Django admin.

Cả hai câu đều là dấu vết của mô hình nhiều người bán mà D-015 đã bỏ: bước duyệt
sinh ra để cửa hàng kiểm soát hàng của người bán bên ngoài.

**Phương án đã cân nhắc**

1. *Sửa code cho khớp đặc tả* — thêm luồng duyệt sản phẩm và màn hình sửa/xóa đánh
   giá cho khách. Đây là làm tính năng mới, trái D-008, và bước duyệt thì chính
   nhân viên cửa hàng duyệt hàng của chính mình — không có nghĩa nghiệp vụ.
2. *Để nguyên, ghi là hạn chế* — nhưng khi bảo vệ thì hội đồng đọc đặc tả rồi đối
   chiếu mã nguồn, hai chỗ này sẽ hiện ra thành chức năng cam kết mà không chạy.
3. *Sửa đặc tả cho khớp mô hình một nhà bán.*

**Quyết định.** Chọn (3) cho cả hai. `SRS.md` §6.1 viết lại UC-19/UC-24: sản phẩm
nhân viên tạo hiển thị ngay, Admin vẫn ẩn hoặc gỡ bán được; FR-A-02 bỏ chữ
"Duyệt". UC-14 bỏ chữ "(CRUD)" ở bảng use case và thêm một ràng buộc: khách tạo đánh
giá, quản trị viên kiểm duyệt.

**Lý do.** Hai câu đặc tả này mô tả một sản phẩm khác với sản phẩm đã chốt ở D-015,
không phải mô tả một lỗ hổng. Giữ chúng là tự đặt thêm hai chức năng vào mẫu số của
TC2.2 mà không định làm. Khác với L-3 và L-5 vừa sửa bằng code: hai lỗi ấy là quy
tắc nghiệp vụ đúng mà code bỏ qua, còn hai chỗ này là quy tắc không còn áp dụng.

**Hệ quả.**
- §3 của `COMMITMENT.md` không còn dòng nào ở trạng thái chờ chốt; bản cam kết sẵn
  sàng cho phần metric (P-03).
- Không có test mới đi kèm: không có hành vi nào đổi. Ghi hai lần sửa đặc tả vào
  `PLAN.md` §6 như mọi lần sửa khác.
- Trạng thái `in_review` vẫn còn trong `STATUS` của `Product` và vẫn đặt tay được
  trong Django admin; đặc tả chỉ bỏ chỗ nói rằng đó là trạng thái **mặc định bắt
  buộc** của sản phẩm mới.


## D-029 · Ruff làm cả linter lẫn công cụ phân tích tĩnh, bộ luật ghi rõ trong `ruff.toml`

- **Ngày:** 24/09/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** TC2.4 Mức 5 đòi "0 lỗi lint còn tồn" theo một coding convention đã
công bố, và phân tích tĩnh "(SonarQube/SpotBugs/ESLint/Pylint…)" báo 0 issue
Blocker/Critical, trùng lặp ≤ 3%. TC2.6 Mức 5 đòi pipeline có chặng lint/phân tích
tĩnh. Repo chưa có công cụ nào (P-14).

**Phương án đã cân nhắc**

1. *Linter*
   - (a) Pylint kèm pylint-django - rubric có nêu tên, nhưng chậm, nhiều cảnh báo
     về kiểu dáng khi gặp code Django, và phải cài cả Django thì plugin mới chạy.
   - (b) Flake8 cộng các plugin bugbear, bandit, django - mỗi nhóm luật là một gói
     phải ghim phiên bản riêng.
   - (c) Ruff - một gói duy nhất, có sẵn luật của pyflakes, pycodestyle, bugbear,
     bandit, flake8-django và một phần luật của Pylint; chạy toàn repo chưa tới một
     giây, không cần Django.
2. *Bộ luật*
   - (a) Để mặc định. Bản 0.16 đã nới mặc định ra thêm RUF, UP, SIM, PERF... chạy
     ra 93 lỗi, phần lớn là kiểu dáng; và mặc định đổi theo phiên bản, nên nâng
     Ruff là kết quả CI tự đổi.
   - (b) Ghi rõ từng nhóm trong file cấu hình.
3. *Nguồn của con số Blocker/Critical*
   - (a) SonarCloud - ra đúng hai con số rubric gọi tên, nhưng thêm một dịch vụ
     ngoài, cần tài khoản và token.
   - (b) Pylint chỉ bật loại E và F, coi đó là Blocker/Critical - thêm một công cụ
     nữa, và phải nạp Django qua pylint-django thì mới không báo lỗi giả hàng loạt.
   - (c) Để AI rà code rồi tự xếp mức - hai lần rà có thể ra hai kết quả khác nhau,
     còn mức do AI tự đặt nên hội đồng hỏi thì không có căn cứ để trả lời.
   - (d) Dùng luôn Ruff, quy định nhóm luật nào tính là Blocker/Critical.

**Quyết định.** Chọn 1(c), 2(b), 3(d). `grocerly/ruff.toml` bật bốn nhóm: lỗi thật
của pyflakes/pycodestyle (`E4`, `E7`, `E9`, `F`), bugbear (`B`), flake8-django
(`DJ`) và bandit (`S`). Bỏ `DJ001`. Test được dùng `assert` và mật khẩu giả,
`settings_test.py` được giữ khóa giả. Ruff ghim `0.16.8` trong `requirements-dev.txt`;
CI có job `lint` riêng, đọc phiên bản từ đúng file đó.

Ruff không có mức nghiêm trọng: kiểm trên bản 0.16.8, mọi issue đều mang
`severity: error`, kể cả khi bật toàn bộ luật. Vì vậy nhóm luật nào tính là
Blocker/Critical do đồ án tự quy định, theo định nghĩa severity của SonarQube:
Blocker là lỗi nhiều khả năng làm hỏng ứng dụng khi chạy thật, Critical là lỗi ít
khả năng hơn hoặc là lỗ hổng bảo mật. Danh sách luật cụ thể ghi ở bản cam kết
(`COMMITMENT.md` §5, P-03) và chỉ được lấy trong các nhóm đã bật ở trên.

**Lý do.** Chỉ chọn nhóm bắt được lỗi thật hoặc lỗ hổng. Nhóm thuần kiểu dáng thì
chưa bật: độ dài dòng (`E501`) ra 192 lỗi, thứ tự import (`I`) ra 29 - sửa chúng là
một diff lớn trên code TLCN mà không đổi hành vi nào. `DJ001` (`CharField` có
`null=True`, 24 chỗ) bỏ qua vì sửa nó là đổi schema và dữ liệu đang lưu, không còn
là việc của lint. Nhóm `PLE` (phần luật loại E của Pylint mà Ruff có) cũng chưa bật:
chạy thử ra 0 lỗi, còn lỗi làm code hỏng khi chạy thì `F` và `E9` đã bắt.

Con số Blocker/Critical cũng lấy từ Ruff vì rubric không định nghĩa hai mức này, và
chính các công cụ nó nêu tên cũng không có thang đó: ESLint chỉ có error và warn,
Pylint có C/R/W/E/F. Chọn công cụ nào trong danh sách thì cũng phải tự quy đổi. Bản
cam kết ở Bước 3 là chỗ ghi cách quy đổi, cũng là nơi Mục 5 cho sinh viên và GVHD
điều chỉnh ngưỡng. Ruff đã chạy sẵn trong CI, thêm một công cụ chỉ để ra con số này
là thừa.

**Hệ quả.**
- Lần chạy đầu 24/09/2026: 30 lỗi trên khoảng 4.200 dòng Python không tính
  migration, tức khoảng 7 lỗi trên 1000 dòng - ngang Mức 3 của TC2.4. 13 lỗi Ruff tự
  sửa được bằng `--fix` (import thừa), 17 lỗi phải sửa tay. Job `lint` đỏ cho tới
  khi sửa hết, nên phải sửa xong rồi mới đẩy lên.
- Sửa hết 30 lỗi cùng ngày; ruff giờ báo 0. Hai chỗ đổi hành vi. `order_image`, ảnh
  của dòng đơn trong trang admin, chuyển sang `format_html` nên chuỗi lưu trong đơn
  được escape - trước D-022 chuỗi này do trình duyệt gửi lên - và bỏ tiền tố
  `/media/` thừa: chuỗi vốn đã là URL đầy đủ, nên ảnh đã hỏng từ thời TLCN. Trang
  đăng nhập chỉ bắt `User.DoesNotExist`, lỗi khác không còn bị báo thành "email
  không tồn tại". Thêm `core/tests/test_admin_display.py`, hai test đỏ trên code cũ.
- `settings.py` bỏ ba dòng import `cloudinary`: gói này đã được nạp qua
  `INSTALLED_APPS`, và storage tự import `cloudinary.uploader`. Chạy thử chế độ
  Cloudinary với khóa giả, trên bản clone không có `.env`, vẫn dựng được URL ảnh.
- Job `lint` đòi 0 lỗi trên mọi luật đã bật, nên CI xanh cũng là 0 issue
  Blocker/Critical theo cách quy định trên.
- Ruff không có các luật Pylint cần suy luận kiểu, ví dụ `no-member`. Hội đồng hỏi
  Ruff có thay được Pylint không thì đây là phần không thay được.
- Ruff không đo tỉ lệ mã trùng lặp; phần này dùng jscpd (D-031).
- Ruff không bắt `@csrf_exempt`: hai view của nhân viên, `update_stock` và
  `change_order_status`, đang được miễn kiểm tra CSRF. Ghi lại để xử lý riêng.


## D-030 · Quét secret bằng gitleaks trên toàn bộ lịch sử Git ở mỗi lần CI chạy

- **Ngày:** 24/09/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** TC2.4 Mức 5 đòi "0 secret lộ trong repository (kiểm chứng bằng công
cụ quét)", hồ sơ số 7 ở Mục 8 cần báo cáo quét secret, TC2.6 Mức 5 cần chặng quét
bảo mật. Rà soát ngày 10/09/2026 thấy repo sạch, nhưng đó là rà bằng tay, chưa có
báo cáo của công cụ nào (P-15).

**Phương án đã cân nhắc**

1. *Công cụ*
   - (a) gitleaks - một file chạy, quét được cả lịch sử Git, có chế độ che giá trị
     secret trong log.
   - (b) TruffleHog - điểm mạnh là thử key có còn sống không bằng cách gọi thẳng
     dịch vụ, tức là gửi key ra ngoài; nặng hơn mức một repo nhỏ cần.
   - (c) Secret scanning có sẵn của GitHub - bật trong cài đặt repo, nhưng không để
     lại báo cáo gắn với từng lần chạy CI.
2. *Cách đưa vào CI*
   - (a) `gitleaks-action` - gọn, nhưng khi push hay mở PR thì chỉ quét các commit
     mới của lần đó.
   - (b) Tải bản phát hành đã ghim, so SHA-256, rồi gọi thẳng `gitleaks git`.

**Quyết định.** Chọn 1(a), 2(b). Job `secret-scan` checkout toàn bộ lịch sử
(`fetch-depth: 0`), tải gitleaks 8.30.1, so checksum, chạy `gitleaks git --redact`,
lưu `gitleaks-report.json` làm artifact và ghi số phát hiện vào trang tóm tắt. Có
phát hiện là job đỏ.

**Lý do.** Quét lại cả lịch sử ở mỗi lần chạy vì minh chứng cần là "cả repository
sạch", không phải "commit tuần này sạch", mà repo này quét hết chỉ mất khoảng một
giây. So checksum để job không chạy một file đã bị tráo trên đường tải.

**Hệ quả.**
- Chạy thử 24/09/2026 trên bản clone mới từ `origin`: 169 commit, 0 phát hiện, báo
  cáo là `[]`.
- Chạy trên repo ở máy thì ra 2 phát hiện: hằng `PASSWORD` dùng để tạo user giả
  trong hai file test cũ, thuộc tag `kltn-archive-2026-09-10`. Tag này chỉ có ở
  remote `tlcn`, không có trên `origin`, nên CI không thấy. Đó không phải secret
  thật, và vì CI không gặp nên không thêm `.gitleaksignore`.
- Nâng gitleaks thì đổi cả `GITLEAKS_VERSION` lẫn `GITLEAKS_SHA256` trong `ci.yml`.
- Chặng "quét bảo mật/phụ thuộc" của TC2.6 mới có nửa secret; nửa kiểm tra thư
  viện có lỗ hổng đã biết thì chưa làm.


## D-031 · Đo tỉ lệ trùng lặp bằng jscpd, trên mã Python của ứng dụng

- **Ngày:** 24/09/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** TC2.4 cần tỉ lệ mã trùng lặp: Mức 5 ≤ 3%, Mức 4 ≤ 5%, Mức 3 ≤ 10%.
Ruff không đo con số này (D-029), nên cần thêm một công cụ và phải chốt đo trên
phần nào của repo.

**Phương án đã cân nhắc**

1. *Công cụ*
   - (a) `symilar` đi kèm Pylint - cài bằng pip, có in phần trăm. Nhưng nó chỉ so
     các file với nhau: chạy thử một file chứa một khối chép y hệt, symilar báo 0%.
     Trên repo này nó cũng báo 0%, trong khi cả ba khối trùng thật đều nằm trong
     cùng một file.
   - (b) SonarCloud - cần tài khoản và token, đã loại ở D-029.
   - (c) jscpd - so theo token, bắt cả trùng trong một file lẫn giữa các file. Bản 5
     là file chạy viết bằng Rust, phát hành cả trên PyPI nên cài bằng pip như Ruff,
     không cần Node.
2. *Phạm vi*
   - (a) Toàn bộ `grocerly/`. Template HTML chiếm 30.085 dòng và trùng 78,6%, nên
     con số chung thực chất là con số của template.
   - (b) Mã Python của ứng dụng, không tính migration và test; số của template ghi
     riêng.

**Quyết định.** Chọn 1(c), 2(b). jscpd ghim `5.2.1` trong `requirements-dev.txt`.
`grocerly/.jscpd.json` giữ phạm vi (`format: python`, bỏ `migrations`, `tests`,
`conftest.py`), ngưỡng 3% và `failOnEmpty`. Job `lint` chạy `jscpd .`; trùng quá 3%,
hoặc không quét được file nào vì gõ sai đường dẫn, là job đỏ. Kích thước khối tối
thiểu giữ mặc định của jscpd.

**Lý do.** Ghim 5.2.1 chứ không lấy bản mới nhất 5.3.2 (ra ngày 23/09): 5.2.1 là bản
sớm nhất vừa có gói PyPI vừa có `--fail-on-empty`, đã phát hành được hơn một tuần,
còn các bản 5.3.x chỉ thêm tính năng không dùng tới. Migration do Django sinh ra.
Test lặp lại cấu trúc chuẩn bị - thực hiện - kiểm tra một cách có chủ ý. Template
không tính vào con số chấm điểm vì các công cụ rubric nêu tên (SpotBugs, ESLint,
Pylint) đều đo mã của ngôn ngữ lập trình, còn template ở đây phần lớn là HTML chép
từ bộ giao diện mẫu. Nhưng bỏ template ra khỏi phép đo thì phải nói ra, nên số của
template được ghi thẳng vào bản cam kết (§5.1) để GVHD thấy trước khi ký.

**Hệ quả.**
- Số đo ngày 24/09/2026: 28 file Python, 3.023 dòng, 3 khối trùng, 33 dòng, tức
  1,09%. Cả ba khối nằm trong cùng một file: hai trong `core/views.py`, một trong
  `useradmin/views.py`.
- Template: 62 file, trùng 78,6%. 13 file, khoảng 22.400 dòng, là trang mẫu của theme
  Nest nhập cùng lúc ở commit `b4a1600`. Chưa commit nào có file Python gọi tới
  chúng, nội dung vẫn là dữ liệu mẫu, và 12 file đã có template thật làm cùng việc
  (`about_us.html`, `dashboard.html`, `sign-in.html`...). File còn lại là
  `invoice.html`, hóa đơn in được: tính năng mới, ngoài phạm vi, còn xem chi tiết đơn
  (CN-14) đã chạy bằng `order-detail.html`. SV quyết xóa cả 13 file ngày 24/09/2026;
  cần lại thì lấy từ `b4a1600`. Sau khi xóa: 49 template, 7.704 dòng, trùng 26,6%.
- **16/11/2026, đổi cách ghi:** bản cam kết trình ký không ghi số đo template nữa,
  chỉ ghi phạm vi (Python, không tính migration, test và template). Lý do: template
  không phải metric nên con số không cần trong văn bản ký; câu cũ "phần lớn là HTML
  chép từ bộ giao diện mẫu" cũng sai. Đo lại cùng ngày: 49 file, 5.705 dòng theo
  cách đếm của jscpd, 95 khối, trùng 19,7%. Phần trùng lớn nhất là giữa các trang của
  chính đồ án: form thêm và sửa sản phẩm (198 dòng), thẻ sản phẩm lặp ở trang chủ, tìm
  kiếm, tag và danh sách tải bằng AJAX, giỏ hàng lặp ở trang thanh toán, khung bốn
  trang nội dung. Số này và nguyên nhân đưa vào mục hạn chế của báo cáo.
- Wheel Linux của jscpd 5.2.1 cần glibc từ 2.34; `ubuntu-latest` hiện là Ubuntu
  24.04 với glibc 2.39.


## D-032 · Đơn hàng chỉ đi tới, mỗi lần một bước

- **Ngày:** 30/09/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** L-11 trong [`COMMITMENT.md`](COMMITMENT.md): `change_order_status`
trừ tồn kho mỗi lần đơn vào `shipped` từ một trạng thái khác, và không cộng lại khi
đơn rời `shipped`. D-026 chỉ chặn đơn đã `delivered`, nên một đơn đi `shipped`, lùi
về `processing` rồi `shipped` lần nữa vẫn bị trừ kho hai lần: tồn 10, mua 3, còn 4
thay vì 7. Lỗi lộ ra ngày 24/09/2026 khi review PR #8.

D-026 để ngỏ lối lùi đó với lý do "nghiệp vụ thật có lúc phải lùi `shipped` về
`processing` vì giao hụt". Đọc lại thì câu này không có căn cứ: không use case nào
trong `SRS.md` và không chức năng nào trong `COMMITMENT.md` mô tả một đơn đi lùi.
Đó là suy đoán lúc viết D-026, chưa ai chốt.

**Phương án đã cân nhắc**

1. *Cộng lại tồn kho khi đơn rời `shipped`* - giữ được lối lùi. Nhưng tự cộng hàng
   về kho là sai với đồ tươi: rau, thịt đi giao một vòng rồi quay về chưa chắc còn
   bán được, việc đó phải do người quyết. Còn một lỗi số học nữa: nhánh trừ kho
   kẹp tồn kho về 0, nên tồn 2 mà đơn 3 thì trừ còn 0, cộng lại 3 là kho tự có thêm
   một món.
2. *Thêm cờ `stock_deducted` cho `CartOrder`*, mỗi đơn chỉ trừ kho một lần dù vào
   `shipped` bao nhiêu lần. WooCommerce làm kiểu này với meta `_reduced_stock`. Cần
   một migration, kèm data migration bật cờ cho các đơn cũ đang `shipped` hoặc
   `delivered`.
3. *Cấm lối lùi: đơn chỉ đi tới theo một bảng chuyển trạng thái*, `processing` sang
   `shipped` rồi `shipped` sang `delivered`. Đây chính là phương án 2 của D-026.

**Quyết định.** Chọn (3), SV chốt ngày 30/09/2026. `useradmin/views.py` có bảng
`NEXT_STATUS = {"processing": "shipped", "shipped": "delivered"}`, và
`change_order_status` chỉ nhận trạng thái gửi lên khi nó đúng là bước kế tiếp của
trạng thái đơn đang có. Lùi, nhảy cóc, gửi lại trạng thái cũ đều bị từ chối bằng
`messages.error` và không ghi gì. Điều kiện chặn đơn `delivered` của D-026 gộp vào
bảng này, vì `delivered` không có bước kế tiếp. Điều kiện `STATUS_CHOICES` của
D-026 giữ nguyên, để bấm Save khi chưa chọn gì vẫn nhận đúng câu nhắc chọn trạng
thái. Không đổi model, không có migration.

**Lý do.** Đơn đã `shipped` nghĩa là hàng đã rời kho, trên web không có lý do gì
đưa nó về `processing`. Giao hụt hay khách trả lại là việc của kho, và kho làm được
vì nhân viên chỉnh được tồn kho ở trang sản phẩm: ô tồn kho trong danh sách sản
phẩm (`update_stock`) và form sửa sản phẩm. Phương án (1) và (2) đều giải một luồng
lùi mà đặc tả không có. Đơn chỉ vào `shipped` được một lần thì tồn kho chỉ bị trừ
một lần, không cần thêm cột nào để nhớ.

**Hệ quả.**
- Đóng luôn một lỗ chưa có mã L: trước đây đơn đi thẳng từ `processing` sang
  `delivered` thì không qua nhánh trừ kho lần nào, hàng giao xong mà tồn kho vẫn
  nguyên. Giờ bước nhảy đó bị từ chối.
- Bấm nhầm sang `shipped` thì nhân viên không tự lùi được, phải nhờ quản trị viên
  sửa trong Django admin. Django admin ghi thẳng vào database chứ không qua view
  này, nên tồn kho không đổi theo và phải chỉnh tay. Ô chọn trên trang chi tiết đơn
  vẫn hiện đủ ba trạng thái và chưa hỏi xác nhận; việc chặn nằm ở máy chủ.
- Hai chỗ yếu của nhánh trừ kho để nguyên. Đoạn kẹp tồn kho về 0 còn đó vì gốc của
  nó là hệ thống không giữ hàng lúc khách đặt, tới lúc giao tồn kho có thể đã ít
  hơn số đặt. Việc tìm sản phẩm theo `title` đã ghi ở D-026.
- Chưa xử lý trường hợp hai yêu cầu tới cùng lúc, ví dụ bấm Save hai lần liền hoặc
  hai nhân viên cùng bấm: cả hai đều đọc thấy đơn đang `processing`, cùng qua điều
  kiện và cùng trừ kho. Chỗ này có từ trước, lượt review ngày 01/10/2026 chỉ ra;
  muốn chặn thì phải khóa dòng đơn trong một transaction, và test hiện tại chạy
  từng yêu cầu một nên không tái hiện được.
- `useradmin/tests/test_orders.py`: test `xfail` của L-11 viết lại thành ca đơn
  `shipped` không về được `processing`, thêm ca `processing` không nhảy thẳng sang
  `delivered`. Hai test cũ phải sửa vì chúng đi đúng đường nhảy cóc vừa cấm. Trong
  đó test "khách không đổi được trạng thái đơn" gửi `delivered`; để nguyên thì nó
  vẫn xanh, nhưng vì luật mới chứ không còn vì phân quyền, nên đổi sang gửi
  `shipped`.
- Khách gọi điện hủy đơn là việc riêng, làm ở P-19 (D-033); lúc đó bảng chuyển
  trạng thái có thêm nhánh `cancelled`.

  > *Ghi chú 07/10/2026:* câu "đơn chỉ vào `shipped` được một lần" ở trên chỉ đúng
  > với view của nhân viên. Hai view thanh toán của khách vẫn ghi `processing` lên
  > đơn, nên đơn đã `shipped` còn một lối quay lại. Ghi thành L-12 và sửa ở D-033.


## D-033 · Nhân viên hủy được đơn chưa giao xong; trạng thái đơn hiện bằng nhãn đã dịch

- **Ngày:** 30/09/2026 (phần nhãn chốt 01/10/2026, cài đặt 07/10/2026)
- **Trạng thái:** Đã chốt

**Bối cảnh.** Sau D-032 đơn chỉ đi tới, nên một đơn khách không nhận nữa không có
chỗ nào để đi: hoặc nằm mãi ở `processing`, hoặc bị đẩy tới `delivered` cho xong, mà
đơn COD sang `delivered` là thành đã thanh toán và được cộng vào doanh thu. Ngày
30/09/2026 SV đề xuất thêm trạng thái `cancelled` cho trường hợp khách gọi điện báo
hủy. Đây là chức năng mới đầu tiên của KLTN, nên theo D-008 phải có quyết định riêng.

Ngày 01/10/2026 SV nêu thêm một chỗ: khách ở `/vi/` thấy chữ "Shipped" tiếng Anh, vì
template in thẳng giá trị lưu trong database bằng `product_status|title`, mà
"shipped" lại dễ đọc thành đã giao xong. Việc này gộp vào đây vì cả hai cùng sửa
`STATUS_CHOICES`, làm chung thì chỉ có một migration.

**Phương án đã cân nhắc**

Về hủy đơn:

1. *Thêm `cancelled` và tự cộng lại tồn kho khi hủy đơn đã `shipped`* - đúng phương
   án 1 của D-032, và hỏng ở đúng hai chỗ đó: đồ tươi đi giao rồi quay về chưa chắc
   còn bán được, và nhánh trừ kho kẹp tồn kho về 0 nên cộng lại có thể ra nhiều hơn
   số đã trừ.
2. *Thêm cả `cancelled` lẫn `refunded`* - `refunded` là trạng thái của tiền chứ không
   phải của hàng, và hệ thống không có luồng hoàn tiền nào qua VNPay để đứng sau nó.
3. *Thêm `cancelled`, không tự hoàn kho, không đụng tới trạng thái thanh toán.*

Về chữ hiển thị:

1. *Đổi giá trị lưu từ `shipped` thành `shipping`* - phải viết data migration cho
   đơn cũ và sửa mọi chỗ đang đọc giá trị này: bảng chuyển trạng thái, nhánh trừ
   kho, điều kiện đánh giá của D-027, toàn bộ test. Đổi nhiều mà khách vẫn thấy
   tiếng Anh.
2. *Giữ giá trị lưu, chỉ đổi nhãn và cho nhãn đi qua bản dịch.*

**Quyết định.** Chọn (3) và (2), SV chốt ngày 30/09 và 01/10/2026.

`STATUS_CHOICES` có thêm `cancelled`. Bảng `NEXT_STATUS` trong `useradmin/views.py`
giờ giữ một tập cho mỗi trạng thái: `processing` sang được `shipped` hoặc
`cancelled`, `shipped` sang được `delivered` hoặc `cancelled`. `delivered` và
`cancelled` không có trong bảng, tức là hai điểm dừng. Điều kiện trong
`change_order_status` đổi từ so sánh bằng sang `not in`, còn lại giữ nguyên. Chỉ
nhân viên hủy, bằng chính ô chọn trạng thái đang có; khách không tự hủy trên web.

Hủy đơn không cộng lại tồn kho và không đổi `paid_status`. Đơn VNPay đã trả tiền
rồi bị hủy sẽ đọc là "đã hủy, đã thanh toán", và đó chính là dấu hiệu đơn cần hoàn
tiền; việc hoàn làm ngoài hệ thống. VNPay báo đã trả sau khi đơn bị hủy cũng ra đúng
trạng thái đó, nên `vnpay_return` và `vnpay_ipn` không phải sửa.

Doanh thu chỉ tính đơn đã thanh toán và không bị hủy. Điều kiện này nằm trong một
hàm, `revenue_orders()`, và cả năm câu truy vấn ở `dashboard` và `shop_page` gọi nó
thay cho `filter(paid_status=True)`.

Bốn nhãn là Đang xử lý / Processing, Đang giao hàng / Shipping, Đã giao / Delivered,
Đã hủy / Cancelled. Ba chỗ in trạng thái đơn (`core/dashboard.html`,
`useradmin/orders.html`, `useradmin/order_detail.html`) dùng
`get_product_status_display`, và ô chọn của nhân viên lặp qua `STATUS_CHOICES` thay
cho ba dòng `<option>` viết tay.

**Lý do.** Hủy đơn là việc có thật mà D-032 để lại, và không có nó thì nhân viên chỉ
còn cách ghi sai trạng thái. Lý do không hoàn kho giống D-032: hàng về được kho hay
không là việc người quyết, nhân viên chỉnh tồn kho ở trang sản phẩm. Khách tự hủy
trên web thì cần thêm màn hình và luật về lúc nào còn được hủy, tức thêm một chức
năng nữa vào bản cam kết; hủy qua điện thoại chỉ mở rộng CN-22 đã có.

Giữ `paid_status` vì tiền vẫn đang nằm ở cửa hàng cho tới khi hoàn. Đổi nó về chưa
thanh toán là xóa dấu vết duy nhất cho biết đơn này phải hoàn tiền. Cũng vì giữ
`paid_status` nên doanh thu phải tự loại đơn hủy, nếu không tiền của đơn đã hủy vẫn
được cộng.

Nhãn dùng `pgettext_lazy` với ngữ cảnh `order status` chứ không phải `gettext_lazy`
thường. Lúc đầu định dùng `gettext_lazy`, tới khi mở file dịch mới thấy chữ
"Shipping" đã có sẵn với nghĩa phí giao hàng ở trang giỏ hàng. Cùng một chữ thì
gettext chỉ giữ được một bản dịch, nên trạng thái đơn sẽ hiện thành "Phí giao hàng".
Ngữ cảnh là cách gettext tách hai nghĩa của một chữ; cả bốn nhãn dùng chung một ngữ
cảnh cho nhất quán.

**Hệ quả.**
- Migration `0006_alter_cartorder_product_status` chỉ đổi `choices`. Cột trong
  database không đổi, đơn cũ không phải chuyển đổi gì.
- Soát lại mọi chỗ ghi `product_status` để chắc `cancelled` là điểm dừng thì lộ ra
  L-12: `place_cod_order` và `vnpay_payment` ghi `processing` lên đơn mỗi lần khách
  chọn cách thanh toán. Đơn COD đã `shipped` mà khách mở lại trang thanh toán bấm
  đặt COD lần nữa là quay về `processing`, nhân viên chuyển `shipped` lần hai và kho
  bị trừ lần hai - đúng lỗi L-11, đi bằng cửa khác. Đơn đã hủy cũng sống lại bằng
  đường đó. Hai dòng gán ấy thừa, vì đơn mới tạo đã mặc định `processing`, nên bỏ
  hẳn: hai view này giờ chỉ ghi `payment_method`.
- Ba view `checkout`, `place_cod_order`, `vnpay_payment` đưa khách về trang tài
  khoản nếu đơn đã hủy. `_get_pending_order_from_session` chỉ nhận đơn còn
  `processing`, để lần đặt hàng sau của khách tạo đơn mới chứ không ghi đè hàng vào
  đơn đã hủy còn nhớ trong session.
- Số đơn trên dashboard vẫn đếm cả đơn đã hủy; chỉ tiền của nó rời khỏi doanh thu.
- Quyền đánh giá của D-027 không phải sửa: nó chỉ tính đơn `shipped` hoặc
  `delivered`, nên đơn bị hủy trên đường giao không còn cho đánh giá. Đánh giá viết
  trước lúc hủy thì ở lại.
- Hủy nhầm thì nhân viên không tự gỡ được, phải nhờ quản trị viên sửa trong Django
  admin, giống bấm nhầm `shipped` ở D-032. Hệ thống không ghi ai hủy, hủy lúc nào,
  vì sao, và không báo cho khách; khách chỉ thấy nhãn "Đã hủy" trong lịch sử đơn.
- Chưa làm: ô chọn của nhân viên vẫn hiện đủ bốn trạng thái chứ chưa lọc theo bước
  hợp lệ, và thông báo sau khi đổi trạng thái vẫn là tiếng Anh kèm giá trị thô.
- Máy làm việc không có GNU gettext nên `compilemessages` không chạy được. File
  `locale/vi/LC_MESSAGES/django.mo` lần này biên dịch bằng thư viện polib; trước khi
  ghi đè đã đối chiếu bản `.mo` cũ với `.po`, khớp cả 284 mục. Bản tiếng Anh không có
  mục nào được dịch nên `.mo` của nó không đổi.
- Test: `useradmin/tests/test_orders.py` thêm chín test, `test_dashboard.py` mới có
  bốn test cho UC-26, phía khách thêm mười một test ở `core/tests/`. Test trang tiếng
  Anh làm lộ một chuyện của Django: yêu cầu tới `/en/` bật tiếng Anh cho cả luồng
  đang chạy và không ai tắt đi, nên các test chạy sau nó nhận trang tiếng Anh. Test
  đó bọc trong `translation.override` để trả ngôn ngữ về như cũ.


## D-034 · Hạ tầng KLTN: Render, Neon và Cloudinary trên tài khoản mới; Render tự build như TLCN, CI ra lệnh deploy

- **Ngày:** 13/10/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** D-002 chốt KLTN phải có host, database và nơi lưu ảnh riêng nhưng chưa
chọn cái nào, và P-11 đứng yên từ đó. Pipeline chưa có chặng deploy (D-019), mà số
lần deploy là minh chứng không bù lại được: từ Tuần 6 tới Tuần 15 còn mười tuần cho
ngưỡng mười lần deploy trải đều của TC2.6.

**Phương án đã cân nhắc**

Về host:

1. *Dịch vụ mới trong tài khoản Render đang chạy TLCN* - không phải đăng ký gì.
   Nhưng Render cho 750 giờ miễn phí mỗi tháng tính chung cho cả workspace, mà một
   tháng có tới 744 giờ. Giữ KLTN thức suốt thì dịch vụ TLCN gần như không còn giờ;
   hết giờ là cả hai bị treo tới tháng sau.
2. *Tài khoản Render mới.*
3. *Nền tảng khác* như Azure for Students hay một VPS - phải học lại cách vận hành
   và thêm thứ phải giải thích, trong khi Render đã chạy được cả kỳ TLCN.

Về database:

1. *Postgres miễn phí của Render* - hết hạn sau 30 ngày.
2. *Neon, project mới trong tài khoản đang có* - database và mật khẩu riêng, chỉ
   chung trang quản lý với TLCN.
3. *Neon, tài khoản mới.*

Về dữ liệu ban đầu:

1. *Chỉ xuất danh mục, nhà cung cấp và sản phẩm thành fixture* - không mang theo
   tài khoản và đơn hàng cũ, nhưng sản phẩm và nhà cung cấp có khóa ngoại trỏ tới
   user nên phải xử lý chỗ đó và tạo lại tài khoản nhân viên.
2. *Snapshot toàn bộ database TLCN rồi restore sang database mới.*

Về đường deploy:

1. *Để Render tự deploy mỗi lần `main` có commit mới* - như TLCN. Deploy khi đó
   không chờ CI và không phải một chặng của pipeline.
2. *CI dựng image Docker, đẩy lên GitHub Container Registry, Render chạy image đó* -
   có thêm một chặng đóng gói. Nhưng đồ án không dùng Docker: bộ file Docker trong
   repo là của đường deploy lên AWS, bỏ từ 12/05/2026 khi TLCN chuyển sang Render
   với `build.sh`. Đi đường này là đưa vào một thứ chưa từng vận hành và phải giải
   thích được ở buổi bảo vệ.
3. *Render tự build bằng `build.sh` như TLCN, nhưng tắt auto-deploy; job deploy
   trong CI gọi deploy hook của Render sau khi các job khác xanh.*

**Quyết định.** SV chốt ngày 13/10/2026: host (2), database (3), dữ liệu (2),
deploy (3).

- Host: web service gói free trên một tài khoản Render mới, build bằng `build.sh`
  như TLCN.
- Database: PostgreSQL trên một tài khoản Neon mới.
- Ảnh: một tài khoản Cloudinary mới. Ảnh cũ chép sang bằng lệnh `cld clone` của
  Cloudinary CLI, phía TLCN chỉ bị đọc.
- Dữ liệu: chép toàn bộ database TLCN sang project Neon mới bằng Import Data
  Assistant của Neon, làm ngày 15/10/2026. Hai migration `0005` và `0006` được áp ở
  lần build đầu trên Render.
- Deploy: tắt auto-deploy trên Render; job deploy trong CI gọi deploy hook khi
  `main` có commit mới và các job còn lại đã xanh.

**Lý do.** Giữ nguyên ba loại dịch vụ đã vận hành ở TLCN thì không có mảnh nào phải
học lại, và `SDD.md` vẫn đúng. Tách bằng tài khoản mới thì không còn gì dùng chung
với TLCN, kể cả hạn mức miễn phí, và không phải lo chuyện mở thêm workspace trong
tài khoản cũ có bị tính tiền hay không.

Snapshot toàn bộ gọn hơn fixture: một lần chép, chỉ đọc phía TLCN, ra bản sao đúng
từng dòng, và hai migration `0005`, `0006` được chạy lần đầu trên dữ liệu thật. Làm được
vậy vì database mới vẫn là PostgreSQL.

Để Render tự build là đường TLCN đang chạy, không thêm gì phải học. Cho CI ra lệnh
deploy thì bản làm test đỏ không lên được trang thật, và mỗi lần deploy để lại một
dòng trong lịch sử chạy của GitHub Actions.

**Hệ quả.**
- Xóa bảy file của đường deploy AWS cũ: `Dockerfile`, `.dockerignore`,
  `docker-compose.yml`, `entrypoint.sh`, `nginx/default.conf`, `ec2-setup.sh`,
  `ecr-lifecycle-policy.json`. Chúng không được dùng từ 12/05/2026. Để lại còn có
  hại: `Dockerfile` chép cả thư mục vào image mà `.dockerignore` không loại `.env`,
  nên ai dựng image ở máy làm việc là mang theo `.env` của TLCN.
- `build.sh` chạy `migrate` ở cuối mỗi lần build, nên lần deploy đầu áp `0005` và
  `0006` lên database mà `DATABASE_URL` của dịch vụ trỏ tới. Kiểm biến đó trước lần
  deploy đầu.
- Lệnh build, lệnh chạy và bản Python của dịch vụ nằm trong trang cài đặt của
  Render chứ không nằm trong repo. Chép từ dịch vụ TLCN, ghim Python 3.12 cho khớp
  CI.
- Không có chặng đóng gói. Thêm deploy thì pipeline có năm chặng: build, lint và
  phân tích tĩnh, test, quét secret, deploy. Chặng thứ sáu của Mức 5 phải là việc
  có thật, như kiểm tra trang sau khi deploy (P-16) hay quét thư viện có lỗ hổng;
  cách đếm chốt ở bản cam kết (P-03).
- `.env.example` viết lại theo đúng các key ứng dụng đọc: thêm nhóm `VNPAY_*` (việc
  D-002 để lại), bỏ `STRIPE_*` vì không còn dòng code nào đọc, bỏ các dòng nhắc EC2
  và RDS. `AGENTS.md`/`CLAUDE.md` §10 bỏ hai key Stripe.
- Lúc đầu định chép bằng `pg_dump` và `pg_restore` qua pgAdmin. `pg_dump` đi kèm
  pgAdmin trên máy làm việc không chạy được vì thiếu `gssapi64.dll`, mà cài riêng
  bộ công cụ PostgreSQL chỉ để chép một lần thì tốn công hơn, nên chuyển sang Import
  Data Assistant: chạy trên web, phía TLCN chỉ bị đọc. Công cụ này đang là bản beta
  và chỉ nhận database dưới 10 GB.
- Không có file sao lưu nào trên máy. Cần một điểm để quay lại, ví dụ trước mỗi
  buổi thực nghiệm, thì tạo một branch trong project Neon mới. Database KLTN bắt
  đầu với tài khoản và đơn hàng cũ, nên doanh thu trên dashboard gồm cả đơn trước
  ngày chuyển.
- Không cho ứng dụng KLTN trỏ vào Cloudinary của TLCN, kể cả tạm: gói
  `django-cleanup` xóa file thật trên storage khi ảnh của một bản ghi bị thay hoặc
  bản ghi bị xóa.
- Gói free của Render ngủ sau 15 phút không có truy cập, lần mở đầu sau đó mất
  khoảng một phút. Monitor của P-16 ping đều thì trang thức suốt, khoảng 744 giờ
  mỗi tháng, vừa trong 750 giờ của tài khoản mới. Không đủ thì nâng gói trong các
  tuần thực nghiệm và bảo vệ, không phải dựng lại.
- Ảnh chép ngày 15/10/2026. `cld clone` giữ nguyên public ID: mã nguồn của lệnh
  chép trường `public_id` của từng file, và sau khi chép, cả 133 cặp loại file và
  public ID bên TLCN đều có bên tài khoản mới. Database lưu đường dẫn ảnh theo
  public ID nên không phải sửa gì. Lệnh chép cả tài khoản, nên 29 file trong thư
  mục `techstore/` của một dự án khác dùng chung tài khoản TLCN cũng sang theo;
  xóa bên tài khoản mới thì không ảnh hưởng TLCN.
- Merchant VNPay sandbox: tạo mới, SV chốt ngày 14/10/2026, VNPay cấp ngày
  15/10/2026. Lúc chốt, lý do ghi ở đây là URL IPN gửi cho VNPay một lần cho cả
  merchant, nên dùng lại merchant của TLCN thì IPN của KLTN có thể chạy về host
  TLCN. Khi đưa key mới vào mới thấy TLCN không có merchant riêng: `.env` của TLCN
  dùng merchant demo công khai in sẵn trong code mẫu của VNPay, comment ngay trên
  hai dòng key ghi là để tránh lỗi sai chữ ký của tài khoản sandbox cũ. Merchant
  dùng chung thì không ai gửi được URL IPN của mình, nên `vnpay_ipn` chưa từng được
  VNPay gọi thật; ở TLCN đơn chỉ thành đã thanh toán qua `vnpay_return`. Tạo mới
  vẫn đúng, nhưng vì lý do này.
- Key mới thử ngày 15/10/2026: một yêu cầu thanh toán ký bằng `core/vnpay.py` vào
  tới trang chọn phương thức của sandbox, còn cùng yêu cầu ký bằng secret sai thì
  VNPay báo lỗi 70 "Sai chữ ký". Key nằm trong `.env` ở máy và trong biến môi trường
  của Render, không ghi vào repo. URL IPN của merchant mới
  (`/vi/payment/vnpay_ipn/` trên host KLTN, phải là HTTPS) gửi cho VNPay khi host
  đã chạy, rồi chạy bộ kịch bản SIT mà VNPay cấp cho URL IPN.
- Ở sandbox, URL IPN tự đặt được, không phải gửi mail: đăng nhập merchant admin rồi
  mở thẳng `https://sandbox.vnpayment.vn/merchantv2/Account/TerminalEdit.htm`. Giao
  diện merchant admin không có nút nào dẫn tới trang này (SV tìm ngày 15/10/2026),
  nên phải nhớ đường dẫn. Trang có ba ô: IPN Url, giao thức `GET`, kiểu mã hóa
  `HMACSHA512`; hai ô sau phải giữ như vậy vì `vnpay_ipn` chỉ đọc `request.GET` và
  `core/vnpay.py` ký bằng HMAC-SHA512. Thông báo "Link thanh toán chuyển sang hệ thống mới" ở
  trang đăng nhập nói về tính năng tạo link thanh toán, đồ án không dùng.
- *Bổ sung 06/12/2026 (L-99):* hai gạch trên không còn đúng. Tối 05/12/2026
  VNPay chặn merchant cấp ngày 15/10/2026 (lỗi 71, kể cả khi ký sai). Trang
  `TerminalEdit.htm` và merchant admin cũ đã chuyển sang `doitac-test.vnpaytest.vn`,
  đăng nhập bằng VNPAY ID, tài khoản merchant cũ không còn ở đó. SV đăng ký merchant
  sandbox mới tại `https://pay.vnpaytest.vn/dev-registration`; URL IPN
  (`https://grocerly-v2-kltn.onrender.com/vi/payment/vnpay_ipn/`) điền ngay trong
  form đăng ký, VNPay gửi thông tin merchant qua mail. Sandbox giờ ở
  `sandbox.vnpaytest.vn`, nên `VNPAY_PAYMENT_URL` và `VNPAY_API_URL` đổi theo
  (`.env.example`). Chỉ thay bốn biến VNPay, code không đổi. Thanh toán thẻ thử NCB
  trên host thành công ngày 06/12/2026.
- Bỏ bộ kịch bản SIT, SV chốt ngày 15/10/2026. VNPay chỉ đòi SIT trước khi cấp
  merchant thật, còn KLTN chỉ dùng sandbox, và rubric không nhắc tới SIT. Trang SIT
  lại không nhận mật khẩu đăng ký merchant (đòi đủ chữ thường, in hoa, số, ký tự đặc
  biệt), muốn vào phải đổi mật khẩu. Thay bằng sáu test cho các nhánh của
  `vnpay_ipn` trong `core/tests/test_payment.py`: chạy lại được ở mỗi lần CI chạy,
  SIT thì chạy một lần là hết. Bằng chứng từ phía VNPay chỉ có lần thanh toán thật
  ngày 15/10/2026 (144.000 VND, thẻ NCB thử): chi tiết giao dịch có pha Confirm mã
  `00`, nhiều khả năng là lượt gọi IPN nhưng trang không ghi rõ.
- Còn ngỏ: tài liệu tích hợp của VNPay dặn URL quay về chỉ để hiển thị, không cập
  nhật database; `vnpay_return` vẫn ghi `paid_status` (D-023). Ở TLCN đó là đường
  duy nhất làm đơn thành đã thanh toán. Giữ hay bỏ thì quyết sau khi IPN chạy được
  trên host KLTN.
- Key Gemini: tạo key mới cho KLTN, SV chốt ngày 15/10/2026.
- Dịch vụ trên Render: `https://grocerly-v2.onrender.com`, deploy lần đầu thành công
  ngày 15/10/2026.
- Gói `stripe` trong `requirements.txt` không còn dòng code nào dùng; gỡ ở bước dọn
  của P-11.
- `SDD.md` chưa phải sửa vì bảng công nghệ vẫn đúng. Thêm chặng deploy vào đó khi
  pipeline chạy thật.
- Các bước của P-11 ở `PLAN.md` §4.


## D-035 · Sửa ba lỗi của khung chat AI: mỗi tin nhắn tới Gemini một lần, AI chỉ đề nghị số lượng kho có, chữ cố định theo ngôn ngữ của trang

- **Ngày:** 20/10/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** Ngày 15/10/2026, lần đầu chạy thử chat trên host KLTN, SV hỏi mua 2
thùng thì AI đề nghị 22, bấm xác nhận thì AI báo đã thêm 22 trong khi giỏ chỉ có 3
vì kho còn 3. Câu hỏi xác nhận và nút bấm lại hiện tiếng Anh giữa cuộc trò chuyện
tiếng Việt. Ba lỗi đã ghi ở `COMMITMENT.md` §3 thành L-13, L-14, L-15, mỗi lỗi kèm
một hướng sửa. Lúc bắt tay sửa thì mỗi lỗi có hơn một cách hợp lý, nên ghi chung
một quyết định.

**Phương án đã cân nhắc**

Về L-13 (tin nhắn mới tới Gemini hai lần):

1. *Chỉ sửa JavaScript:* lấy `history` trước khi đẩy tin nhắn mới vào. Đúng gốc,
   nhưng dự án không có công cụ chạy test JavaScript nên không test nào giữ được
   bản sửa, và trang khách mở trước lần deploy vẫn gửi bản sao.
2. *Chỉ sửa máy chủ:* `ai_chat` bỏ phần tử cuối của `history` nếu đó chính là tin
   nhắn mới. Test được, nhưng trình duyệt vẫn gửi dữ liệu sai nghĩa của hai trường.
3. *Sửa cả hai.*

Về L-14 (số lượng):

1. *Giữ như cũ, để giỏ hạ số lượng (D-024), chỉ sửa câu báo.* Khách vẫn bị hỏi
   "thêm 22?" rồi nhận 3.
2. *AI tự hạ số lượng về tồn kho rồi mới hỏi.* Khách không biết vì sao số bị đổi,
   và AI quyết thay khách.
3. *Từ chối số lượng ngoài khoảng 1 tới tồn kho và báo lý do cho Gemini, giống
   cách L-9 làm với hàng hết; câu báo sau khi thêm đọc số lượng giỏ trả về.*

Về L-15 (ngôn ngữ): API `/api/v1/` cố ý nằm ngoài `i18n_patterns`, còn
`ForceDefaultLanguageMiddleware` xóa header `Accept-Language`, nên máy chủ chỉ biết
ngôn ngữ của khách qua cookie.

1. *Dựa vào cookie ngôn ngữ.* Không thêm code, nhưng cookie chỉ có khi khách đổi
   ngôn ngữ bằng ô chọn; khách mở thẳng một link `/en/...` vẫn nhận câu tiếng Việt.
2. *Khung chat gửi kèm ngôn ngữ của trang; máy chủ chỉ nhận `vi` hoặc `en`, thiếu
   hay lạ thì giữ ngôn ngữ Django đã chọn từ cookie.*
3. *Dùng `JavaScriptCatalog` của Django để JavaScript tự dịch.* Thêm một route và
   một file script chỉ để dịch tám câu, trong khi template dịch được sẵn.

**Quyết định.** L-13 chọn (3), L-14 chọn (3), L-15 chọn (2) và dịch chữ của
JavaScript ngay trong template.

**Lý do.** Với L-13, chỗ sửa chính là JavaScript. Dòng kiểm ở máy chủ là lưới đỡ
cho trang mở trước lần deploy, và là phần duy nhất pytest giữ được. Nó chỉ bỏ bản
sao nằm ngay cuối `history`: khách nói "2" ở lượt trước rồi lại nói "2" thì giữa hai
lượt có câu của AI, lượt cũ vẫn ở lại. Cái giá là một ca hiếm: trên trang cũ, lần
gửi trước lỗi mạng rồi khách gõ lại đúng câu đó, thì máy chủ cũng bỏ bản cũ, tức là
Gemini đọc câu ấy một lần thay vì hai.

Với L-14, Gemini biết lý do nên nói được "kho chỉ còn 10", và khách tự quyết có lấy
10 hay không. Số lượng nhỏ hơn 1 bị chặn luôn vì nằm ở cùng chỗ kiểm: trước đây
Gemini gửi 0 hay số âm thì AI vẫn hỏi "thêm 0x ...". Câu báo phải đọc số từ giỏ vì
giữa lúc AI hỏi và lúc khách bấm, kho vẫn có thể giảm; giỏ hạ số lượng theo D-024,
câu báo nói đúng số đó, còn hàng hết hẳn thì câu báo nói là chưa thêm được.

Với L-15, trang luôn biết chắc nó đang ở ngôn ngữ nào nhờ tiền tố URL, cookie thì
không chắc có. Tám câu cố định của JavaScript dịch bằng `{% trans %}` ngay trong
`base.html` và đi qua `escapejs`, để một bản dịch có dấu nháy không làm vỡ chuỗi
JavaScript; `{qty}` và `{title}` điền bằng hàm `fillText`.

**Hệ quả.**
- Request tới `/api/v1/chat/` có thêm trường `language`. `SDD.md` chưa mô tả API
  chat nên không có chỗ phải sửa.
- `ai_chat` giờ chỉ chọn ngôn ngữ rồi gọi `_chat_reply`; thân cũ chuyển nguyên sang
  hàm đó, vì bọc `translation.override` quanh cả thân thì phải lùi lề cả trăm dòng.
  `override` trả ngôn ngữ về như cũ khi xong, tránh chuyện ngôn ngữ dính lại cho cả
  luồng mà D-033 đã gặp.
- Câu báo sau khi thêm đổi từ "Đã thêm ... thành công" thành "Giỏ hàng của bạn đã
  có ...". `/add-to-cart/` đặt số lượng của dòng giỏ chứ không cộng thêm, nên với
  sản phẩm đã có trong giỏ thì "đã thêm 2" sai, còn "giỏ có 2" đúng.
- Ba câu báo lỗi kết nối và tạm hết lượt Gemini có msgid tiếng Việt từ TLCN, bản
  tiếng Anh để trống, nên khách ở `/en/` vẫn đọc tiếng Việt. Lần này điền bản tiếng
  Anh vào `locale/en`, không đổi msgid. Câu hết lượt theo ngày chưa từng có trong
  file dịch, nay thêm vào cả hai. `locale/en/LC_MESSAGES/django.mo` lần đầu có mục
  được dịch; cả hai `.mo` biên dịch bằng polib như D-033, đối chiếu với `.po` trước
  và sau khi ghi.
- Nút "Tiến hành thanh toán" của khung chat đi tới `{% url 'core:cart' %}` thay cho
  `/cart/` viết cứng. Trước đây khách ở `/en/` chưa có cookie bấm vào thì sang
  `/vi/cart/`.
- `/add-to-cart/` lỗi khi gọi từ khung chat thì khách thấy câu báo lỗi kết nối,
  trước đây không hiện gì.
- Lời AI tự sinh vẫn theo ngôn ngữ khách gõ, không thuộc quyết định này.
- Test: mười lăm test mới trong `store_api/tests/test_ai_chat.py`. Mười hai viết
  trước, chạy thấy chín đỏ rồi mới sửa; không qua giai đoạn `xfail`, cùng lý do
  với L-12. Ba test thêm sau, đều là ca trình duyệt gửi dữ liệu sai kiểu: `language`
  là danh sách (lượt review chỉ ra), và `history` là object hay số. Ca sau do chính
  dòng bỏ bản sao của L-13 gây ra: lúc đầu dòng này nằm ngoài khối `try`, nên view
  lỗi 500 thay vì trả câu báo trục trặc như trước; nay đã chuyển vào trong.
- Lượt review còn chỉ ra bốn lỗi có từ TLCN, ghi thành L-16 → L-19 trong
  `COMMITMENT.md` §3, chưa sửa (P-29).
- Phần JavaScript không có test tự động. Test chỉ kiểm chữ đã dịch, ngôn ngữ và
  đường dẫn giỏ hàng được đưa vào trang. Ngoài bộ test, script render ở cả hai ngôn
  ngữ đã được kiểm cú pháp bằng `node --check`, và ba nhánh của câu báo sau khi
  thêm (giỏ nhận đủ, giỏ hạ số lượng, hàng vừa hết) được chạy thử một lần trong
  Node với giỏ giả.

## D-036 · Job deploy trong CI chờ tới khi trang chạy đúng commit vừa test, hỏi qua endpoint `/api/v1/health/`

- **Ngày:** 21/10/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** D-034 chốt tắt auto-deploy của Render, để một job trong CI gọi deploy
hook khi `main` có commit mới (P-11 bước 7). Gọi hook chỉ là ra lệnh. Render trả lời
ngay khi nhận lệnh, còn việc build chạy thêm vài phút nữa và vẫn có thể hỏng ở `pip
install` hay `migrate`. Job dừng ở lệnh gọi thì lần nào cũng xanh, kể cả khi trang
vẫn chạy bản cũ, và số lần deploy đếm cho TC2.6 sẽ gồm cả những lần không lên được.

**Phương án đã cân nhắc**
1. *Chỉ gọi hook.* Không thêm gì, nhưng xanh không có nghĩa là đã deploy.
2. *Chờ trang chủ trả 200.* Bản cũ cũng trả 200, nên không phân biệt được cũ với mới.
3. *Hỏi API của Render trạng thái lần deploy vừa tạo.* Đúng thông tin, nhưng phải
   đặt thêm một API key của Render vào GitHub. Theo tài liệu API của Render, key "provides
   access to *all* workspaces you belong to", và tài liệu không có cách nào giới hạn
   key theo service hay chỉ cho đọc.
4. *Thêm endpoint `/api/v1/health/` trả commit trang đang chạy; job hỏi nó tới khi
   khớp commit vừa test.* Render tự đặt biến `RENDER_GIT_COMMIT` cho mỗi lần deploy.
   Phải thêm một route và test cho nó.

**Quyết định.** Phương án 4, SV chốt ngày 21/10/2026.

**Lý do.** Trong bốn cách, chỉ cách này vừa trả lời đúng câu "trang đã chạy bản mới
chưa" vừa không cần secret nào ngoài URL hook. Render giữ server cũ phục vụ cho tới
khi server mới khởi động xong, build hỏng thì hủy lần deploy và giữ server cũ (trang
Deploys trong tài liệu của Render). Vì vậy chừng nào endpoint còn trả commit cũ thì
bản mới chưa lên, còn build hỏng thì không bao giờ khớp và job đỏ khi hết hạn chờ.
Endpoint cũng là bước đầu của health check ở P-16.

**Hệ quả.**
- Job `deploy` trong `.github/workflows/ci.yml` chỉ chạy khi có push lên `main` và
  bốn job kia đã xanh. Nó gọi hook kèm `ref=<sha>` để Render build đúng commit CI vừa
  test, không phải commit mới nhất của `main` lúc build bắt đầu; tài liệu deploy hook
  của Render cho phép tham số này, SHA không có trong repo thì trả 404. Sau đó cứ 20
  giây hỏi `/api/v1/health/` một lần, quá 15 phút thì đỏ. Gói free có thể đang ngủ,
  lần hỏi đầu mất khoảng một phút, nên mỗi lần hỏi chờ tối đa 90 giây.
- Job gắn với GitHub Environment `production`, SV tạo ngày 21/10/2026: chỉ nhánh
  `main` được deploy, không có bước duyệt tay, URL hook là secret của Environment nên
  các job chạy trên PR không đọc được. Mỗi lần job chạy thành một dòng ở trang
  Deployments của repo, có ngày và commit. Đó là chỗ đếm số lần deploy cho TC2.6.
- Endpoint không cần đăng nhập và không đụng database. Ai cũng đọc được SHA của
  commit đang chạy, nhưng repo để public nên không lộ thêm gì. Ngoài Render endpoint
  trả `"unknown"`, không bao giờ trùng một SHA thật. Kiểm database hay Gemini là việc
  của P-16, chưa làm ở đây.
- Auto-deploy trên Render phải giữ tắt. Bật lại thì mỗi lần merge Render build hai
  lần, một lần tự nó và một lần do hook.
- Pipeline có năm chặng như D-034 đã tính. `SDD.md` §3 thêm dòng CI/CD.
- Lần chạy thật đầu tiên là lần merge PR #11 ngày 21/10/2026, xanh sau khoảng hai
  phút. Render nhận hook kèm `ref` và trả mã của lần deploy. `RENDER_GIT_COMMIT` là
  SHA đầy đủ nên so thẳng được với `github.sha`; tài liệu của Render chỉ ghi "the
  commit SHA", không nói đầy đủ hay rút gọn.
- Test: ba test trong `store_api/tests/test_health.py`. Phần shell của job không có
  test tự động. Vòng chờ được chạy thử ở máy với server giả, cho bốn ca: đúng commit,
  commit cũ, chưa có endpoint, không có server. Workflow qua actionlint 1.7.7.

## D-037 · Khung chat và giỏ mini in dữ liệu như chữ: escape trước khi ghép HTML, nút của khung chat dựng bằng DOM

- **Ngày:** 26/10/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** L-16 và L-17 (`COMMITMENT.md` §3) cùng một gốc: JavaScript trong
`templates/partials/base.html` ghép dữ liệu thành chuỗi HTML rồi để trình duyệt dịch.
`appendMessage` gán thẳng câu trả lời của Gemini, tên sản phẩm và chữ khách gõ vào
`innerHTML`; nút "Có, thêm vào giỏ" nhét tên sản phẩm vào chuỗi `onclick` và chỉ
thoát dấu `'`. Lúc sửa, soát mọi chỗ trong template ghép dữ liệu vào HTML thì ra
thêm `renderMiniCartItems`: giỏ mini sau khi bấm Add cũng in tên sản phẩm vào thẻ
`<a>` và thuộc tính `alt` mà không escape (L-20). NFR-03 trong `SRS.md` đã đòi có
cơ chế chặn XSS, nên đặc tả không phải sửa; đây là chỗ code chưa làm đúng đặc tả.

**Phương án đã cân nhắc**

Về chữ trong khung chat và giỏ mini:

1. *Escape năm ký tự `& < > " '` trước khi ghép vào HTML.* Khung chat escape cả câu
   rồi mới đổi `**...**` thành `<strong>`; giỏ mini escape từng giá trị trước khi
   ghép vào chuỗi mẫu. Sửa ít, nhưng phải đủ năm ký tự và `&` phải thay đầu tiên.
2. *Bỏ hẳn HTML: dựng phần tử bằng `createElement`, chữ gán qua `textContent`.*
   Trình duyệt không bao giờ dịch chữ thành thẻ. Với khung chat thì gọn, nhưng giỏ
   mini là một chuỗi mẫu chục dòng, viết lại thành lời gọi DOM thì dài gấp mấy lần
   cho cùng kết quả, và hai chỗ sẽ theo hai kiểu khác nhau.
3. *Thêm thư viện DOMPurify để lọc HTML.* Thư viện này dành cho lúc buộc phải nhận
   HTML từ người dùng. Ở đây thứ duy nhất cần hiện là chữ đậm.

Về nút bấm của khung chat:

1. *Giữ chuỗi `onclick`, escape tên cho đúng.* Tên nằm trong một chuỗi JavaScript,
   chuỗi đó lại nằm trong một thuộc tính HTML, nên phải escape hai lớp theo đúng thứ
   tự. TLCN sai đúng chỗ này.
2. *Nút mang mã sản phẩm và số lượng trong thuộc tính `data-`, một hàm bắt sự kiện
   chung đọc lại* (hướng đề xuất lúc ghi L-17).
3. *Dựng nút bằng `createElement`, gắn hàm xử lý bằng `addEventListener`; hàm đó giữ
   sẵn `data.product` của lần trả lời ấy.*

**Quyết định.** Chữ chọn (1), nút chọn (3).

**Lý do.** Với chữ, một hàm `escapeHtml` dùng chung cho khung chat lẫn giỏ mini cho
một quy tắc dễ kiểm: giá trị nào lấy từ dữ liệu cũng đi qua nó trước khi thành
HTML. Đổi `**...**` sau khi escape vẫn an toàn, vì lúc đó trong chữ không còn dấu
`<` nào, thẻ duy nhất là `<strong>` do code tự thêm. Với nút, (3) không cần escape gì
vì tên sản phẩm không bao giờ thành chuỗi, nên lỗi của L-17 không còn chỗ để xảy ra;
nó cũng ngắn hơn (2), không cần hàm bắt sự kiện chung.

**Hệ quả.**
- `escapeHtml` nằm ở đầu script giỏ hàng trong `base.html`. Script khung chat đứng
  sau trong cùng trang nên gọi được nó; cả hai có trên mọi trang cửa hàng.
- Hàm mới `appendButton` dựng hai nút của khung chat; `appendMessage` không còn nhận
  HTML. `aiConfirmCartAdd` nhận số lượng là số thay vì chuỗi, request gửi lên
  `/add-to-cart/` vẫn là `qty=2`.
- Câu trả lời của Gemini mà có thẻ HTML thì giờ hiện nguyên thẻ dưới dạng chữ. Prompt
  không yêu cầu Gemini trả HTML, và trước giờ chỉ `**...**` được xử lý riêng. Xuống
  dòng trong câu trả lời vẫn bị gộp như trước, không thuộc quyết định này.
- Giỏ mini escape cả mã sản phẩm, đường dẫn ảnh và số lượng chứ không chỉ tên, để
  quy tắc không có ngoại lệ phải nhớ.
- Chưa đặt Content-Security-Policy. CSP chặn được script chèn vào kể cả ở chỗ còn
  sót, nhưng template của bộ giao diện mẫu viết script và `onclick` thẳng trong HTML
  ở khắp nơi, bật CSP là một việc lớn riêng.
- Test: phần JavaScript không có test tự động, cùng lý do với D-035. Test
  `test_chat_window_text_follows_page_language` đổi dòng kiểm đường dẫn của nút thanh
  toán theo cách viết mới. Ngoài bộ test, hai đoạn script được lấy từ trang chủ render
  bằng `settings_test` ở cả `/vi/` và `/en/`, chạy trong Chrome 155 headless với
  `fetch`, `$.ajax` giả và tên sản phẩm là `<img src=x onerror=...>`; script kiểm là
  script tạm ngoài repo. Bản cũ: payload chạy năm lần (lịch sử đọc lại, chữ khách
  gõ, tên sản phẩm ở câu hỏi xác nhận và ở câu báo sau khi thêm, giỏ mini), nút của
  sản phẩm `Nước mắm "Nam Ngư"` báo `SyntaxError` và không gọi `/add-to-cart/`. Bản
  mới: payload không chạy lần nào, nút gọi đúng, chữ đậm vẫn hiện. Một lượt review
  bằng agent không thấy lỗi mức cao nào. Bộ test 132 passed, 4 xfailed, độ phủ 76%.

## D-038 · Lỗi của Django in ra log của Render qua `LOGGING`, kể cả khi `DEBUG` tắt

- **Ngày:** 30/10/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** Đêm 30/10/2026, lúc sinh viên thử tay trên host KLTN, `/vi/`, `/en/` và
`/vi/products/` trả 500. Log của Render chỉ có dòng truy cập của gunicorn
(`GET /vi/ ... 500 145`), không có traceback. `settings.py` chưa đặt `LOGGING` nên
Django dùng cấu hình mặc định: handler `console` chỉ in khi `DEBUG` bật, còn lỗi của
request thì gửi mail cho `ADMINS`, mà `ADMINS` để trống. Nguyên nhân phải lần ngược từ
log truy cập (mấy lần tạo sản phẩm ngay trước đó), dữ liệu đọc qua `/api/v1/products/`
và một test tái hiện: sản phẩm thử không có danh mục làm `{% url %}` ném
`NoReverseMatch`.

**Phương án đã cân nhắc**
1. *Bật `DEBUG` trên host khi cần xem lỗi* - trang debug lộ cấu hình cho bất kỳ ai
   mở trang, và lỗi đã xảy ra thì không xem lại được.
2. *Điền `ADMINS` và cấu hình gửi mail* - cần SMTP và thêm một secret; `EMAIL_BACKEND`
   hiện là console nên mail cũng chỉ in ra console.
3. *Dịch vụ theo dõi lỗi như Sentry* - gom lỗi, có báo động, nhưng thêm thư viện, tài
   khoản và DSN, nhiều hơn mức đồ án cần.
4. *Đặt `LOGGING` cho logger `django` in ra stderr, bỏ điều kiện `DEBUG`.*

**Quyết định.** Phương án 4: một `StreamHandler` tên `console`, logger `django` giữ mức
`INFO` như mặc định, mỗi dòng dạng `LEVEL logger: message`.

**Lý do.** Render đã lưu mọi thứ app in ra và có ô tìm theo chữ, nên in ra là đủ;
không thêm thư viện hay secret nào. Logger và mức giữ như của Django, chỉ bỏ điều kiện
`DEBUG`, nên ở máy làm việc (`DEBUG` bật) log gần như không đổi, chỉ thêm tiền tố mức và
tên logger.

**Hệ quả.**
- Lỗi 500 in kèm traceback; 404 in một dòng `WARNING django.request: Not Found: ...`,
  CSRF 403 in lý do. Log sẽ dày hơn: mỗi trang của `/useradmin/` đang gọi
  `/static/assets2/js/main.js%3Fv%3D1.1` và một favicon sai đường dẫn, cả hai 404 (thấy
  trong log ngày 30/10), nên mỗi lần mở trang thêm hai dòng.
- Không có báo động: lỗi chỉ nằm trong log, phải mở Render mới thấy.
- Chỉ có tác dụng trên host sau lần deploy kế tiếp.
- Test: `grocerly/tests/test_logging.py`, hai test chạy với `DEBUG = False` như host,
  hướng handler `console` vào một bộ đệm. View ném lỗi thì có dòng `ERROR` kèm
  traceback; trang không tồn tại thì một dòng `WARNING`, không traceback. Tạm bỏ
  `LOGGING` thì cả hai đỏ và bộ đệm rỗng, đúng như log của Render đêm đó. `pytest.ini`
  thêm `grocerly` vào `testpaths`. Bộ test 134 passed, 10 xfailed, độ phủ 76%.


## D-039 · Sản phẩm bắt buộc có danh mục và nhà cung cấp, thẻ sản phẩm vẫn chịu được dòng thiếu

- **Ngày:** 30/10/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** L-27. Form ở `/useradmin/` để hai ô này không bắt buộc, `add_product` tự
gán nhà cung cấp đầu tiên nhưng không gán danh mục, `edit_product` không gán gì. Mỗi
thẻ sản phẩm dựng link bằng `{% url %}`, mà `{% url %}` ném `NoReverseMatch` khi tham
số rỗng, nên một sản phẩm thiếu danh mục làm `/vi/`, `/en/` và `/vi/products/` trả 500
với mọi khách. Việc này đã xảy ra trên host ngày 30/10/2026.

**Phương án đã cân nhắc**
1. *Chỉ sửa form* - chặn đường tạo mới, nhưng dòng đã thiếu trong database vẫn làm sập
   trang, và xóa hẳn một danh mục vẫn để lại dòng trống (`SET_NULL`, L-28).
2. *Chỉ sửa template* - trang hết sập, nhưng nhân viên vẫn tạo được sản phẩm không
   thuộc danh mục nào, khách lọc theo danh mục không thấy nó.
3. *Đổi hai cột thành `NOT NULL`* - chặt nhất, nhưng cần migration, phải dọn dữ liệu cũ
   trước, và phải bỏ `SET_NULL`, tức là đổi luôn cách xóa danh mục ở UC-23.
4. *Giữ ô không bắt buộc, view tự gán bản ghi đầu tiên* - như `add_product` đang làm với
   nhà cung cấp. Đoán sai thì không ai biết, chưa có bản ghi nào thì vẫn trống.
5. *Làm cả form lẫn template.*

**Quyết định.** Phương án 5. `AddProductForm` bắt buộc hai ô, kèm câu báo riêng qua
`gettext_lazy`. Template in link trong `{% if p.category %}` và `{% if p.vendor %}`, cùng
cách `tag.html` đã làm với nhà cung cấp. `add_product` bỏ đoạn tự gán nhà cung cấp.

**Lý do.** Hai lớp giữ hai việc khác nhau. Form giữ dữ liệu mới cho đúng, template bảo
đảm một dòng sai không kéo sập trang của sản phẩm khác; bỏ một lớp thì còn đúng một
trong hai nguy cơ ở phương án 1 và 2. Không đổi schema nên không có migration và không
có rủi ro khi deploy, hợp với việc đây là bản sửa lỗi chứ không phải đổi mô hình dữ liệu.

**Hệ quả.**
- Nhân viên phải tự chọn nhà cung cấp, trước đây bỏ trống được. Cửa hàng chưa có nhà
  cung cấp nào thì không tạo được sản phẩm; nhà cung cấp tạo trong Django admin.
- Sản phẩm cũ thiếu danh mục vẫn mở được ở trang sửa; muốn lưu thì phải chọn, đó cũng
  là cách bổ sung dữ liệu. Không có script dọn dữ liệu.
- Khối theo danh mục của trang chủ không cần điều kiện cho danh mục, vì sản phẩm ở đó
  lấy từ `c.products.all`. Trang danh mục, trang nhà cung cấp và trang chi tiết không
  dựng link bằng `{% url %}` từ hai trường này nên không phải sửa.
- Test: `useradmin/tests/test_products.py` cho form, `core/tests/test_product_pages.py`
  cho mọi trang có thẻ sản phẩm, với ba trường hợp thiếu danh mục, thiếu nhà cung cấp,
  thiếu cả hai.


## D-040 · `vnpay_return` so số tiền như IPN, lệch thì đơn giữ chưa thanh toán

- **Ngày:** 30/10/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** L-22. `vnpay_ipn` so `vnp_Amount` với giá đơn, `vnpay_return` thì không. Giá
đơn lại đổi được sau khi đã tạo link VNPay: gửi lại form giao hàng ở tab khác, hay áp
mã giảm giá. Khách mở VNPay cho đơn 25.000đ, tab khác nâng đơn lên 100.000đ, trả
25.000đ: IPN trả `04` nhưng trang trả về vẫn đánh dấu đơn 100.000đ đã thanh toán.

**Phương án đã cân nhắc**
1. *Chỉ IPN được ghi `paid_status`, trang trả về chỉ hiển thị* - đúng cách VNPay khuyên,
   nhưng host Render free ngủ sau 15 phút và IPN có thể đến muộn, trong lúc đó khách vừa
   trả tiền lại thấy lời nhắc thanh toán (D-023). Đổi nhiều hơn mức một bản sửa lỗi.
2. *Khóa giá đơn từ lúc tạo link* - chặn tận gốc, nhưng phải xác định lúc nào link hết
   hạn để mở khóa, và cả `save_checkout_info` lẫn việc áp mã đều phải đổi.
3. *Lưu số tiền đã gửi VNPay vào đơn* - thêm một cột và migration, mà đơn đã đổi giá thì
   vẫn phải coi là lệch.
4. *So `vnp_Amount` với giá đơn ngay trong `vnpay_return`, dùng chung một hàm với IPN.*

**Quyết định.** Phương án 4. Hàm `_vnpay_amount(order)` trả giá đơn theo cách VNPay ghi
(VND nhân 100, dạng chuỗi); link thanh toán và cả hai chỗ kiểm đều dùng nó. Lệch thì
đơn giữ chưa thanh toán, khách về trang thanh toán thất bại kèm lời nhắc liên hệ cửa
hàng, giỏ và đơn đang chờ giữ nguyên để trả lại được đúng giá.

**Lý do.** Lỗi sinh ra vì hai đường xác nhận không giống nhau, nên cách sửa trực tiếp nhất
là cho chúng dùng chung một phép so. Không đổi schema, không đổi luồng thanh toán bình
thường. So bằng chuỗi vì `vnp_Amount` trong phản hồi là chuỗi và có thể thiếu; `int()`
gặp thiếu thì văng 500.

**Hệ quả.**
- `vnpay_ipn` cũng dùng `_vnpay_amount`, nên thiếu `vnp_Amount` giờ trả `04` thay vì 500.
- Giá có phần lẻ (áp mã phần trăm) vẫn trả được: link và phép so cùng cắt phần lẻ bằng
  `int()`, khách trả số nguyên VND.
- Hệ thống không ghi lại khoản tiền đã trả khi lệch. Khách được nhắc liên hệ cửa hàng,
  nhân viên đối chiếu trong trang quản lý của VNPay rồi xử lý ngoài hệ thống, cùng cách
  với đơn VNPay đã trả rồi bị hủy (D-033).
- Rủi ro đã ghi ở L-22 vẫn còn: khách mở VNPay ở hai tab và trả cả hai lần với cùng số
  tiền thì bị trừ hai lần, không ai được báo.
- Test: `core/tests/test_payment.py`, gồm kịch bản đầy đủ qua các view thật, trang trả
  về lệch một đồng ở cả hai phía, thiếu `vnp_Amount` và đơn có phần lẻ.


## D-041 · `delete()` của model luôn là xóa mềm, nút xóa của nhân viên chỉ nhận POST

- **Ngày:** 31/10/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** L-28 và L-29. `SoftDeleteModel` chỉ đè `delete()` của QuerySet, nên
`obj.delete()` chạy `delete()` gốc của Django và xóa hẳn dòng. Nút Delete ở
`/useradmin/products/` và nút Delete trên trang sửa của Django admin đều đi đường đó, trái
FR-A-02. Nút ở `/useradmin/` lại là một thẻ `<a>`: view không kiểm tra method và không
hỏi xác nhận, nên một GET là mất sản phẩm, kể cả GET từ link ở trang khác, vì `SameSite=Lax`
vẫn gửi cookie khi điều hướng cả trang.

**Phương án đã cân nhắc**
1. *Đổi `delete_product` sang gọi `product.soft_delete()`* - một dòng, nhưng Django admin
   vẫn xóa hẳn, và lời gọi `delete()` viết sau này lại sai đúng kiểu cũ.
2. *Đè `delete()` trong `SoftDeleteModel`.*
3. *Trang xác nhận riêng cho thao tác xóa* - kiểu của Django admin, không cần JavaScript,
   nhưng thêm một route và một template cho một câu hỏi có hay không.
4. *Form POST có `csrf_token`, hỏi xác nhận bằng `confirm()` của trình duyệt.*

**Quyết định.** Phương án 2 và 4. `SoftDeleteModel.delete()` gọi `soft_delete()`;
`hard_delete()` là đường duy nhất để xóa hẳn và không màn hình nào gọi nó. `delete_product`
thêm `@require_POST` và tìm bằng `get_object_or_404`. Nút Delete thành form POST.

**Lý do.** Quy tắc không xóa hẳn đặt ở một chỗ thì mọi đường gọi cùng đúng, kể cả đường
chưa viết. Chỗ chặn thật là POST và CSRF ở máy chủ; `confirm()` chỉ chống bấm nhầm, nên
JavaScript không chạy thì vẫn an toàn, chỉ mất câu hỏi.

**Hệ quả.**
- `delete()` không còn đúng nghĩa trong tài liệu Django: nó không xóa dòng và không kéo
  theo các dòng liên quan. Trang xác nhận của Django admin vẫn liệt kê ảnh phụ như sẽ
  bị xóa cùng, thực ra chúng còn nguyên.
- Dòng đã xóa vẫn đọc được qua khóa ngoại, vì Django đi theo khóa ngoại bằng manager thường
  chứ không qua `objects`. Nên wishlist phải tự lọc, qua hàm `wishlist_of()`; hàm này
  cũng bỏ các dòng đã mất sản phẩm từ trước, vốn làm trang wishlist trả 500.
- Trang danh mục và nhà cung cấp dùng `get_object_or_404`. Trước đây xóa hẳn danh mục làm
  sản phẩm mất luôn link; nay dòng còn đó nên link còn, và `Category.objects.get` sẽ trả
  500 thay vì 404.
- Nút Delete của Django admin giờ đi qua `Vendor.soft_delete()`, tức ẩn cả hàng của nhà
  cung cấp, nên việc khôi phục phải chạy được. Hai chỗ vốn hỏng được sửa cùng lượt:
  `soft_delete` gán cho sản phẩm cùng một `deleted_at` với nhà cung cấp, vì `restore` tìm
  sản phẩm theo đúng mốc đó, và hành động "Restore selected" gọi `restore()` từng dòng
  thay vì `update`.
- `soft_delete` không làm gì khi dòng đã xóa: Django admin vẫn hiện dòng đã xóa và nút
  Delete của nó, bấm lại mà ghi đè `deleted_at` thì `Vendor.restore()` không tìm được hàng
  nữa. Lỗi này do chính thiết kế trên sinh ra, lượt review bằng AI chỉ ra.
- `add_to_wishlist` không còn văng lỗi với sản phẩm đã xóa hay `id` sai, trả câu báo theo
  đúng cách view này báo chưa đăng nhập. `edit_product` trả 404 như `delete_product`.
- Chưa xử lý: sản phẩm thuộc danh mục đã xóa vẫn bán, link danh mục trên thẻ ra 404. Hai
  hành động xóa hàng loạt của Django admin vẫn dùng `update`, nên chọn nhiều nhà cung
  cấp rồi xóa thì hàng của họ không bị ẩn; có từ trước, không mất dữ liệu.
- Chưa xử lý: giao đơn có sản phẩm đã xóa thì không trừ kho, vì `change_order_status` tìm
  sản phẩm qua `objects`. Khôi phục sản phẩm đó thì tồn kho cao hơn thực tế. Đổi sang
  `all_objects` thì tìm theo tên lại trúng cả dòng đã xóa cùng tên, nên để sửa cùng L-25.
- Trong Django admin, sửa một đánh giá của sản phẩm đã xóa có thể bị từ chối, vì ô chọn
  sản phẩm không liệt kê dòng đã xóa. Đọc code, chưa thử.
- File ảnh trên Cloudinary được giữ, vì khôi phục cần tới.
- Test: `core/tests/test_soft_delete.py`, phần xóa trong `useradmin/tests/test_products.py`.


## D-042 · Test trình duyệt bằng Playwright, tách khỏi bộ test thường bằng marker `e2e`

- **Ngày:** 31/10/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** Khi sửa L-28 và L-29, có hai điều pytest không kiểm được: hộp `confirm()` có thật sự hiện ra không, và Chrome có gửi cookie phiên kèm một link từ site khác không (L-29 dựa vào đó). Lần đầu phải viết script riêng chạy Playwright trong thư mục tạm, ngoài repo, nên không ai chạy lại được và không thành minh chứng. Trước đó L-16, L-17, L-20 cũng chỉ kiểm được bằng Chrome headless chạy tay, vì phần JavaScript không có test nào giữ.

**Phương án đã cân nhắc**
1. *Giữ script ngoài repo* - không thêm thư viện, nhưng mỗi lần phải dựng lại bản chép, database và dữ liệu giả; kết quả không tái lập được.
2. *Selenium* - quen thuộc hơn, nhưng cần tải driver khớp phiên bản trình duyệt và phải tự viết phần chờ; không có sẵn plugin pytest nhận `live_server`.
3. *Cypress* - kéo theo Node và một bộ chạy test thứ hai, tách khỏi pytest.
4. *Playwright cho Python qua `pytest-playwright`* - chạy trong pytest, dùng chung fixture và `live_server` của pytest-django.

**Quyết định.** Phương án 4. `playwright` và `pytest-playwright` ghim phiên bản trong `requirements-dev.txt`, không vào `requirements.txt` nên Render không cài. Test nằm ở `grocerly/tests/e2e/`, đánh dấu `e2e`; `pytest` thường bỏ qua chúng (`-m "not e2e"` trong `pytest.ini`), `pytest -m e2e` chạy riêng. CI thêm hai bước sau bước test: tải Chromium rồi chạy `pytest -m e2e`.

**Lý do.** `live_server` dựng site thật trên database test, nên không cần bản chép hay dữ liệu giả như lần thử tay. Site thứ hai cho kịch bản "link từ trang khác" không cần server: `context.route` làm trình duyệt tự trả lời một host giả `other-site.test`, và Chrome vẫn coi nó là site khác. Tách bằng marker để bộ test thường vẫn chạy vài giây, còn bộ trình duyệt chậm hơn nên chỉ chạy khi cần.

**Hệ quả.**
- Playwright chạy vòng lặp sự kiện trong luồng test, mà Django từ chối truy vấn khi có vòng lặp; `e2e/conftest.py` đặt `DJANGO_ALLOW_ASYNC_UNSAFE`. Chỉ test e2e bị ảnh hưởng, và chúng tạo hay đọc dữ liệu giữa các bước trình duyệt, không trong lúc đó.
- Ở máy dùng luôn Chrome đã cài: `pytest -m e2e --browser-channel chrome`. CI tải Chromium (`playwright install --with-deps chromium`, khoảng 150 MB), thêm chừng một phút mỗi lần chạy.
- Cố ý giữ ít test, chỉ cho điều mà test không trình duyệt không với tới: câu hỏi xác nhận, cookie qua site khác, trang mở trước khi dữ liệu bị xóa. Mỗi test phải giải thích được khi bảo vệ (`CLAUDE.md` §4a).
- Test trình duyệt không tính vào độ phủ, vì `.coveragerc` chỉ đo bốn app và chạy riêng.
- Chưa có test cho JavaScript của khung chat (L-16, L-17, L-20); cần giả Gemini ở phía server, làm khi có nhu cầu.
- Test: `grocerly/tests/e2e/test_delete_product.py`, sáu test. Làm hỏng từng chỗ sửa của L-28, L-29 sáu lần, đều bị bắt.
- **02/11/2026:** `live_server` phục vụ lần lượt từng request (`OneRequestAtATimeServer` trong `e2e/conftest.py`). Database test là SQLite trong bộ nhớ, và Django đưa đúng một kết nối đó cho mọi thread của live server. Khi có thêm 18 test ở P-38, trên CI một lời gọi AJAX chạy cùng lúc với request 404 của ảnh sản phẩm: giỏ trả về trống, một dòng wishlist vẫn còn sau khi trả 200. Ba trong bốn lần chạy CI đỏ, mỗi lần một test; ở máy thì không tái hiện được. Bỏ thread thì hết chạy chồng; Django tự gửi `Connection: close` khi server không có thread nên trình duyệt không bị treo. Sau bản sửa, hai lần chạy CI đều xanh.


## D-043 · Giỏ hàng, wishlist và form liên hệ chỉ nhận POST có CSRF token, token lấy từ template

- **Ngày:** 02/11/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** L-19: ba route giỏ hàng đổi session bằng GET, nên một link đặt ở site khác đổi được giỏ của khách. Hai route wishlist cùng lỗi. L-26: `change_order_status` và `update_stock` tắt kiểm tra CSRF, chỉ còn `SameSite=Lax` chặn.

**Phương án đã cân nhắc**
1. *Đọc token từ cookie `csrftoken`* - cách trong tài liệu Django, khung chat đang dùng. Nhưng Django chỉ đặt cookie trên trang có dùng token, nên trang không có form sẽ gửi token rỗng.
2. *Giữ GET, thêm token vào URL* - token lọt vào log và lịch sử trình duyệt, và GET đổi dữ liệu vẫn sai nghĩa.

**Quyết định.** Năm route và `ajax_contact_form` dùng `@require_POST`, đọc `request.POST`. `base.html` đặt `$.ajaxSetup` gửi `X-CSRFToken` từ `{{ csrf_token }}`; `useradmin/products.html` gửi cùng header trong `fetch`. Bỏ hai `@csrf_exempt`. Mọi lời gọi dùng `{% url %}`.

**Lý do.** POST một mình chưa đủ, form ở site khác cũng POST được; token mới là phần chặn. Lấy token từ template thì trang nào cũng có. `{% url %}` là bắt buộc chứ không chỉ gọn: URL thiếu tiền tố ngôn ngữ bị 302, trình duyệt lặp lại bằng GET và nhận 405.

**Hệ quả.**
- Mọi trang kế thừa `partials/base.html` giờ đặt cookie CSRF. Không ảnh hưởng gì vì site không dùng cache trang.
- Trang mở từ trước khi đăng nhập ở tab khác giữ token cũ, POST nhận 403. Nút Add và các thao tác giỏ báo lỗi thay vì im lặng; khách tải lại trang là xong.
- Link trực tiếp tới các route này giờ trả 405.
- `make_address_default` vẫn đổi địa chỉ mặc định bằng GET, cùng họ lỗi, chưa có mã và ngoài phạm vi lần sửa này.
- `base.html` nạp hai bản jQuery (dòng 21 và 722). `$.ajaxSetup` phải đặt sau bản thứ hai vì bản đó thay `$` toàn cục.

## D-044 · Thêm vào giỏ cộng dồn, trùng lặp chặn bằng khóa nút ở trình duyệt

- **Ngày:** 02/11/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** L-18: `/add-to-cart/` ghi đè số lượng, khách có 3 bấm Add còn 1. Sửa thành cộng dồn thì route hết idempotent: bấm đúp là thêm gấp đôi. L-21, L-23: bấm đúp nút "Tạo sản phẩm" hay form liên hệ ra hai bản ghi.

**Phương án đã cân nhắc**
1. *Mã dùng một lần ở server* - chặn được cả request gửi trùng bằng script, nhưng phải thêm một bảng hay khóa session, sửa mọi form, và viết nhánh xử lý khi gặp mã đã dùng.
2. *Gộp request giống nhau trong vài giây ở server* - khách bấm Add hai lần có chủ đích sẽ bị nuốt mất một lần.

**Quyết định.** `add_to_cart` cộng dồn, `update_cart` vẫn đặt thẳng, `_refresh_cart` vẫn hạ về tồn kho. Nút khóa từ lúc gửi tới lúc server trả lời; nút xác nhận của khung chat khóa luôn sau khi thành công, vì mỗi lần AI đề nghị chỉ xác nhận một lần. Form nhân viên dùng thuộc tính `data-lock-on-submit`, mở lại ở `pageshow`. `/add-to-cart/` trả thêm `wanted_qty` để khung chat biết tồn kho đã hạ số lượng.

**Lý do.** Lỗi cần chặn là người bấm đúp, không phải kẻ gửi trùng có chủ đích, và bản ghi trùng không gây mất tiền. Khóa nút giải quyết đúng việc đó với vài dòng JavaScript sinh viên giải thích được. Sau khi lưu xong view chuyển hướng nên F5 không gửi lại form.

**Hệ quả.**
- Script gửi trùng vẫn tạo được hai bản ghi. Đã chấp nhận và ghi rõ trong SRS §6.1.
- `request_add_to_cart` so tổng mới gồm số trong giỏ với tồn kho, câu báo cho Gemini nói thêm số đã có trong giỏ.
- Ô số lượng ở trang chi tiết sản phẩm giờ là số thêm vào, không còn là số đặt lại.
- Trình duyệt gộp hai lần submit trong cùng một tick làm một, và server local trả lời nhanh hơn cú bấm thứ hai. Test bấm đúp của form phải giữ chậm câu trả lời và cho hai cú bấm cách nhau, nếu không test xanh cả khi chưa khóa.

## D-045 · Dòng đơn hàng trỏ tới sản phẩm bằng khóa ngoại, cột tên giữ làm tên lúc mua

- **Ngày:** 02/11/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** L-25: `CartOrderItem` chỉ lưu tên sản phẩm, trong khi tên đổi được và không unique. Đổi tên sau khi đặt thì giao đơn không trừ kho và người mua mất quyền đánh giá; hai sản phẩm trùng tên thì trừ nhầm và đánh giá nhầm. D-041 còn để lại việc giao đơn có sản phẩm đã xóa không trừ kho.

**Phương án đã cân nhắc**
1. *Bắt tên sản phẩm unique* - hai nhà cung cấp cùng bán "Cà rốt Đà Lạt" là hợp lệ, và đổi tên vẫn làm hỏng liên kết.
2. *Lưu `p_id` dạng chuỗi trên dòng đơn* - không cần migration khóa ngoại nhưng database không bảo đảm gì.
3. *Khóa ngoại `CASCADE` hoặc `PROTECT`* - `CASCADE` làm mất dòng của đơn cũ khi xóa hẳn sản phẩm, `PROTECT` chặn việc xóa hẳn có chủ đích.

**Quyết định.** Thêm `CartOrderItem.product`, cho phép trống, `SET_NULL`. Cột `item` giữ nguyên làm tên lúc mua. Dòng không có khóa ngoại thì bỏ qua, không lùi về tìm theo tên. Hai migration: `0007` thêm cột, `0008` gán dữ liệu.

**Lý do.** Đơn cũ phải đọc được mãi kể cả khi sản phẩm mất. Gán sai tệ hơn để trống, vì tồn kho và quyền đánh giá đi theo khóa ngoại, nên `0008` chỉ gán khi đúng một sản phẩm có tên đó, kể cả đã xóa mềm. Tách hai migration để mỗi cái một transaction, tránh lỗi "pending trigger events" của PostgreSQL khi đổi bảng và ghi dữ liệu chung một transaction.

**Hệ quả.**
- Khóa ngoại đọc được sản phẩm đã xóa mềm vì không đi qua manager mặc định, nên giao đơn vẫn trừ kho.
- Django admin hiện `product` ở dạng chỉ đọc, vì ô chọn không liệt kê sản phẩm đã xóa mềm.
- Đọc chỉ đọc ngày 02/11/2026: 13/13 dòng trên database KLTN khớp đúng một sản phẩm.
- Migration chạy khi deploy qua `build.sh`, cột cho phép trống nên bản đang chạy không bị ảnh hưởng. `migrate core 0006` gỡ được. Mới chạy trên SQLite trong bộ test, chưa chạy trên PostgreSQL.

## D-046 · Sổ lỗi tách khỏi bản cam kết, sơ đồ để ngoài Git

- **Ngày:** 03/11/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** `COMMITMENT.md` §3 giữ danh sách L-1 → L-36, dài hơn mọi phần còn lại của bản cam kết cộng lại, trong khi bản cam kết sắp ký với GVHD và từ lúc ký thì không nên sửa nữa. Cùng lúc, sáu sơ đồ Mermaid vẽ ngày 02/11/2026 nằm ngay trong SDD và SRS, và theo kế hoạch còn tuần tự cho mọi use case, nên repo sẽ có thêm vài chục sơ đồ.

**Phương án đã cân nhắc**
1. *Gộp danh sách lỗi vào `PLAN.md`* - PLAN đã chứa backlog, lịch, nhật ký tiến độ và nhật ký sửa đặc tả; thêm 36 mục dài thì khó đọc, và sổ lỗi không còn là một chỗ riêng để chỉ ra khi bảo vệ.
2. *Giữ sơ đồ trong repo, mỗi sơ đồ một file trong `docs/diagrams/`* - GitHub vẽ thẳng, lịch sử commit cho thấy sơ đồ sửa cùng code. Nhưng bản chính của sơ đồ là hình trong báo cáo KLTN, và repo phình theo số sơ đồ.

**Quyết định.** Danh sách lỗi và chỗ lệch chuyển nguyên văn sang `docs/ISSUES.md`, giữ nguyên mã L-x. `COMMITMENT.md` §3 chỉ còn một câu trỏ sang đó, các mục khác giữ số. Cột Hiện trạng ở §2 chỉ ghi `Có` hoặc `Lệch (L-x)`. Sơ đồ để ở `docs/diagrams/`, thư mục này gitignore; SDD giữ phần chữ.

**Lý do.** Bản cam kết trả lời "sản phẩm cuối cùng làm được gì", còn sổ lỗi thay đổi hằng tuần; tách ra thì bản đã ký không phải sửa mỗi lần sửa lỗi. Sơ đồ là việc của báo cáo, như TLCN từng vẽ trên draw.io rồi dán vào báo cáo; repo chỉ cần phần chữ để đối chiếu với code. Sinh viên chọn cách này.

**Hệ quả.**
- Các dòng cũ trong `DECISIONS.md` và `AI_USAGE_LOG.md` còn ghi "`COMMITMENT.md` §3"; đó là ghi chép lịch sử, để nguyên. PLAN, hai file hướng dẫn và docstring test đã trỏ sang `ISSUES.md`.
- Sơ đồ không có lịch sử Git. Mỗi lần đổi luồng trong code, sơ đồ trong báo cáo phải sửa tay theo.
- Kiểm sơ đồ khớp code (TC2.1) dựa trên báo cáo và SDD, không dựa trên repo.

## D-047 · Chi tiết đơn mở bằng `oid`; bỏ "đặt địa chỉ mặc định" khỏi CN-14

- **Ngày:** 04/11/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** Hai lỗi của P-41 có hơn một cách sửa. L-32: `order_detail` lấy đơn bằng `.get()` theo khóa chính số, đơn của khách khác hay số không có thì trang trả 500, và URL `/dashboard/order/<int:id>/` trái quy ước ShortUUID (`CLAUDE.md` §7). L-33: `make_address_default` đổi địa chỉ mặc định bằng GET, cùng họ với L-19, nhưng trang tài khoản không có nút nào gọi nó và không chỗ nào trong code đọc địa chỉ mặc định, kể cả trang thanh toán. CN-14 vẫn cam kết chức năng này.

**Phương án đã cân nhắc**
1. *L-32: chỉ đổi sang `get_object_or_404`, giữ id số* - hết 500, ít thay đổi nhất, nhưng số đơn kế tiếp vẫn đoán được và URL vẫn khác các trang thanh toán.
2. *L-33: làm giao diện* - thêm danh sách địa chỉ và nút đặt mặc định ở trang tài khoản, chuyển view sang POST có CSRF. Là thêm chức năng, trái D-008, và địa chỉ mặc định vẫn chưa được dùng ở đâu, nên phải làm thêm cả phần trang thanh toán đọc nó.

**Quyết định.** L-32: URL đổi thành `/dashboard/order/<oid>/`, view dùng `get_object_or_404(CartOrder, user=request.user, oid=oid)`. L-33: bỏ "đặt địa chỉ mặc định" khỏi CN-14, gỡ route `make-default-address`, view `make_address_default` và đoạn JavaScript chờ nút `.make-default-address` trong `core/dashboard.html`. Sinh viên chọn cả hai ngày 04/11/2026.

**Lý do.** `oid` là cách các trang thanh toán và VNPay đã gọi đơn, nên một đơn chỉ còn một kiểu định danh trên URL. Với L-33, khách chưa bao giờ làm được việc này qua giao diện, nên gỡ đi không bớt của ai thứ gì; sửa cam kết cho đúng sản phẩm rẻ hơn và dễ bảo vệ hơn làm một chức năng không có chỗ dùng.

**Hệ quả.**
- Link cũ dạng `/dashboard/order/12/` giờ trả 404. Chỉ trang tài khoản dựng link này, và nó đã đổi theo.
- Cột `Address.status` vẫn còn trong model, không migration nào đổi. Nếu sau này trang thanh toán cần địa chỉ mặc định, đó là chức năng mới, thuộc "hướng phát triển mở rộng".
- Test L-33 gọi thẳng `/vi/make-default-address/` và chờ 404, vì `reverse()` không còn biết tên route.

## D-048 · Máy chủ kiểm đề nghị thêm vào giỏ của AI: giá, số lượng lớn, nhiều sản phẩm cùng khớp

- **Ngày:** 04/11/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** Nhận xét của GVHD cho báo cáo Tuần 7: việc AI tự đặt hàng cần cơ chế kiểm soát để đúng, hợp lý và tối ưu (P-42). Trước đó máy chủ đã kiểm mã sản phẩm, tồn kho, số lượng tối thiểu và tổng trong giỏ (D-025, D-035, D-044), khách phải bấm xác nhận, giá lấy từ database. Còn ba chỗ hở. Câu xác nhận chỉ ghi tên và số lượng, nên khách không biết mình sắp trả bao nhiêu. Gemini hiểu nhầm "30" thì khách vẫn chỉ thấy một nút như mọi lần. Và khi tìm ra nhiều sản phẩm, Gemini tự chọn một mà khách không hay. Thêm nữa, kết quả tìm gửi cho Gemini viết giá bằng `float`, trái quy ước tiền tệ.

**Phương án đã cân nhắc**
1. *Dặn Gemini trong `system_instruction`*: "số lượng lớn thì hỏi lại", "nhiều sản phẩm thì liệt kê để khách chọn". Ít code nhất, lời hỏi tự nhiên. Nhưng không có gì bảo đảm Gemini làm theo, test với Gemini giả lập không kiểm được, và mỗi lần Gemini đổi phiên bản thì hành vi có thể đổi theo.
2. *Vừa dặn Gemini vừa kiểm ở máy chủ.* Hỏi sớm hơn, nhưng khách có thể bị hỏi hai lần cho cùng một số lượng, và phần lời dặn vẫn không test được.
3. *Chỉ kiểm ở máy chủ, trên đề nghị Gemini gửi về qua công cụ `request_add_to_cart`.* Mọi tiêu chí là code thường, test được. Lời hỏi lại là câu cố định có bản dịch, không tự nhiên bằng lời Gemini viết.
4. *Ngưỡng số lượng theo tỉ lệ tồn kho* (ví dụ quá nửa số còn lại) thay vì một con số cố định. Ngưỡng đổi theo từng sản phẩm, khách và người chấm khó đoán trước, và với hàng còn ít thì 2 đơn vị đã bị coi là bất thường.
5. *Khi nhiều sản phẩm khớp, khách chọn bằng chữ*, rồi Gemini đọc câu trả lời và gọi lại công cụ. Không phải sửa JavaScript, nhưng lại phụ thuộc vào việc Gemini hiểu đúng câu "cái thứ hai", tức đúng chỗ đang cần kiểm.

**Quyết định.** Phương án 3, sinh viên duyệt ngày 04/11/2026.
- Ngưỡng cố định `LARGE_QTY = 10` cho một lần thêm, đặt trong `store_api/views.py`. Từ 11 trở lên thì câu xác nhận mở đầu bằng lời hỏi lại, nút ghi đúng con số.
- Câu xác nhận có đơn giá và thành tiền, tính bằng `Decimal` từ giá trong database, viết bằng hàm `vnd` mà các template đang dùng.
- Trong cùng một tin nhắn, nếu lần `search_products` gần nhất ra từ hai sản phẩm trở lên thêm được đúng số lượng Gemini đề nghị, máy chủ trả `action: "choose_product"` cùng danh sách đó (tối đa 5, cùng giới hạn của hàm tìm), thay cho sản phẩm Gemini chọn. Khung chat hiện mỗi sản phẩm một nút; bấm một nút là chọn và xác nhận, rồi mọi nút của lần hỏi ấy tắt.
- Mỗi đề nghị trả về có `pid`, `qty`, `price`, `total`, `large_qty` và `label` (chữ trên nút), để bộ kịch bản đánh giá (P-42 phần d) so được với đáp án mà không phải đọc câu chữ.
- Kết quả tìm và danh sách bán chạy gửi giá cho Gemini dưới dạng số nguyên VND, không qua `float`.

**Lý do.** Thứ GVHD hỏi là cơ chế kiểm soát, và một cơ chế chỉ tính khi kiểm chứng được. Đặt ở máy chủ thì từng tiêu chí trong SRS §6.2 có test riêng, chạy trong CI, không gọi Gemini thật. Con số 10 dễ giải thích: một lần mua hàng tạp hóa cho gia đình hiếm khi quá 10 gói cùng loại, và mua nhiều hơn vẫn làm được, chỉ thêm một lần nhìn lại. Gộp "chọn" với "xác nhận" vào một nút vì chữ trên nút đã ghi đủ số lượng, tên và thành tiền, nên bấm nút ấy là đồng ý rõ ràng, và khách khỏi phải chờ thêm một lượt Gemini.

**Hệ quả.**
- Câu xác nhận dài hơn và có thêm năm chuỗi dịch mới. Nút xác nhận lấy chữ từ máy chủ; trang nào không nhận được `label` thì dùng chữ cũ `Yes, Add to Cart`.
- Chỉ lần tìm trong cùng tin nhắn được tính. Nếu khách đã xem danh sách ở tin nhắn trước rồi gõ "thêm cái thứ hai", máy chủ không biết khách đã chọn hay chưa và coi như đã chọn (SRS AC-17.4). Gemini chọn nhầm ở bước này thì khách vẫn thấy tên và giá trong câu xác nhận trước khi bấm.
- Các sản phẩm trong danh sách chọn đều đã qua cùng phép kiểm tồn kho như đề nghị đơn lẻ. Sản phẩm thêm được thì có nút; sản phẩm không thêm được thì không hiện.
- Ngưỡng 10 chưa dựa trên số liệu mua hàng thật. Có số liệu thực nghiệm (P-25) thì xem lại.
- Tỉ lệ AI chọn đúng sản phẩm và số lượng (P-42 phần d) vẫn phải đo bằng Gemini thật, chạy tay, ngoài CI.

## D-049 · Trợ lý AI tìm bằng chữ chính của tên hàng; hàm tìm vẫn đòi đủ mọi chữ

- **Ngày:** 04/11/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** L-42: `find_products` giữ sản phẩm mà tên có đủ mọi chữ của câu tìm. Khách hỏi "bò" hay "beef", Gemini tìm "thịt bò", nên "Đùi bò 150g" không ra. Hàm tìm không sai: câu tìm có chữ thừa.

**Phương án đã cân nhắc**
1. *Docstring của `search_products` bảo Gemini tìm bằng chữ chính của tên hàng*, không thêm chữ chung như "thịt", "rau", "trái". Cùng cách đã sửa L-31: Gemini đọc docstring làm mô tả công cụ. Ít code, nhưng việc Gemini có làm theo hay không chỉ kiểm được bằng Gemini thật.
2. *Tìm không ra thì tìm lại bằng ít chữ hơn.* Không phụ thuộc Gemini, nhưng phải chọn bỏ chữ nào. Bỏ chữ đầu thì "cà chua" thành "chua"; tìm theo từng chữ riêng lẻ thì "cà chua" ra "Cà rốt", trái test `test_search_tool_needs_every_word_of_the_query`. Đi xa hơn nữa là tìm kiếm thông minh, ngoài phạm vi KLTN (`CLAUDE.md` §5).

**Quyết định.** Phương án 1, sinh viên chọn ngày 04/11/2026.

**Lý do.** Chỗ sai nằm ở câu Gemini đặt ra, nên sửa ở lời mô tả mà Gemini đọc. Hàm tìm giữ nguyên hành vi đã có test, và lần sửa L-31 cho thấy Gemini làm theo docstring.

**Hệ quả.**
- Test chỉ kiểm được docstring có câu dặn, như `test_search_tool_tells_gemini_to_search_in_vietnamese`. Tỉ lệ Gemini tìm đúng thì đo bằng bộ kịch bản của P-42 phần (d), nên thêm câu kiểu "có bán bò không".
- Câu tìm vẫn có thể có chữ thừa nếu Gemini không làm theo. Khi đó khách nhận "không tìm thấy", không có gì sai được thêm vào giỏ.

## D-050 · Thư đặt lại mật khẩu gửi qua API HTTP của dịch vụ thư, dùng django-anymail

- **Ngày:** 04/11/2026
- **Trạng thái:** Đã chốt; làm ở local 04/11/2026, chờ thử trên host

**Bối cảnh.** L-43: `settings.py` đặt cứng `EMAIL_BACKEND` là console, nên thư đặt lại mật khẩu (CN-03) chỉ in ra log của server. Sinh viên chọn gửi thư thật thay vì bỏ chức năng khỏi cam kết. Kiểm ngày 04/11/2026: host `grocerly-v2` chạy gói free của Render, và từ 26/09/2025 Render chặn kết nối ra cổng SMTP 25, 465, 587 với mọi web service gói free. Vậy cách gửi qua SMTP, như phần comment sẵn có trong `settings.py`, không chạy được trên host.

**Phương án đã cân nhắc**
1. *SMTP qua biến môi trường* (ví dụ Gmail với mật khẩu ứng dụng). Không thêm thư viện, nhưng bị chặn trên gói free.
2. *Nâng Render lên gói trả phí* rồi dùng SMTP. Tốn tiền hằng tháng chỉ để mở một cổng mạng.
3. *Gửi qua API HTTPS của một dịch vụ thư* (Brevo, Resend, SendGrid...) bằng thư viện `django-anymail`. Đi qua cổng 443 nên chạy được trên gói free. Thêm một thư viện và một tài khoản dịch vụ thư.
4. *Như phương án 3 nhưng tự viết email backend* gọi API bằng `requests`. Không thêm thư viện, nhưng thêm code phải tự giải thích và tự test, trong khi `django-anymail` đã làm đúng việc đó.

**Quyết định.** Phương án 3, sinh viên chọn ngày 04/11/2026. Có API key trong biến môi trường thì dùng backend của `django-anymail`; không có thì giữ console, để máy làm việc và bộ test không gửi thư thật. Dịch vụ thư cụ thể chọn lúc làm.

**Lý do.** Đây là cách duy nhất gửi được thư trên host hiện tại mà không tốn phí. `django-anymail` là một email backend của Django, nên `PasswordResetView` và template thư giữ nguyên; chỉ đổi cấu hình.

**Hệ quả.**
- Thêm `django-anymail` vào `requirements.txt`; thêm biến môi trường của dịch vụ thư và `DEFAULT_FROM_EMAIL` vào `.env.example`, `CLAUDE.md` và `AGENTS.md` §10, SDD; đặt biến trên Render.
- Dịch vụ thư thường đòi xác minh địa chỉ hay tên miền gửi. Grocerly chưa có tên miền riêng, nên phải chọn dịch vụ cho gửi từ một địa chỉ đã xác minh.
- Test kiểm phần chọn backend theo biến môi trường; việc thư tới được hộp thư thì thử tay trên host.

**Cài đặt (04/11/2026).** Dịch vụ là Brevo, gói free 300 thư/ngày. Resend, Mailgun và MailerSend cũng có gói free nhưng chưa xác minh tên miền thì chỉ gửi được tới địa chỉ của chính chủ tài khoản hay vài địa chỉ khai trước; SendGrid không còn gói free. Brevo gửi được tới khách thật từ một địa chỉ người gửi đã xác minh.

- Địa chỉ gửi là thư trường của sinh viên. Brevo cảnh báo DKIM để mặc định và tên miền không có DMARC, vì sinh viên không quản DNS của `hcmute.edu.vn`. Địa chỉ Gmail còn kém hơn: Brevo ghi "Freemail domain is not recommended" và tên miền gmail.com không bao giờ xác thực được. Thư có thể vào spam; thử trên host phải xem thư tới hộp chính hay hộp spam. Hết cảnh báo chỉ có cách dùng một tên miền tự quản DNS, chưa làm. Gửi thử từ local cùng ngày: thư tới Gmail vào hộp thư đến, Brevo tự đổi địa chỉ người gửi sang tên miền `brevosend.com` của họ và để địa chỉ trả lời là thư trường; đủ dùng cho KLTN.
- API key chỉ có quyền gửi thư giao dịch (Restricted, "Transactional email"), hết hạn sau một năm, và tự hết hạn nếu 90 ngày không gửi thư nào. Demo lại sau thời gian dài mà thư không đi thì kiểm key trước.
- Không bật chặn IP lạ của Brevo: phải khai cả IP gửi ra của Render (dải dùng chung) lẫn IP máy làm việc, khai thiếu là thư không đi mà khách không biết. Key chỉ nằm trong `.env` (gitignore) và biến môi trường của Render, gitleaks quét lịch sử Git mỗi lần CI chạy; lộ key thì xóa và tạo key mới.
- Lời gọi Brevo có hạn (`ANYMAIL["REQUESTS_TIMEOUT"] = 10`), cùng lý do với D-051: `requests` tính 10 giây cho bước kết nối và 10 giây cho bước chờ trả lời, tệ nhất khoảng 20 giây, vẫn dưới mốc 30 giây của gunicorn. Review PR #22 chỉ ra câu cũ ghi gọn là "10 giây" chưa đúng. Brevo quá hạn hay từ chối thì `PasswordResetForm` của Django ghi lỗi vào log và khách vẫn thấy trang đã gửi.
- Phần chọn backend nằm trong `grocerly/mail.py` thay vì viết thẳng trong `settings.py`, để test gọi được hàm đó: `settings.py` chép `.env` vào biến môi trường, nên test không đổi được key bằng biến môi trường.

## D-051 · Mỗi lời gọi Gemini có thời hạn 20 giây và không tự gọi lại

- **Ngày:** 04/11/2026
- **Trạng thái:** Đã chốt; thời hạn 20 giây và một model duy nhất được thay bởi D-060

**Bối cảnh.** L-37: `_chat_reply` gọi `chat.send_message` không kèm tùy chọn nào, nên thư viện dùng mặc định của `google-ai-generativelanguage`: chờ một lời gọi tới 600 giây, và khi Gemini báo 503 (quá tải) thì tự gọi lại, cũng trong tối đa 600 giây. Host chạy gunicorn với thời hạn mặc định 30 giây và một worker `sync`. Ngày 04/11/2026 Gemini quá tải, gunicorn giết worker trước khi nhánh `except` kịp trả câu "trục trặc kết nối", khung chat nhận 500 rỗng sau khoảng 31 giây.

**Phương án đã cân nhắc**
1. *Mỗi lời gọi có thời hạn 20 giây, không gọi lại* (`request_options={"timeout": 20, "retry": None}`). Lỗi rơi vào câu báo có sẵn, khách tự gửi lại.
2. *Thời hạn ngắn hơn và cho gọi lại một hai lần* trong tổng thời gian dưới 30 giây, bằng một đối tượng `Retry` có giới hạn. Khách đỡ phải gửi lại khi Gemini chỉ quá tải thoáng qua, nhưng thêm một cấu hình phải giải thích, và lúc Gemini quá tải thật thì lần gọi lại cũng hỏng.
3. *Tăng thời hạn của gunicorn* trong lệnh chạy trên Render (`--timeout 120`). Không sửa code, nhưng với một worker thì cả cửa hàng chờ theo một tin nhắn tới hai phút, và khách vẫn nhận lỗi, chỉ là muộn hơn.
4. *Một thời hạn chung cho cả tin nhắn*, chia dần cho các lời gọi nối nhau. Chặt hơn phương án 1 khi một tin nhắn gọi Gemini nhiều lần, nhưng phải tính thời gian còn lại trước mỗi lời gọi.

**Quyết định.** Phương án 1, sinh viên chọn ngày 04/11/2026. Hằng `GEMINI_TIMEOUT = 20` và hàm `ask_gemini` trong `store_api/views.py`; mọi lời gọi `send_message` đi qua hàm này. Không thêm chuỗi dịch, câu "trục trặc kết nối" đã có đủ hai bản.

**Lý do.** Cách đơn giản nhất chặn được đúng lỗi đã thấy trên host. 20 giây chừa khoảng 10 giây trước mốc 30 giây của gunicorn cho phần còn lại của request. Không gọi lại vì ngày 04/11/2026 Gemini báo quá tải suốt hai lượt thử liền nhau; gọi lại trong cùng request chỉ làm khách chờ lâu hơn rồi vẫn nhận lỗi.

**Hệ quả.**
- Gemini quá tải thì khách nhận câu báo lỗi ngay thay vì chờ 30 giây rồi nhận 500, và worker không bị giết. Host vẫn một worker, nên trong lúc chờ Gemini các request khác vẫn xếp hàng, tối đa 20 giây mỗi lời gọi.
- Thời hạn tính cho từng lời gọi. Một tin nhắn gọi Gemini tối đa bốn lần (tin nhắn và ba câu trả lời công cụ), nên nếu lần nào cũng chậm mà vẫn dưới 20 giây thì tổng vẫn có thể quá 30 giây. Chưa thấy ca này trên host; gặp thì chuyển sang phương án 4.
- Test với Gemini giả lập chỉ kiểm được mọi lời gọi mang đúng tùy chọn, vì mock nhận mọi tham số. Thêm một test dùng `ChatSession` thật của thư viện, chỉ thay client bên dưới, để kiểm tùy chọn tới được lời gọi xuống Gemini. Việc `retry=None` tắt gọi lại là hành vi của `google-api-core` (bỏ qua decorator `None`), đọc trong mã của bản thư viện đang ghim; nâng `google-generativeai` thì đọc lại.

## D-052 · Quét thư viện có lỗ hổng bằng pip-audit trong CI; nâng năm gói, Pillow lên 13

- **Ngày:** 04/11/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** Chặng quét bảo mật của CI mới có nửa quét secret (D-030); nửa còn lại là quét thư viện có lỗ hổng (P-10). Lần chạy đầu `pip-audit -r requirements.txt` ngày 04/11/2026 báo lỗ hổng ở năm gói ghim trực tiếp: Django 5.2.4, pillow 12.0.0, sqlparse 0.5.3, python-dotenv 1.0.1, djangorestframework 3.15.2. Không gói kéo theo nào bị báo.

**Phương án đã cân nhắc**
1. *pip-audit* của PyPA, đọc cơ sở dữ liệu lỗ hổng công khai của PyPI, chạy thẳng trên `requirements.txt`, không cần tài khoản.
2. *Dependabot của GitHub.* Không thêm job, GitHub tự mở PR nâng gói. Nhưng nó không nằm trong lần chạy CI và không làm CI đỏ, nên không thành một chặng của pipeline.
3. *Dịch vụ ngoài như Snyk.* Thêm tài khoản và token cho một việc pip-audit đã làm được.

Với lỗ hổng chỉ sửa ở bản major mới của Pillow: (a) nâng Pillow lên 13.0.0; (b) giữ 12.3.0, bỏ qua từng mã bằng `--ignore-vuln` kèm lý do; (c) để job không chặn deploy.

**Quyết định.** Phương án 1. Job `dependency-audit` riêng trong `ci.yml`, kiểm `grocerly/requirements.txt` (thứ host cài qua `build.sh`) và nằm trong `needs` của job deploy, nên thư viện có lỗ hổng đã biết thì không deploy được. Phiên bản pip-audit ghim trong `requirements-dev.txt` như ruff và jscpd. Mỗi gói bị báo nâng lên bản thấp nhất sửa được trong cùng major: Django 5.2.17, sqlparse 0.6.0, python-dotenv 1.2.2, djangorestframework 3.18.2. Pillow còn 39 lỗ hổng chỉ sửa ở 13.0.0; sinh viên chọn (a) ngày 04/11/2026. Gỡ `stripe` cùng lượt (P-11 bước 8), không code nào dùng.

**Lý do.** pip-audit chạy được ngay trên file requirements, và kết quả nằm trong chính lần chạy CI như các chặng khác. Chặn deploy vì mục đích của chặng là không đưa thư viện có lỗ hổng đã biết lên host. Pillow 13.0.0 đã được thử trước khi chọn: bộ test thường và e2e đều xanh, và chạy tay thì `forms.ImageField` của Django nhận ảnh JPEG, PNG, WEBP thật, từ chối file không phải ảnh. Pillow 13 cần Python 3.11 trở lên, CI và host chạy 3.12. Hướng (c) để job đỏ ở mọi lần push, kéo tỉ lệ CI xanh xuống.

**Hệ quả.**
- Lần deploy kế tiếp host cài bản mới của năm gói. Sau deploy cần thử upload ảnh sản phẩm, và xem log `migrate` của `build.sh`: sqlparse 0.6 là bản 0.x, nâng bản phụ vẫn có thể phá vỡ.
- Lúc chọn, bộ test chưa có test nào upload ảnh thật qua `ImageField`, nên phép thử ảnh ở trên chạy tay, ngoài repo. Review của PR #21 chỉ ra chỗ hở này; cùng ngày thêm hai test ở `useradmin/tests/test_products.py`: một ảnh PNG thật lưu được, một file không phải ảnh bị form từ chối.
- Lỗ hổng mới được công bố có thể làm CI đỏ dù code không đổi. Khi đó nâng gói, hoặc ghi lý do bỏ qua ở một quyết định mới.
- Lần chạy pip-audit đầu ở máy làm việc treo hơn 10 phút ở bước tải gói, nên job có `timeout-minutes: 15`.
- Virtualenv ở máy làm việc phải cài lại theo `requirements-dev.txt` mới.

## D-053 · Kiểm health của host mỗi giờ bằng GitHub Actions, lỗi thì GitHub gửi thư

- **Ngày:** 04/11/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** P-16 cần cảnh báo khi host lỗi. Đã có `/api/v1/health/` (D-036) và log lỗi ra Render (D-038), nhưng host ngừng thì không ai biết cho tới khi tự vào trang. Host chạy gói free của Render: không có request khoảng 15 phút thì ngủ, lần gọi đầu sau đó mất khoảng một phút.

**Phương án đã cân nhắc**
1. *Workflow GitHub Actions theo lịch* gọi health; lỗi thì run đỏ và GitHub gửi thư. Không thêm dịch vụ, không cần secret, lịch sử chạy nằm cạnh CI.
2. *Dịch vụ giám sát ngoài* (UptimeRobot và các dịch vụ tương tự). Báo nhanh hơn, có trang trạng thái, nhưng thêm một tài khoản, và gọi mỗi 5 phút thì host không bao giờ ngủ.
3. *Gọi dày hơn, mỗi 5 hay 15 phút*, cũng bằng GitHub Actions. Báo sớm hơn, nhưng giữ host thức suốt ngày đêm, và mỗi lần chạy là một dòng trong lịch sử Actions.

**Quyết định.** Phương án 1, cách làm do sinh viên chọn khi giao P-16. File riêng `.github/workflows/health.yml`, chạy phút 17 mỗi giờ (giờ UTC) và chạy tay được. Mỗi lần thử chờ tối đa 90 giây, hỏng thì thử lại sau 20 giây, quá 10 phút thì run đỏ. Đạt khi HTTP 200 và JSON có `status` là `ok`. Nhịp mỗi giờ là đề xuất lúc làm, đổi được bằng một dòng cron.

**Lý do.** Không thêm dịch vụ hay tài khoản, và lịch sử chạy tích lũy thành minh chứng như CI. Mỗi giờ một lần không giữ host thức suốt ngày. Phút 17 vì đầu giờ là lúc bộ lập lịch của GitHub bận nhất, run hay bị trễ. Chờ tới 10 phút vì host có thể đang ngủ: chạy thử khối lệnh với host thật ngày 04/11/2026, lần gọi đầu mất 39 giây mới có câu trả lời.

**Hệ quả.**
- GitHub chỉ chạy lịch từ nhánh mặc định, nên việc kiểm bắt đầu sau khi file vào `main`. Thư báo lỗi gửi cho người sửa dòng cron gần nhất. Repo public không có hoạt động 60 ngày thì GitHub tự tắt lịch.
- View health không đọc database, nên Neon hỏng thì vẫn trả 200. Lần kiểm này chỉ cho biết server trên Render còn chạy và chạy commit nào; lỗi 500 vẫn xem ở log Render.
- Host hỏng thì chậm nhất khoảng một giờ sau mới có thư. *Sửa 13/11/2026:* giả định này sai. GitHub không chạy lịch mỗi giờ: 32 lần chạy theo lịch từ 04/11 tới 13/11/2026 cách nhau 3,7 tới 10,8 giờ, trung vị 7,1 giờ (`ISSUES.md` L-73). Thư báo có thể tới sau nửa ngày, và lịch sử chạy không dùng để tính thời gian hoạt động theo giờ được.
- Mỗi lần chạy đánh thức host, nên người vào trang ngay sau đó không phải chờ khởi động.

## D-054 · Lỗi của form in dưới từng ô bằng một template con dùng chung

- **Ngày:** 05/11/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** Lượt rà form của P-45 thấy năm trang báo lỗi theo bốn kiểu khác nhau: `{{ form.as_p }}` không màu ở trang đặt mật khẩu mới, nguyên `{{ form.errors }}` kèm tên kỹ thuật của ô ở đầu trang đăng ký và trang thêm, sửa sản phẩm, không báo gì ở trang hồ sơ (L-46, L-48). Chỉ trang đổi mật khẩu của khách in lỗi đỏ dưới từng ô. Đăng nhập thì có câu báo, nhưng câu sai (L-52).

**Phương án đã cân nhắc**
1. *Một template con `partials/field_errors.html`*, nhận một ô của form và in lỗi của ô đó trong khối `text-danger`; trang nào cũng gọi nó ngay dưới mỗi ô.
2. *Chép vòng lặp `{% for field in form %}` của trang đổi mật khẩu sang từng trang.* Ít file hơn, nhưng mỗi trang có bố cục riêng (hai cột, ô chọn có plugin), vòng lặp chung không giữ được bố cục đó, và đoạn chép làm tỉ lệ trùng lặp tăng.

**Quyết định.** Phương án 1, sinh viên chọn ngày 05/11/2026. Khối `{{ form.errors }}` ở đầu form bỏ đi, chỉ giữ lỗi chung của cả form (`non_field_errors`). Trang đặt mật khẩu mới bỏ `as_p`, in từng ô như trang đổi mật khẩu của khách. Đăng nhập thất bại vì bất cứ lý do gì đều ra một câu chung, và ô email giữ chữ đã gõ.

**Lý do.** Một chỗ quyết định lỗi trông thế nào, mỗi trang chỉ thêm một dòng `include` dưới ô, bố cục sẵn có không đổi. Kiểu chữ đỏ lấy từ trang đã có trong project, không thêm CSS. Câu chung khi đăng nhập không cho người lạ biết email nào đã có tài khoản; trang đăng ký vẫn báo email trùng, nên việc dò không bịt hết được, nhưng trang đăng nhập không còn là chỗ dò dễ nhất.

**Hệ quả.**
- Form gửi bằng AJAX (liên hệ, đánh giá) không qua template, nên JavaScript tự đặt câu lỗi dưới ô, cùng lớp `text-danger`.
- Test kiểm vị trí lỗi bằng fixture `error_under_box` trong `grocerly/conftest.py`: câu lỗi nằm sau ô của nó, trước ô kế tiếp, trong khối `text-danger`.

## D-055 · Các form tự đọc `request.POST` chuyển sang Django Form; cột địa chỉ đơn hàng nới lên 255

- **Ngày:** 05/11/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** Bốn view lấy thẳng `request.POST` rồi lưu (L-45, L-50, L-51): form liên hệ, thông tin giao hàng, hồ sơ nhân viên, đổi mật khẩu nhân viên. Không view nào kiểm độ dài hay định dạng. SQLite trên máy và trong test lưu được chuỗi dài hơn cột, PostgreSQL trên host thì không, nên lỗi chỉ lộ ra trên host. Cột `CartOrder.address` dài 100 ký tự, trong khi địa chỉ dùng lúc rà, một địa chỉ thật ở Thủ Đức, đã dài 104.

**Phương án đã cân nhắc**
1. *Django Form cho cả bốn chỗ*, độ dài lấy từ cột của model; trang đổi mật khẩu nhân viên dùng `PasswordChangeForm` như trang của khách. Thêm migration nới `CartOrder.address` lên 255.
2. *Như 1 nhưng giữ cột 100*: địa chỉ dài hơn thì báo lỗi để khách viết gọn lại.
3. *Viết `if` kiểm trống, email, độ dài ngay trong từng view.* Ít thay đổi nhất, nhưng mỗi view tự chép lại việc Django Form đã làm sẵn, và độ dài vẫn phải gõ tay cho khớp cột.

**Quyết định.** Phương án 1, sinh viên chọn ngày 05/11/2026. `ContactForm` và `CheckoutInfoForm` đặt ở `core/forms.py`, `StaffProfileForm` và `StaffPasswordChangeForm` ở `useradmin/forms.py`. Form liên hệ bắt buộc họ tên, email, nội dung; thông tin giao hàng bắt buộc họ tên, email, địa chỉ như trước. Giá, giá cũ và tồn kho trong `AddProductForm` thành ô số không âm (L-53).

**Lý do.** Django Form vốn kiểm trống, định dạng email và độ dài, và đem câu lỗi đã có bản dịch tới đúng ô; đó cũng là cách các trang khác trong project đã làm (`ProfileForm`, `AddProductForm`). Lấy độ dài từ cột thì form và database không lệch nhau khi cột đổi. Nới cột vì bắt khách viết gọn địa chỉ giao hàng là đẩy lỗi của hệ thống sang khách.

**Hệ quả.**
- Một migration cho `core` (`CartOrder.address` 100 lên 255). Đổi kiểu cột trên PostgreSQL là thao tác nhanh với bảng nhỏ như hiện tại.
- Đổi mật khẩu nhân viên xong thì phiên được cập nhật (`update_session_auth_hash`), nhân viên ở lại trang.
- Form liên hệ bị từ chối thì API trả 400 kèm lỗi từng ô; JavaScript in lỗi dưới ô.

## D-056 · Msgid luôn là câu tiếng Anh; test so chữ của cùng một trang ở `/vi/` và `/en/`; nội dung mẫu của theme thay bằng nội dung thật

- **Ngày:** 05/11/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** Lượt rà của P-46 đếm 437 chuỗi tiếng Anh trên các trang `/vi/` và 58 chuỗi tiếng Việt trên các trang `/en/`, do năm nguyên nhân (L-47, L-55 → L-58). Một phần chuỗi viết thẳng trong template, một phần đã bọc `trans` nhưng msgid lại là câu tiếng Việt, nên trang `/en/` hiện tiếng Việt vì `locale/en` để `msgstr` rỗng. Máy làm việc không có GNU gettext, `makemessages` không chạy, nên không ai thấy chuỗi nào thiếu bản dịch. Các trang chính sách, điều khoản, hướng dẫn mua, giới thiệu, liên hệ và chân trang vẫn là văn mẫu của theme Nest.

**Phương án đã cân nhắc**
1. *Test so hai bản của cùng một trang.* Test client mở 43 trang ở `/vi/` và `/en/`, lấy chữ nhìn thấy bằng `html.parser`; chữ giống hệt nhau ở hai bản là chữ chưa dịch, trừ tên riêng và dữ liệu. Thêm test đọc mã nguồn: chuỗi nào đánh dấu dịch cũng có bản tiếng Việt và msgid không chứa chữ tiếng Việt.
2. *Chỉ kiểm vài chuỗi đã biết.* Ít code hơn, nhưng một chuỗi mới quên bọc sẽ không bị bắt.
3. Về msgid: *giữ msgid tiếng Việt và dịch ngược sang `locale/en`.* Ít sửa code hơn, nhưng project có hai quy ước, và `CLAUDE.md` §7 đã ghi code viết tiếng Anh.
4. Về các trang nội dung: *bỏ hẳn trang* hay *viết lại ngắn, đúng thực tế*.

**Quyết định.** Sinh viên chọn ngày 05/11/2026: phương án 1 cho test; msgid luôn là câu tiếng Anh, `locale/en` để `msgstr` rỗng; không bỏ trang nào, bốn trang được viết lại bằng nội dung ngắn đúng với những gì Grocerly làm; chân trang và trang liên hệ ghi địa chỉ Trường Đại học Công nghệ Kỹ thuật TP. Hồ Chí Minh và email sinh viên, không ghi số điện thoại; phần trang trí giả của theme được gỡ, một số chỗ thay bằng dữ liệu thật (danh mục thật ở cột bên, số đánh giá thật, mã đơn thật).

**Lý do.** So hai bản của một trang là cách đã dùng để đếm lỗi bằng Playwright, nay chạy trong bộ test thường nên CI chặn được lỗi tái phát. Hàm `marked_strings()` của test dùng `templatize()` của Django, đúng hàm `makemessages` dùng, nên test thay được `makemessages` trên máy không có gettext. Một quy ước msgid thì test kiểm được bằng một luật. Nội dung trang phải đúng với hệ thống vì người dùng thật sẽ đọc nó ở đợt thực nghiệm Tuần 11.

**Hệ quả.**
- File test: `grocerly/tests/test_i18n.py`. Tên riêng nằm trong danh sách `SAME_IN_BOTH` của test; thêm tên riêng mới thì thêm vào đó.
- `.po` được dựng lại theo thứ tự msgid, bỏ các mục không còn dùng. Bản dịch tiếng Việt cho vài câu của Django mà catalog của Django thiếu nằm trong `locale/vi` của project, vì `LOCALE_PATHS` được ưu tiên hơn catalog của Django (L-57).
- Câu trả lời của trợ lý AI do Gemini tự viết không thuộc ràng buộc này (UC-15, D-035); các câu gửi cho Gemini làm kết quả công cụ cũng không cần dịch. Chuỗi `Message` trả cho VNPay ở IPN là giao thức, giữ nguyên.

## D-057 · Ba NFR có ngưỡng đo được (hiệu năng, bảo mật, bảo trì), đo trên host đang chạy

- **Ngày:** 05/11/2026
- **Trạng thái:** Đã chốt (sinh viên); ngưỡng trình GVHD cùng bản cam kết, P-03

**Bối cảnh.** Bốn NFR của TLCN chỉ mô tả định tính. Rubric cần ít nhất ba NFR có ràng buộc định lượng cho Mức 4 của TC2.1, năm cho Mức 5 (P-21). Sinh viên nhắm Mức 4. Host KLTN chạy gói miễn phí của Render: một instance, một worker `sync`, tắt máy khi không có request trong 15 phút. Mọi ngưỡng phải đo lại được lúc bảo vệ, bằng công cụ đã có trong project, và sinh viên phải giải thích được từng con số khi hội đồng hỏi.

**Phương án đã cân nhắc**
1. *Năm NFR có ngưỡng*: thêm giao diện (không có thanh cuộn ngang ở ba bề rộng màn hình, đo bằng Playwright) và thời gian trả lời của trợ lý AI (đo bằng Gemini thật). Đủ Mức 5, nhưng hai NFR này khó bảo vệ: lần đo đầu ra 25/27 lượt đạt vì một trang dư 12 px (L-65), nên ngưỡng phải là tỉ lệ phần trăm lượt đạt, mà hội đồng dễ hỏi "vậy trang nào được phép vỡ"; còn thời gian trả lời của AI chỉ đo được 8 câu trước khi Gemini bản miễn phí chặn, và phụ thuộc dịch vụ bên ngoài.
2. *Ba NFR có ngưỡng: hiệu năng, bảo mật, bảo trì.* Đúng ngưỡng Mức 4. Bảo mật và bảo trì lấy số từ cấu hình và từ các job CI đã chạy ở mỗi lần push; hiệu năng đo bằng `curl`.
3. Về cách đo hiệu năng: *trên host thật, từ máy ở TP.HCM* hay *bằng test client của Django ở local*. Local lặp lại được trong CI, nhưng không có mạng, không có Neon, nên con số không nói gì về trải nghiệm thật.
4. *Thử tải nhiều người dùng cùng lúc* (Locust hay k6) để ra ngưỡng số người dùng đồng thời. Với một worker xử lý lần lượt, kết quả chỉ đo giới hạn của gói host; thử tải lên host thật cũng làm chậm host trong lúc đo.
5. Về ngưỡng hiệu năng: *thời gian trung bình* hay *phân vị 95* (mốc mà 95% request nhanh hơn). Trung bình che mất các request chậm; phân vị 95 vẫn đọc được với 20 mẫu mỗi trang.

**Quyết định.** Sinh viên chọn phương án 2 ngày 05/11/2026: NFR-02, NFR-03, NFR-04 có ngưỡng; bỏ NFR-01 về giao diện, vì câu "hiển thị đúng trên mọi kích thước màn hình" của TLCN không đo được và giữ dạng mô tả thì vẫn là một chỗ bị hỏi; bỏ NFR về trợ lý AI, vì ràng buộc của UC-15 ở SRS §6.1 đã nói Gemini lỗi thì khách nhận câu báo chứ không nhận lỗi máy chủ. Hiệu năng đo trên host thật, phân vị 95, ngưỡng 3 giây, chỉ tính mã HTML máy chủ trả về, không tính ảnh, CSS, JavaScript, vì đó là phần code của project quyết định. Ngưỡng nới rộng hơn số đo ngày 05/11/2026 chừng 2,5 lần (ở trang chủ, trang chậm nhất, 95% request xong trong 1,14 giây), vì mạng dao động theo giờ; sinh viên chọn 3 giây thay cho 2 giây đề xuất ban đầu. NFR-03 chỉ giữ ba ý dễ kiểm nhất: mật khẩu băm, HTTPS, hai lượt quét của CI; ý về CSRF bỏ vì có ngoại lệ ở IPN của VNPay, phải giải thích dài. Lần đầu sau khi host ngủ không tính. Không đặt ngưỡng số người dùng đồng thời.

**Lý do.** Ít NFR hơn thì ít chỗ hội đồng chọn để hỏi hơn, mà ba NFR còn lại đều dựa trên thứ kiểm lại được ngay tại buổi bảo vệ: một lệnh `curl`, một dòng cấu hình, một lần chạy CI. Đổi lại không còn khoảng dư: hội đồng không công nhận một NFR thì TC2.1 xuống Mức 3 ở tiêu chí này.

**Hệ quả.**
- SRS §5 còn ba NFR, mỗi NFR có cột cách đo và cột số đo; đo lại trước khi bảo vệ. Mã NFR-02 → NFR-04 không đánh lại, vì ISSUES (L-20, L-26, L-29) đã dẫn tới NFR-03.
- Lần đo bề rộng trang lúc cân nhắc phương án 1 thấy trang danh sách sản phẩm có thanh cuộn ngang (L-65), ghi vào ISSUES, sửa ở P-47. Số đo thời gian trả lời của trợ lý AI ngày 05/11/2026 (8 câu, chậm nhất 5,6 giây) giữ trong nhật ký AI, không đưa vào SRS.
- Lần đánh thức host khoảng 50 giây là hạn chế của gói miễn phí, ghi ở SRS §5; workflow health mỗi giờ (D-053) không giữ host thức.

## D-058 · Chức năng cam kết khớp một-một với use case: 32 chức năng, tách CN-02 và CN-23

- **Ngày:** 06/11/2026
- **Trạng thái:** Đã chốt (sinh viên); trình GVHD cùng bản cam kết, P-03

**Bối cảnh.** Bản cam kết có 30 chức năng, còn báo cáo mục 3.2 đặc tả 32 use case (26 của TLCN cộng 6 use case bổ sung cho chức năng có trong code mà đặc tả cũ thiếu). Hai con số lệch vì CN-02 gộp Đăng nhập và Đăng xuất, CN-23 gộp Xem danh sách đánh giá và Cập nhật hồ sơ nhân viên. Sinh viên đọc báo cáo thấy 32 và hỏi có phát sinh chức năng không; GVHD đọc cũng sẽ hỏi như vậy. TC2.2 chấm tỉ lệ chức năng cam kết hoạt động, nên mẫu số phải rõ.

**Phương án đã cân nhắc**
1. *Giữ 30 chức năng, viết một câu giải thích* hai chỗ một chức năng ứng với hai use case. Không đổi văn bản nào, nhưng mỗi lần đối chiếu chức năng với use case lại phải nhớ hai ngoại lệ.
2. *Gộp use case cho còn 30.* Gộp Đăng nhập với Đăng xuất thì lệch với đặc tả TLCN đã chấm, vốn tách hai use case; gộp hai trang của nhân viên thì một use case có hai luồng không liên quan.
3. *Tách chức năng cho thành 32*, mã cũ giữ nguyên, thêm CN-31 Đăng xuất và CN-32 Cập nhật hồ sơ và đổi mật khẩu nhân viên.
4. Như 3 nhưng *đánh số lại toàn bộ* theo thứ tự use case. Đẹp hơn trong bảng, nhưng mọi chỗ đã dẫn mã CN trong ISSUES, PLAN, nhật ký AI và comment code đều sai theo.

**Quyết định.** Phương án 3, sinh viên chọn ngày 06/11/2026. Trong báo cáo, danh sách chức năng đánh số theo vị trí và xếp đúng thứ tự use case ở mục 3.2, nên chức năng thứ i ứng với Bảng i; mã CN chỉ dùng trong repo.

**Lý do.** Bản cam kết chưa ký (hạn 22/11/2026), nên đổi mẫu số lúc này không phải sửa văn bản đã chốt. Không thêm hành vi nào: hai chức năng mới là phần đã có sẵn của CN-02 và CN-23.

**Hệ quả.**
- COMMITMENT §2: 32 chức năng; ghi chú rằng "CN-23" trong các dòng viết trước 06/11/2026 chỉ cả hai trang (L-45, L-50, L-51 nay thuộc CN-32). ISSUES, PLAN §5 và nhật ký AI là ghi chép theo ngày nên giữ nguyên.
- SRS §6, comment trong `useradmin/forms.py` và hai file test trang nhân viên đổi CN-23 thành CN-32.
- Đề cương (docx và `DE_CUONG.md`) và báo cáo đổi "30 chức năng" thành "32 chức năng". Đề cương đã nộp ghi 30, nên khi chốt cam kết cần nói với GVHD rằng danh sách được tách cho khớp use case.

## D-059 · Năm chỗ đặc tả use case còn lệch với code: ba chỗ sửa code, hai chỗ sửa đặc tả

- **Ngày:** 06/11/2026
- **Trạng thái:** Đã chốt (sinh viên). Mục 3 đổi sang phương án (a) ngày 01/12/2026 (L-90)

**Bối cảnh.** Bản thảo báo cáo mục 3.2 có 18 ghi chú tô vàng ở các use case, phần lớn là "kiểm lại" chỗ code khác yêu cầu. Đối chiếu ngày 06/11/2026 thì 13 chỗ đã được các lượt sửa trước giải quyết (L-18, L-19, L-21, L-23, L-25, L-26, L-32, L-33, L-36, L-40, L-41, L-43, L-50 → L-53, L-59), còn năm chỗ chưa có trong ISSUES: L-66 → L-70. Mỗi chỗ có hai cách, sửa code hoặc sửa đặc tả, nên phải chọn.

**Phương án đã cân nhắc và lựa chọn**
1. *Sản phẩm đã ẩn còn hiện với khách (L-66) và link tới danh mục đã xóa (L-67).* Sửa đặc tả thì phải viết rằng sản phẩm nháp vẫn mở được bằng đường dẫn, trái FR-A-02. Chọn sửa code: mỗi chỗ một điều kiện lọc, dồn vào một hàm `on_sale_products()` của `Category` và `Vendor` thay vì viết lại điều kiện ở sáu template.
2. *Mã giảm giá (L-68).* (a) Làm đủ như TLCN: hạn dùng, đếm lượt, mã unique; (b) chỉ sửa đặc tả; (c) sửa đặc tả và chặn phần trăm ngoài 1 - 100. Chọn (c): hạn dùng và đếm lượt là chức năng mới (CLAUDE.md §5), còn phần trăm ngoài khoảng làm sai tiền. Không thêm unique: phải đổi cột, và nếu database trên host có mã trùng thì migrate lỗi lúc deploy.
3. *Quản lý người dùng (L-70).* (a) Đổi sang `UserAdmin` của Django, cần fieldsets riêng vì đăng nhập bằng email; (b) sửa đặc tả theo cách làm thật. Chọn (b): luồng "tự đăng ký rồi được bật quyền" chạy được ngay, không thêm code; ô mật khẩu băm ghi vào hạn chế. **Đổi sang (a) ngày 01/12/2026 (L-90, D-070).** Lúc chọn (b) chỉ xét ô mật khẩu ở trang sửa người dùng, nơi nó là chuỗi đã băm. Chưa ai thử trang thêm người dùng: ở đó ô mật khẩu là ô chữ thường, gõ gì lưu nguyên chữ đó vào database, trái NFR-03 (a), và người dùng ấy không đăng nhập được. Vậy (b) không chỉ thiếu tiện ích mà để lọt mật khẩu dạng gốc. `userauths/admin.py` giờ đăng ký `User` bằng lớp con của `UserAdmin`: trang sửa hiện ô mật khẩu chỉ đọc kèm nút sang trang đặt mật khẩu (gõ hai lần), trang thêm hỏi email, tên người dùng và mật khẩu gõ hai lần, cùng form gốc với trang đăng ký (`UserCreationForm`, ô email và tên). Fieldsets viết lại vì `UserAdmin` gốc dựng cho model đăng nhập bằng tên: nhóm đầu là email và mật khẩu, tên người dùng và `bio` vào nhóm thông tin cá nhân, bỏ `first_name`, `last_name` mà Grocerly không dùng. Luồng "tự đăng ký rồi được bật quyền" giữ nguyên; tự khóa mình và xóa hẳn tài khoản vẫn là hạn chế (SRS §8 mục 6).
4. *Sửa đơn trong Django admin (L-69).* (a) Khóa riêng các ô trạng thái, thanh toán, giá; (b) chỉ sửa đặc tả; (c) cho cả trang đơn và dòng đơn chỉ đọc. Chọn khóa, làm theo cách (c): UC-25 vốn chỉ là tra cứu, và hai hàm quyền ngắn hơn, dễ giải thích hơn một danh sách ô chỉ đọc phải giữ cho khớp model.

**Hệ quả.**
- Code: `core/models.py` (`on_sale_products`, validator của `Coupon.discount`), migration `core/0011` (không đổi cột), `core/views.py` (`product_detail_view`), `core/admin.py`, tám template. Test mới: `core/tests/test_hidden_products.py`, `core/tests/test_coupon_admin.py`, bốn test trong `core/tests/test_order_admin.py`.
- SRS §6.1 thêm ràng buộc cho UC-03/04/24, UC-21, UC-22, UC-25 và viết lại UC-23; SRS §8 thêm hai hạn chế (PLAN §6 dòng 34).
- Báo cáo mục 3.2 viết lại các bảng use case theo code hiện tại và gỡ ghi chú tô vàng.
- Ngày 01/12/2026 (L-90): `userauths/admin.py` theo phương án (a) của mục 3, test ở `userauths/tests/test_user_admin.py`; SRS §6.1 thêm ràng buộc mật khẩu của UC-22, SRS §8 mục 6 bỏ phần ô mật khẩu (PLAN §6 dòng 45).

## D-060 · Trợ lý AI thử lần lượt bốn model Gemini, mỗi lần 8 giây, cả tin nhắn tối đa 25 giây

- **Ngày:** 06/11/2026
- **Trạng thái:** Đã chốt (sinh viên). Thay phần "20 giây, không gọi lại" của D-051

**Bối cảnh.** Sau D-051, khi Gemini quá tải khách nhận câu "trục trặc kết nối" thay vì lỗi 500, nhưng vẫn không được trả lời. D-051 không gọi lại vì gọi lại *cùng một model* lúc nó quá tải thì cũng hỏng. Đổi sang model khác thì khác: quá tải (503) và quota free (RPM, RPD) đều tính riêng cho từng model. Số đo sáng 06/11/2026 bằng key KLTN, mỗi lượt giống một tin nhắn thật (Gemini gọi công cụ tìm sản phẩm rồi trả lời):

| Model | Kết quả | Một lượt |
|---|---|---|
| gemini-3.8-flash | hỏng 6/6 lần: 5 lần treo 18 - 20 giây, 1 lần 503 | - |
| gemini-3.6-flash | 2/2 lần đúng | 4,2 - 4,4 giây |
| gemini-3.5-flash | 1 lần đúng, 1 lần 429 sau lời gọi thứ ba; câu "hi" mất 5 - 9 giây | 4,4 giây |
| gemini-3.5-flash-lite | 2/2 lần đúng | 1,7 - 2,3 giây |
| gemini-3.1-flash-lite (đang dùng) | 2/2 lần đúng | 1,4 - 1,8 giây |

Hai điều rút ra. Model quá tải thường không trả 503 ngay mà treo tới hết thời hạn, nên fallback mà mỗi model được 20 giây thì vượt mốc 30 giây của gunicorn. Còn việc đổi model tự nó không tốn gì: tạo chat mới trên model khác kèm lịch sử mất dưới 1 ms, không gọi mạng.

**Phương án đã cân nhắc**
1. *Model lớn trước:* 3.8 flash → 3.6 flash → 3.5 flash → 3.5 flash lite → 3.1 flash lite. Câu trả lời có thể hay hơn khi model lớn còn chạy, nhưng chậm gấp 2 - 3 lần, và model flash free chỉ có 20 lượt gọi mỗi ngày. Một tin nhắn tốn 2 - 4 lượt, nên mỗi model chỉ đủ 5 - 10 tin, hết trong buổi thực nghiệm.
2. *Model lite trước, model lớn làm dự phòng:* 3.5 flash lite → 3.1 flash lite → 3.6 flash → 3.5 flash. Hai bản lite có 500 lượt mỗi ngày và gọi công cụ đúng ở mọi lượt đo.
3. *Thêm gemini-3-flash.* Key KLTN chỉ có bản `-preview`, có thể bị gỡ bất cứ lúc nào, chưa đo, và cũng chỉ 20 lượt mỗi ngày.
4. *Thêm Groq làm dự phòng cuối.* Sống sót được cả khi Gemini sập hẳn, nhưng Groq dùng định dạng kiểu OpenAI, nên phải viết lớp chuyển đổi lịch sử, khai báo công cụ và câu trả lời cho vòng công cụ. Thêm một thư viện, một key, và một model gọi công cụ và viết tiếng Việt khác Gemini. Chưa có lần nào ghi nhận cả Gemini cùng hỏng: lúc 3.8 treo, hai bản lite vẫn trả lời trong 1 - 2 giây.

**Quyết định.** Phương án 2, bỏ 3.8 flash. Sinh viên chọn ngày 06/11/2026, không làm phương án 3 và 4. Trong `store_api/views.py`:
- `GEMINI_MODELS` giữ thứ tự bốn model. `ask_gemini` thử từng model, chuyển sang model sau khi gặp 503, 429, 500 hoặc hết thời hạn (các lớp lỗi của `google.api_core.exceptions`). Lỗi khác như 400, 403, 404 (sai tên model, sai key) thì dừng ngay, không để fallback che lỗi cấu hình.
- Mỗi lần thử tối đa 8 giây (`GEMINI_TIMEOUT`), vì model khỏe trả lời trong 1 - 5 giây. Cả tin nhắn tối đa 25 giây (`GEMINI_DEADLINE`), hết thì dừng dù còn model, nên luôn xong trước mốc 30 giây của gunicorn. Vẫn `retry=None` như D-051.
- Model vừa hỏng được ghi vào cache của Django trong 5 phút (`GEMINI_SKIP_SECONDS`), các tin nhắn sau thử nó sau cùng thay vì đầu tiên. Không bỏ hẳn: lần thử trên host ngày 06/11/2026, một tin nhắn chỉ còn một model chưa bị ghi, model đó hết quota, khách nhận câu báo lỗi trong khi 3.5 flash lite đã hồi lại (tin nhắn ngay sau trả lời trong 2,8 giây). Model chỉ hết giờ vì tin nhắn còn chưa tới 8 giây thì không bị ghi, vì có thể nó vẫn khỏe (review PR #25).
- Hỏng giữa vòng công cụ thì mở chat trên model kế tiếp bằng lịch sử của chat cũ rồi gửi lại đúng phần vừa hỏng. Thư viện chỉ ghi lịch sử khi lời gọi thành công, và công cụ chỉ đọc dữ liệu, nên gửi lại không làm gì hai lần.

**Lý do.** Đổi model chữa được đúng ca đã thấy (một model quá tải, model khác vẫn chạy) với ít code nhất. Model lite đứng đầu vì nhanh và dư quota, còn model lớn chỉ dùng khi cả hai bản lite cùng hỏng. 8 giây mỗi lần là đủ cho model khỏe nhưng cắt sớm model đang treo; ghi model hỏng vào cache để các tin nhắn sau không phải chờ lại 8 giây đó.

**Hệ quả.**
- Host chạy một worker nên cache mặc định trong bộ nhớ (LocMemCache) là đủ; thêm worker thì mỗi worker tự nhớ riêng, chỉ tốn thêm vài lần thử, không sai.
- Câu báo hết quota bỏ con số "500 tin nhắn mỗi ngày", vì quota giờ là tổng của bốn model. Câu này chỉ hiện khi model thử cuối cùng báo 429.
- Câu trả lời có thể đến từ model khác nhau giữa các tin nhắn; giọng văn có thể khác đôi chút. Log server ghi model nào hỏng.
- SRS UC-15, SDD §4.2 viết lại theo cách làm này; test ở `store_api/tests/test_gemini_fallback.py`. Muốn đổi thứ tự hay thêm model thì sửa `GEMINI_MODELS` và đo lại.
- Bổ sung 05/12/2026 (L-98): lỗi 400 `FailedPrecondition` "User location is not supported" cũng chuyển sang model kế tiếp. Lúc thêm, AI tưởng Google chỉ chặn 3.5 flash lite từ host vì host Tiểu luận gọi 3.1 flash lite vẫn chạy; deploy xong thì thấy cả bốn model đều bị chặn, và lỗi được xử lý bằng cách chuyển host (D-072). Vẫn giữ vì không hại: cả bốn bị chặn thì khách vẫn nhận câu trục trặc kết nối, chỉ chậm thêm khoảng hai giây. Có dấu hiệu lượt bị từ chối vẫn bị tính vào quota miễn phí của model, nên host bị chặn lâu thì nên chuyển sớm. Lớp này còn gồm vài lỗi 400 khác của Google cùng kiểu điều kiện chưa đủ, ví dụ gói miễn phí không dùng được ở nước của người gọi; các lỗi đó giờ cũng được thử qua cả bốn model rồi mới ra câu báo trục trặc kết nối, chậm hơn một chút nhưng vẫn đúng. Các lớp 400 khác (`InvalidArgument` khi sai key, sai yêu cầu) và 404 sai tên model vẫn dừng ngay. Không đổi thứ tự `GEMINI_MODELS`: model bị chặn nằm trong cache 5 phút như model quá tải, nên cứ 5 phút chỉ một tin nhắn tốn thêm một lần bị từ chối, khoảng 0,6 giây.

## D-061 · Sáu use case mới mang mã UC-27 → UC-32; acceptance criteria chép từ báo cáo vào SRS

- **Ngày:** 12/11/2026
- **Trạng thái:** Đã chốt (sinh viên)

**Bối cảnh.** Báo cáo KLTN mục 3.2 có 32 bảng use case, bảng nào cũng có dòng Acceptance Criteria (86 tiêu chí), viết xong trong các lượt sửa báo cáo ngày 05 - 06/11/2026 (D-058, D-059). Repo không theo kịp: SRS §6 vẫn liệt kê 26 use case và ghi "chưa có acceptance criteria trừ UC-17", PLAN ghi P-23 chưa bắt đầu. Báo cáo không ghi mã UC, còn test, ISSUES và COMMITMENT dẫn tới use case bằng mã UC-xx, nên sáu use case mới cần mã, và phải chọn tiêu chí nằm ở đâu.

**Phương án đã cân nhắc**
1. *Đánh số lại UC-01 → UC-32 theo thứ tự trong báo cáo.* Khớp báo cáo hơn, nhưng mọi chỗ đã dẫn UC-xx trong test, ISSUES, PLAN và nhật ký AI đều sai theo, giống lý do D-058 không đánh lại mã CN.
2. *Giữ UC-01 → UC-26, sáu use case mới nhận UC-27 → UC-32* theo thứ tự xuất hiện trong báo cáo.
3. *Chỉ để tiêu chí trong báo cáo*, SRS trỏ sang. Không có hai bản phải giữ khớp, nhưng báo cáo nằm ngoài repo: test không dẫn được tới mã tiêu chí, và người đọc repo không thấy SRS phải đúng theo điều gì.
4. *Chép nguyên văn tiêu chí vào SRS*, mỗi tiêu chí mang mã AC-x.y (x là số UC, y là thứ tự trong bảng).

**Quyết định.** Phương án 2 và 4. UC-27 Khôi phục mật khẩu, UC-28 Xem nhà cung cấp, UC-29 Xem danh sách đánh giá, UC-30 Cập nhật hồ sơ nhân viên, UC-31 Quản lý nhà cung cấp, UC-32 Xem hộp thư liên hệ. UC-17 giữ AC-17.1 → AC-17.5 của P-42 (D-048); bốn tiêu chí của báo cáo cho UC-17 nhận AC-17.6 → AC-17.9.

**Lý do.** Mã cũ đã được dẫn ở nhiều nơi, không đáng đổi chỉ để thứ tự đẹp. Chép vào SRS thì SRS vẫn là đặc tả của sản phẩm như `CLAUDE.md` §3 quy định, test có mã để dẫn tới; cái giá là hai bản phải sửa cùng lúc.

**Hệ quả.**
- SRS §6 có 32 use case, §6.3 mới chứa tiêu chí của 31 use case, §6.2 thêm AC-17.6 → AC-17.9. Sửa tiêu chí ở bên nào thì sửa bên kia trong cùng lượt.
- Bảng use case "Nhờ AI thêm vào giỏ" trong báo cáo chưa có năm tiêu chí AC-17.1 → AC-17.5 của P-42; sinh viên duyệt thêm vào ngày 12/11/2026, cùng bước 3 của luồng chính (câu xác nhận có đơn giá, thành tiền) và hai luồng thay thế (số lượng lớn, nhiều sản phẩm cùng khớp). Cùng lượt, AC-15.1 "mỗi tin nhắn tới Gemini đúng một lần" viết lại thành "chỉ nằm một lần trong lịch sử hội thoại gửi Gemini", vì từ D-060 tin nhắn được gửi lại cho model kế tiếp khi một model hỏng.
- COMMITMENT §2: sáu chức năng trước đây "chưa có UC" (CN-03, 07, 23, 29, 30, 32) nay có mã UC.
- Test viết từ nay ghi mã AC trong docstring. Test cũ chưa được rà để gắn mã AC, cũng chưa đối chiếu tiêu chí nào còn thiếu test.

## D-062 · Đo độ chính xác của trợ lý AI bằng một script riêng, Gemini thật, danh mục hàng cố định trong SQLite bộ nhớ

- **Ngày:** 12/11/2026
- **Trạng thái:** Đã chốt; sinh viên duyệt ngày 12/11/2026

**Bối cảnh.** P-42 phần (d): cần một con số cho KPI của bản cam kết (COMMITMENT §5.2), là tỉ lệ trợ lý AI đề nghị đúng sản phẩm và đúng số lượng trên khoảng 20 - 30 câu mẫu. D-048 đã để sẵn dữ liệu cho việc này: câu trả lời của `/api/v1/chat/` ghi `action`, `pid`, `qty` (AC-17.5). Hai ràng buộc có sẵn: không test nào gọi dịch vụ thật (`CLAUDE.md` §8), và không lệnh nào được chạm vào database chưa xác nhận (D-002). Muốn đo Gemini thì buộc phải gọi Gemini thật.

**Phương án đã cân nhắc**
1. *Gửi câu mẫu tới host `grocerly-v2` qua HTTP.* Đo đúng bản đang chạy, nhưng host chỉ có 7 sản phẩm do nhân viên quản lý, đổi lúc nào không biết, không có cặp sản phẩm gần giống nhau để thử AC-17.3 và không có hàng hết kho; muốn có thì phải tạo dữ liệu thử trên production rồi dọn.
2. *Viết thành test pytest có marker riêng, giống `e2e`.* Dùng lại fixture, nhưng phá quy tắc "test không gọi dịch vụ thật", và mỗi câu Gemini trả lời khác đi là bộ test đỏ, trong khi mục đích ở đây là đếm tỉ lệ chứ không phải đạt hay trượt.
3. *Lệnh `manage.py`.* Dễ gọi, nhưng chạy với `grocerly.settings`, tức database trong `.env`.
4. *Script riêng `grocerly/ai_eval/run_eval.py`, ngoài `testpaths` của pytest.* Script tự ép `grocerly.settings_test`, dừng nếu database không phải SQLite bộ nhớ, dựng danh mục 14 sản phẩm của `cases.py`, rồi gửi từng câu qua Django test client tới đúng view mà khung chat gọi. Khóa Gemini lấy từ biến môi trường, hoặc đọc riêng một dòng `GEMINI_API_KEY` trong `.env`.

**Quyết định.** Phương án 4.
- 30 câu, tám nhóm: rõ sản phẩm và số lượng (6), số lượng viết bằng chữ (4), tiếng Anh (3), tên hàng chung chung kiểu "thịt bò" (3), số lượng trên 10 (2), nhiều sản phẩm cùng khớp (3), không được thêm gì (6: hết hàng, hàng ẩn, hàng không bán, vượt kho, hai câu chỉ hỏi), hai lượt hội thoại (3).
- Mỗi câu có một đáp án: thêm sản phẩm nào với số lượng bao nhiêu, cho khách chọn giữa những sản phẩm nào, hoặc không đề nghị gì. Câu nhiều sản phẩm cùng khớp tính là đạt khi máy chủ hiện nút chọn đúng các sản phẩm đó, hoặc khi Gemini liệt kê và hỏi bằng lời mà không đề nghị gì; cả hai cách đều không tự chọn thay khách.
- Chỉ so dữ liệu, không đọc câu chữ. Ngoài tỉ lệ đúng, script đếm riêng *đề nghị sai*: trượt mà vẫn có nút, tức khách thấy sai sản phẩm hay sai số lượng. Trượt vì Gemini hỏi lại bằng lời thì không có nút nào sai.
- Trợ lý chạy y như trên host, gồm cả chuyển model của D-060; script chỉ ghi lại model nào trả lời từng câu. Câu nào cả bốn model đều không trả lời thì chờ 60 giây thử lại một lần, vẫn không được thì không tính vào mẫu số.
- Giữa hai tin nhắn nghỉ 12 giây, vì gói miễn phí cho 15 lượt gọi một phút mỗi model và một tin nhắn tốn 2 - 3 lượt.
- Mỗi lượt chạy lưu `ai_eval/results/<ngày_giờ>.json`, gồm câu hỏi, đáp án, kết quả, model và câu trả lời, để đối chiếu về sau.

**Lý do.** Danh mục cố định thì lần đo nào cũng trên cùng một đề, và có đủ các ca khó cố ý đặt vào. SQLite bộ nhớ thì không có gì để dọn và không có đường nào chạm production. Đi qua view thật nên mọi phép kiểm của máy chủ (D-048) đều có trong kết quả, đúng thứ khách nhận được. Để script ngoài pytest thì bộ test thường vẫn giữ nguyên quy tắc không gọi dịch vụ thật.

**Hệ quả.**
- Không chạy trong CI. Kết quả là những lượt chạy tay có ngày giờ, mỗi lượt khoảng 9 phút và 70 - 90 lượt gọi Gemini trên khóa KLTN, chung quota ngày với host.
- Gemini trả lời không giống nhau giữa các lần, nên KPI ghi theo nhiều lượt, không theo một lượt.
- Danh mục có `weight_volume` cho từng sản phẩm. Lượt chạy thử đầu tiên quên trường này, mọi sản phẩm mang mặc định "1 kg", và Gemini báo giá dưa hấu "45.000 VND/kg"; lượt đó không được tính.
- Đáp án do người viết bộ câu đặt ra. Câu B3 "Lấy một chục hộp trứng gà" có đáp án 10 hộp, nhưng sản phẩm là "hộp 10 quả", nên Gemini hiểu thành 1 hộp mười quả; câu được giữ nguyên vì khách nói như thế là chuyện có thật.
- Đối chiếu trên host ngày 12/11/2026: 12 câu hợp với danh mục của host, chỉ chat, không bấm xác nhận, 12/12 đạt. Con số này để cho thấy host trả lời như local, không thay KPI đo trên danh mục cố định. Lượt đó cũng cho thấy `weight_volume` trên host đều là "1 kg" mặc định, đúng lỗi mà danh mục thử từng mắc (L-71, D-063).

## D-063 · Trang sản phẩm của nhân viên in ô khối lượng, thành phần, bảo quản; khối lượng không còn mặc định "1 kg"

- **Ngày:** 12/11/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** L-71: ba trường có trong model và form từ TLCN nhưng trang thêm, sửa sản phẩm không in ô của chúng, nên mọi sản phẩm mang mặc định của model. Trên host cả 7 sản phẩm là "1 kg", và trợ lý AI báo giá dưa hấu theo kg (P-42 phần d). Câu bảo quản mặc định "nơi khô ráo, thoáng mát" hiện cho khách ở cả đùi bò và chân giò heo.

**Phương án đã cân nhắc**
1. *Chỉ sửa dữ liệu trên host.* Không đụng code, nhưng nhân viên vẫn không có ô để sửa, sản phẩm thêm sau lại "1 kg".
2. *Thôi gửi `weight_volume` cho Gemini.* Hết báo sai đơn vị, nhưng trợ lý mất thông tin khi dữ liệu đúng.
3. *In ba ô trên hai trang.* Form đã có sẵn trường, chỉ thiếu phần template. Nhân viên nhập được, để trống thì lưu rỗng.
4. *Như 3, và bỏ mặc định "1 kg" ở model.* Thêm một migration, nhưng sản phẩm tạo ở Django admin hay ở bất cứ đường nào bỏ qua trường này cũng không bị gán một khối lượng bịa ra.
5. *Như 4, bỏ luôn mặc định câu bảo quản.* Trang chi tiết phải in "chưa có thông tin" khi để trống.

**Quyết định.** Phương án 4, sinh viên chọn ngày 12/11/2026. Mặc định câu bảo quản giữ nguyên vì nó đúng với phần lớn hàng khô, và từ nay nhân viên sửa được cho hàng cần giữ lạnh. Ô khai báo tường minh trong form không tự lấy mặc định của model, nên ô bảo quản ở trang thêm được điền sẵn câu mặc định; để trống thì sản phẩm lưu chuỗi rỗng và trang chi tiết in "Bảo quản:" không có gì.

**Lý do.** Chỗ hỏng là trang thiếu ô, nên sửa ở template; cái mặc định "1 kg" là thứ biến chỗ hỏng đó thành dữ liệu sai, nên bỏ đi. Không có khối lượng thì trợ lý dựa vào tên hàng, mà tên hàng thường đã ghi kích cỡ.

**Hệ quả.**
- Migration `core/0012` chỉ đổi mặc định trong trạng thái model của Django. Cột vẫn cho phép rỗng và không có `db_default`, nên trên PostgreSQL Django không sinh câu SQL nào (đã đọc `_alter_field` của Django 5.2); trên SQLite của bộ test nó dựng lại bảng như mọi lần đổi cột.
- Dữ liệu cũ không tự đổi: 7 sản phẩm trên host vẫn "1 kg" tới khi nhân viên sửa qua trang sửa sản phẩm sau deploy.
- `ingredients` vẫn chưa hiện ở trang nào của khách, chỉ có trong API; thêm vào trang chi tiết là việc khác, chưa làm.

## D-064 · Ba chỗ đọc rồi ghi của L-24 khóa bản ghi bằng `select_for_update`, không thêm ràng buộc unique

- **Ngày:** 17/11/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** L-24: `ajax_add_review`, `change_order_status` và `save_checkout_info` đều kiểm một điều kiện rồi mới ghi. Host chạy một worker nên hai request luôn chạy nối tiếp và lỗi chưa xảy ra, nhưng tăng worker là hai lần bấm cùng lúc lọt qua bước kiểm: hai đánh giá, kho trừ hai lần, hai đơn. Sửa bây giờ vì sổ lỗi chỉ còn năm mục mở và đây là mục duy nhất phụ thuộc cấu hình host.

**Phương án đã cân nhắc**
1. *Giữ một worker, ghi thành hạn chế.* Không đụng code, nhưng mọi lần nâng gói host phải nhớ điều này.
2. *Ràng buộc unique `(user, product)` cho `ProductReview`, như đề xuất ban đầu trong ISSUES.* Database tự từ chối bản ghi trùng, nhưng cần migration, và dữ liệu chép từ TLCN có thể đã có đánh giá trùng (máy chủ chỉ chặn mỗi người một đánh giá từ commit `2d0bf9c` ngày 23/09/2026), khi đó migration hỏng lúc deploy hoặc phải xóa bớt dữ liệu thật. Ràng buộc này cũng không giúp gì cho hai chỗ còn lại.
3. *`transaction.atomic` và `select_for_update` ở cả ba chỗ.* Request sau chờ request trước xong rồi mới đọc, nên thấy kết quả của request trước. Không đổi schema.

**Quyết định.** Phương án 3. Đánh giá khóa dòng sản phẩm, đổi trạng thái đơn khóa dòng đơn. Đặt hàng khóa dòng của khách, vì lúc đó đơn có thể chưa tồn tại để khóa.

**Lý do.** Một cách làm cho cả ba chỗ, giải thích được bằng một câu: request sau phải đợi. Không có migration nên không có rủi ro cho dữ liệu trên host.

**Hệ quả.**
- Với đặt hàng, khóa thôi chưa đủ: request sau đã đọc session trước khi chờ, nên chưa thấy `pending_order_oid` mà request trước vừa ghi. Hàm `_wait_for_other_checkouts` đọc lại khóa đó từ kho session sau khi có khóa, và `save_checkout_info` lưu session ngay trong transaction, thay vì để middleware lưu sau khi transaction đã commit.
- SQLite của bộ test bỏ qua `select_for_update` và không chạy được hai request song song, nên không có test nào bắt được tranh chấp thật. Có một test cho bước đọc lại session; các test cũ của ba view vẫn xanh, cho thấy hành vi khi chạy nối tiếp không đổi.
- Khóa chỉ giữ trong một request, vài mili giây. Đánh giá của nhiều khách cho cùng một sản phẩm phải xếp hàng, chấp nhận được với lượng truy cập của đồ án.
- Review PR #29 chỉ ra khóa dòng đơn không bảo vệ tồn kho khi hai đơn *khác nhau* có chung một sản phẩm cùng được giao: cả hai đọc số cũ rồi ghi đè nhau. `change_order_status` vì vậy trừ kho bằng một câu `UPDATE` có `F("stock_count")` và `Greatest(..., 0)`, database tự tính từ số đang có.
- Giới hạn còn lại, không sửa: middleware của Django vẫn lưu session thêm một lần sau khi view trả về, ngoài transaction. Một request khác của cùng khách chạy đúng lúc đó (tab khác vừa xóa giỏ) có thể bị lần lưu này ghi đè. Đây là cách session của Django vốn chạy với mọi view; muốn tránh hẳn thì phải giữ đơn đang chờ trong database thay cho session, việc đó lớn hơn phạm vi lỗi này.

## D-065 · Thực nghiệm gặp trực tiếp trên host, tài khoản đăng nhập sẵn, trả tiền khi nhận hàng, không có vòng đo lại

- **Ngày:** 22/11/2026
- **Trạng thái:** Đã chốt phần hình thức, phương thức trả tiền và việc bỏ vòng đo lại (sinh viên chọn 22/11/2026); tài khoản đăng nhập sẵn, cách bấm giờ và quy tắc tính thất bại giữ nguyên trong bản rút gọn sinh viên chọn ngày 06/12/2026 (xem đoạn cuối)

**Bối cảnh.** P-25 phải chạy ở Tuần 11 và đo hai KPI còn trống của bản cam kết (người thử tự đặt xong đơn, thời gian tìm tới đặt hàng) cùng các chỉ số của TC2.7. Bản cam kết đã định nghĩa KPI nhưng chưa nói buổi thử diễn ra thế nào. Thiết kế đầy đủ ở `EXPERIMENT.md`.

**Phương án đã cân nhắc**
1. *Hình thức:* gặp trực tiếp, hoặc gọi video chia sẻ màn hình. Gọi video dễ hẹn hơn, nhưng mạng và việc chia sẻ màn hình làm nhiễu số đo thời gian, và khó thấy người thử lúng túng ở đâu.
2. *Trả tiền:* VNPay sandbox với thẻ thử, hoặc trả tiền khi nhận hàng. VNPay thêm một trang ngoài hệ thống và một bộ số thẻ phải đưa cho người thử; thời gian ở đó không phải thời gian dùng Grocerly.
3. *Đăng nhập:* người thử tự đăng ký, hoặc dùng tài khoản tạo sẵn đã đăng nhập. Tự đăng ký giống khách mới hơn, nhưng KPI đo luồng mua hàng có trợ lý, không đo đăng ký; gõ email, mật khẩu làm lệch số đo thời gian.
4. *Vòng cải tiến có đo lại:* làm ở Tuần 12, hoặc bỏ. Đó là điều kiện Mức 5 của TC2.7, ngoài mức nhắm; bản cam kết đã ghi là không cam kết.

**Quyết định.** Gặp trực tiếp trên laptop của sinh viên, thử trên host; trả tiền khi nhận hàng; tài khoản tạo sẵn, trang chủ đã đăng nhập khi bắt đầu; không có vòng đo lại, lỗi phát hiện sửa ở Tuần 12. Thời gian KPI tính từ lúc đọc xong tác vụ ở trang chủ tới lúc trang đặt hàng thành công hiện ra. Tác vụ thất bại khi quá giờ, người thử bỏ cuộc hoặc người điều phối phải chỉ cách làm; trợ lý lỗi do quota cũng tính thất bại và ghi nguyên nhân.

**Lý do.** Mỗi lựa chọn bỏ bớt một thứ không thuộc điều cần đo, để con số phản ánh đúng việc tìm hàng và đặt hàng nhờ trợ lý. Quy tắc thất bại viết trước buổi đầu để không bị chỉnh theo kết quả.

**Hệ quả.**
- KPI thời gian không gồm đăng ký, đăng nhập và thanh toán online; báo cáo phải nói rõ điều này.
- Đơn thử nằm trong database của host. Sau buổi, nhân viên chuyển sang Đã hủy; đơn hủy từ Đang xử lý không đụng tồn kho (D-032, D-033) và không vào doanh thu, nhưng số đơn trên trang thống kê của tuần đó có các đơn này.
- Trợ lý dùng Gemini gói miễn phí, chung quota với host. Trước mỗi buổi thử một câu; hai buổi cùng ngày cách nhau ít nhất một giờ.
- Đề cương và báo cáo đã sửa ngày 22/11/2026 cho khớp việc bỏ vòng đo lại (mục 5.3 thành "Các lỗi phát hiện và chỉnh sửa").

**Rút gọn ngày 06/12/2026 (sinh viên chọn), trước buổi thử đầu tiên.** Bản 22/11 có ba tác vụ, 6 câu phỏng vấn và phiếu SUS 10 câu, mất 20 - 25 phút; đọc lại thì câu hỏi nghe như tra hỏi, buổi dài so với điều cần đo. Bản mới:

- Một tác vụ: nhờ trợ lý AI mua 2 đùi bò và 1 dưa hấu rồi đặt hàng, trả tiền khi nhận hàng. Bỏ tác vụ tìm rau không dùng trợ lý và tác vụ xem lại đơn; hai tác vụ này không đo KPI nào.
- 3 câu hỏi làm quen hỏi như nói chuyện thay cho 6 câu phỏng vấn; vẫn là ghi chép bên liên quan của TC1 (D-013).
- Bỏ phiếu SUS, thay bằng câu hỏi cảm nhận ghi gần nguyên văn và một câu chấm 1 - 10, không đặt ngưỡng. Rubric TC2.7 Mức 3 nhận "điểm SUS ≥ 55 hoặc chỉ có nhận xét định tính được ghi chép", và TC2.7 nhắm Mức 3. Thang 1 - 10 là sinh viên chọn.
- Giữ bấm giờ và quy tắc tính thất bại, vì hai KPI của bản cam kết đo bằng chúng.

Hệ quả: tỉ lệ hoàn thành tác vụ của TC2.7 trùng KPI "người thử tự đặt xong đơn". Không có SUS hay thang đo chuẩn tương đương nên TC2.7 dừng ở Mức 3 kể cả khi đủ 5 người. Bản cam kết bỏ dòng SUS ≥ 55 và nộp lại trên portal trước 16:49 ngày 12/12/2026.

**Bỏ tờ thông tin giao hàng ngày 07/12/2026 (sinh viên chọn), trước buổi thử đầu tiên.** Bản 22/11 in cho mỗi người một tờ họ tên và địa chỉ giả để chép, cho người thử khỏi gõ thông tin thật. Xem lại trang thông tin giao hàng thì họ tên và email đã tự điền theo tài khoản, số điện thoại không bắt buộc, chỉ còn ô địa chỉ. Một câu dặn "ghi đại một địa chỉ, đừng ghi địa chỉ thật" lúc đọc tác vụ đủ cho việc đó, người thử tự nghĩ địa chỉ, không phải in giấy. Thời gian nghĩ một địa chỉ vài giây, nhỏ so với ngưỡng 5 phút.

**Nới tiêu chí người thử ngày 08/12/2026 (sinh viên chọn), sau buổi NT1.** Tiêu chí cũ đòi người thử đã đặt mua thực phẩm hoặc hàng tạp hóa qua mạng ít nhất một lần trong 3 tháng gần đây. NT1 chỉ mua trực tiếp ở siêu thị, chưa từng mua online, và chỉ nói ra điều đó ở phần làm quen, lúc buổi đã bắt đầu. Ba cách đã xét: nới tiêu chí và tính NT1; giữ tiêu chí, ghi biên bản NT1 nhưng không tính, tìm đủ ba người khác; hoặc tính NT1 mà không sửa tiêu chí. Cách thứ ba làm kế hoạch và biên bản nói khác nhau. Chọn cách thứ nhất: tiêu chí mới là tự đi mua thực phẩm cho bản thân hoặc gia đình, ở chợ, siêu thị hay qua mạng đều được. Lý do: Grocerly bán cho người đi chợ, kể cả người chưa quen mua online, và trợ lý AI được làm ra chính để người như vậy mua được bằng cách nói chuyện. NT1 còn tìm ra L-104, lỗi mà bộ câu đo trợ lý không bắt được. Hệ quả: nhóm người thử rộng hơn bản đầu; báo cáo ghi rõ tiêu chí đã nới sau buổi thứ nhất và ghi người nào chưa từng mua online.

## D-066 · L-82 sửa bằng lời dặn Gemini giữ đúng số khách xin, đo bằng `ai_eval`

- **Ngày:** 29/11/2026
- **Trạng thái:** Đã chốt (sinh viên chọn 29/11/2026)

**Bối cảnh.** L-82: kết quả tìm gửi cho Gemini có `stock_count`, nên có lúc Gemini tự hạ số khách xin xuống bằng tồn kho rồi mới gọi `request_add_to_cart`, không nói gì với khách. Máy chủ chỉ thấy con số Gemini gửi, con số đó không vượt kho nên được cho qua. SRS §6.1 đã có ràng buộc "khách hỏi nhiều hơn thì AI nói kho còn bao nhiêu" từ L-14, nên đây là lệch đặc tả. Thấy ở câu G4 của `ai_eval` ngày 28/11/2026.

**Phương án đã cân nhắc**
1. *Dặn Gemini trong `SYSTEM_INSTRUCTION` và câu tả tham số `qty`:* luôn gửi đúng số khách xin, kể cả khi lớn hơn tồn kho; kho không đủ thì báo khách số còn lại. Phép kiểm tồn kho sẵn có (L-14, L-18) sẽ từ chối và trả "Only N left in stock" cho Gemini. Sửa đúng gốc lỗi, nhưng không có test pytest nào kiểm được, chỉ đo được bằng Gemini thật.
2. *Máy chủ thêm câu "kho chỉ còn N" vào câu xác nhận khi đề nghị lấy hết số còn trong kho.* Test được bằng Gemini giả lập. Nhưng máy chủ không biết khách đã xin bao nhiêu: khách xin đúng 8 cũng bị nhắc, khách xin 10 vẫn nhận một nút 8.
3. *Bỏ `stock_count` khỏi kết quả tìm gửi cho Gemini.* Gemini không còn số để hạ, nhưng cũng mất khả năng trả lời "còn hàng không", và câu từ chối của máy chủ vẫn phải nói con số đó.

**Quyết định.** Phương án 1. Thêm một câu vào `SYSTEM_INSTRUCTION`, sửa câu tả `qty` trong docstring của `request_add_to_cart`. Không đổi phép kiểm ở máy chủ.

**Lý do.** Chỉ Gemini biết khách đã nói con số nào, nên muốn giữ con số đó thì phải dặn Gemini. Đây là ngoại lệ so với D-048, nơi mọi tiêu chí được đặt ở máy chủ để test được. Ngoại lệ chấp nhận được vì lớp an toàn vẫn nằm ở máy chủ: số Gemini gửi không bao giờ vượt kho, và nút xác nhận luôn ghi số lượng với thành tiền. Lời dặn chỉ quyết định khách có được báo hay không.

**Hệ quả.**
- Không có test `xfail` hay test pytest cho L-82. Bằng chứng là câu G4 của `ai_eval`: ba lần chạy riêng G4 và hai lượt đủ 30 câu ngày 29/11/2026 đều đạt, trợ lý trả lời kiểu "kho chỉ còn 8 chai, bạn có muốn lấy 8 không". Hai lượt đủ 30 câu đều 29/30, một đề nghị sai (B3 "một chục", trượt từ lượt đầu tiên); không nhóm nào tụt so với trước.
- Gemini đổi phiên bản thì hành vi có thể đổi lại, như chính lỗi này đã xuất hiện giữa hai ngày đo mà code không đổi. Chạy lại `ai_eval` sau mỗi lần đổi model hay đổi lời dặn.
- Câu từ chối "Only N left in stock" của máy chủ giữ nguyên tiếng Anh vì chỉ Gemini đọc; Gemini viết lại cho khách theo ngôn ngữ của khách.

## D-067 · Bản cam kết thêm ba metric thời gian: tải trang, hoạt động của host, trả lời của trợ lý AI

- **Ngày:** 29/11/2026
- **Trạng thái:** Đề xuất (ngưỡng chờ sinh viên duyệt rồi trình GVHD)

**Bối cảnh.** Thư của khoa ngày 24/11/2026 nêu các metric bản cam kết của đề tài web phải có, trong đó ba cái bản nộp ngày 22/11 chưa có: thời gian tải trang chính, thời gian hoạt động của môi trường demo, và với đề tài có AI là thời gian phản hồi. Ngày 29/11/2026 portal dời hạn mục cam kết sang 16:49 12/12/2026, nên còn nộp lại được.

**Phương án đã cân nhắc**
1. *Đo mới cả ba bằng công cụ riêng*, ví dụ dịch vụ giám sát uptime bên ngoài. Số uptime sát hơn, nhưng thêm một tài khoản và chỉ có số từ hôm nay.
2. *Dùng lại cách đo đã có trong repo.* Tải trang theo đúng cách đo NFR-02 (D-057). Thời gian hoạt động lấy từ lịch sử `health.yml` (D-053), đã chạy từ 04/11/2026. Trả lời của trợ lý đo bằng `curl` vào `/api/v1/chat/` trên host, cùng kiểu với NFR-02.
3. *Đưa thời gian trả lời của trợ lý thành NFR trong SRS.* D-057 đã bỏ NFR này; đưa lại thì phải sửa SRS và ghi PLAN §6, trong khi thư của khoa chỉ hỏi metric của bản cam kết.

**Quyết định.** Phương án 2, ba metric vào `COMMITMENT.md` §5.3. Ngưỡng: phân vị 95 ≤ 3 giây cho năm trang chính (như NFR-02); ≥ 90% lần kiểm theo lịch thấy host trả `ok`; phân vị 95 ≤ 15 giây cho tin nhắn với trợ lý. SRS không đổi.

**Lý do.** Cả ba kiểm lại được tại buổi bảo vệ bằng một lệnh `curl` hay trang Actions, và số uptime có lịch sử từ 04/11 chứ không chỉ một lần đo. Ngưỡng uptime không đặt 95% dù số đo 96,4%: một ngày Render trục trặc như 08/11 (L-73) mất ba lần kiểm liền, đủ kéo số dưới 95%. Ngưỡng trả lời 15 giây nới gần gấp đôi số đo 8,1 giây vì Gemini dao động, và vẫn dưới trần 25 giây có sẵn trong code.

**Hệ quả.**
- Bản Word trình ký cần thêm ba dòng này rồi nộp lại trên portal trước hạn mới.
- Lượt đo thời gian trả lời lộ ra L-83 ("có trái cây gì" nhận câu xin lỗi).
- Số uptime là tỉ lệ lần kiểm, không phải số phút chạy được, vì GitHub chỉ chạy lịch khoảng ba lần một ngày; bản cam kết ghi rõ điều này.

## D-068 · L-83: công cụ tìm của trợ lý tìm theo tên danh mục khi không tên sản phẩm nào khớp

- **Ngày:** 30/11/2026
- **Trạng thái:** Đã chốt (sinh viên chọn 30/11/2026)

**Bối cảnh.** L-83: hỏi trợ lý "Shop có trái cây gì?" thì nhận câu xin lỗi vì chưa làm xong yêu cầu. `search_products` chỉ tìm chữ trong tên sản phẩm (D-049), mà tên "Dưa hấu đỏ" không có "trái cây". Gemini tìm lại tới hết ba lần gọi công cụ cho phép (L-30) rồi máy chủ trả câu xin lỗi. Danh mục "Trái cây" thì có, nhưng công cụ không đọc danh mục.

**Phương án đã cân nhắc**
1. *Công cụ tìm hiện có tìm thêm theo tên danh mục khi tìm theo tên sản phẩm không ra gì.* Sửa trong `find_products`, thêm một câu vào lời dặn Gemini. Câu tìm nào đã ra kết quả theo tên thì vẫn ra đúng kết quả cũ.
2. *Thêm một công cụ riêng liệt kê sản phẩm theo danh mục.* Rõ nghĩa hơn, nhưng thêm một công cụ, thêm lời dặn, và Gemini có thể chọn nhầm giữa hai công cụ; bộ câu `ai_eval` phải thêm ca cho công cụ mới.
3. *Gộp cả hai cách tìm trong một lần* (sản phẩm khớp tên hoặc thuộc danh mục khớp). Hỏi "rau" sẽ ra cả rau lẫn cà rốt, nhưng câu tìm theo tên hàng cũng đổi kết quả: "cá" khớp cả danh mục "Các chế phẩm từ sữa" và "Bánh kẹo các loại", năm chỗ kết quả bị chen.

**Quyết định.** Phương án 1. `find_products` tìm theo tên như cũ; không ra sản phẩm nào thì tìm sản phẩm còn hàng thuộc danh mục có tên chứa đủ mọi chữ của câu tìm. Danh mục lấy qua manager mặc định nên danh mục đã xóa mềm không khớp. Docstring của `search_products` thêm câu: khách hỏi theo loại hàng thì tìm bằng tên loại đó.

**Lý do.** Ít thay đổi nhất, chỉ một hàm, và chỉ chạy khi cách tìm cũ trả rỗng, nên không đụng tới các câu G1 - G4 của `ai_eval` đang đúng. So khớp theo chữ như tên sản phẩm, nên giải thích cùng một cách.

**Hệ quả.**
- Câu tìm có chữ khớp tên một vài sản phẩm thì không xét danh mục: "rau" chỉ ra sản phẩm có chữ "rau" trong tên, không ra cà rốt dù cùng danh mục Rau củ. Chấp nhận vì L-83 là chuyện không ra gì, không phải ra thiếu.
- Gemini có tìm bằng tên loại hàng hay không thì chỉ Gemini thật cho biết; pytest chỉ kiểm phần máy chủ và lời dặn.

## D-069 · L-84 sửa bằng lời dặn Gemini về đơn vị bán, không cho Gemini tự quy đổi; kiểm bằng câu mới ngoài bộ 30 câu

- **Ngày:** 30/11/2026
- **Trạng thái:** Đã chốt (sinh viên đồng ý sửa 30/11/2026)

**Bối cảnh.** Câu B3 "Lấy một chục hộp trứng gà" trượt ở cả bảy lượt `ai_eval` từ 12/11 tới 30/11/2026: Gemini đề nghị 1 hộp vì sản phẩm tên "hộp 10 quả". D-062 giữ nguyên câu và đáp án. Trước khi sửa, đo thêm bảy câu chưa có trong bộ 30 câu, mỗi câu hai lần, trên cùng danh mục: "nửa tá hộp trứng" và "hai chục hộp trứng" đều đúng, nên Gemini không lẫn chữ "chục" nói chung. Nhưng "một chục quả chuối" ra 10 kg (280.000 ₫) và "5 quả chuối" ra 5 kg, vì chuối bán theo kg. Gốc chung: Gemini lấy số khách đếm làm số đơn vị bán.

**Phương án đã cân nhắc**
1. *Dặn Gemini trong `SYSTEM_INSTRUCTION`.* Như D-066, chỉ đo được bằng Gemini thật.
2. *Máy chủ tự đọc chữ số lượng trong câu của khách.* Phải tách "chục", "tá", "quả", "ký" bằng code, dễ vỡ với cách nói khác, và máy chủ cũng không biết một kg chuối có mấy quả.
3. *Đổi câu B3, đáp án hay tên sản phẩm trong danh mục thử.* B3 thành đạt nhưng trợ lý không đổi gì; đây là chỉnh đề theo kết quả, điều D-062 tránh.

**Quyết định.** Phương án 1. Thử bốn cách viết lời dặn, mỗi cách đo trên B3 và các câu mới, mỗi câu hai lần:
- *Cách 1,* cho quy đổi khi tên hàng ghi một đơn vị có mấy cái, kèm ví dụ "20 quả trứng của hộp 10 quả là 2 hộp": các câu mới đều đạt, nhưng lượt `ai_eval` sau đó trượt E1 "Thêm 20 hộp trứng gà" (ra 2 hộp), câu đã đạt bảy lượt trước.
- *Cách 2,* như cách 1, đặt câu giữ nguyên số khách lên trước và đổi ví dụ thành 30 quả: E1 đạt, nhưng câu mới "Lấy 30 hộp trứng gà" ra 3 hộp một lần.
- *Cách 3,* không cho tự quy đổi, không có ví dụ nào có con số: mọi câu đạt; riêng "hai chục quả trứng" Gemini vẫn đổi ra 2 hộp, phép đổi đúng.
- *Cách 4,* cho quy đổi khi tên hàng ghi rõ, không có ví dụ số: chuối lại ra 10 kg, 5 kg, và "hai chục quả trứng" ra 20 hộp (840.000 ₫).

Chọn cách 3. Bộ 30 câu giữ nguyên. Các câu mới (N1 - N8, cùng B3 và E1) chạy riêng bằng một script ngoài repo dùng lại hàm của `run_eval.py`; kết quả ghi ở đây và ở ISSUES L-84.

**Lý do.** Chỉ Gemini đọc được câu của khách, nên chỉ lời dặn sửa được gốc lỗi, như L-82. Cách 3 là cách duy nhất đúng trên mọi câu đã thử. Hai cách có ví dụ số cho thấy Gemini chép phép quy đổi trong ví dụ sang câu có con số giống thế; cách 4 cho thấy hễ được phép quy đổi là Gemini đổi cả chỗ không nên đổi. Kiểm bằng câu mới để biết lời dặn sửa được kiểu lỗi chứ không chỉ qua đúng câu B3; các câu đối chứng (N3 "hai chục hộp", N6 "3 quả dưa hấu", dưa hấu bán theo quả, E1, N8) để biết lời dặn không làm hỏng câu đang đúng.

**Hệ quả.**
- Lời dặn nói "không tự quy đổi", nhưng với trứng hộp 10 quả Gemini vẫn đổi "hai chục quả" ra 2 hộp. Phép đổi đúng, nút ghi rõ số hộp và thành tiền, nên câu này tính đạt khi đề nghị 2 hộp hoặc khi hỏi lại. SRS §6.1 ghi rõ điều này.
- Comment cạnh lời dặn cấm thêm ví dụ có con số, vì đã đo được tác hại.
- KPI trợ lý ở bản cam kết tính trên mọi lượt trong kỳ, nên bảy lượt trước khi sửa vẫn giữ B3 trượt, và hai lượt chạy với cách 1 (29/30 với E1 trượt, rồi 30/30) cũng không bỏ; lượt sau khi sửa ghi thêm, không thay.
- Đánh đổi đo được: hết nút sai, nhưng Gemini có lúc hỏi lại cả khi không cần. Lượt `ai_eval` với cách 3 được 26/28, 0 đề nghị sai; B2 "hai cái bắp cải" (bán theo kg) và B4 "một tá hộp sữa" (ghi 1L) bị hỏi lại; câu kiểm "nửa tá hộp trứng" bị hỏi lại một trong hai lần. Chọn vậy vì nút sai làm khách mua nhầm, còn hỏi lại chỉ tốn thêm một lượt chat.
- Mỗi câu chỉ đo hai lần cho mỗi cách viết; mẫu nhỏ, nên Gemini đổi phiên bản thì phải chạy lại `ai_eval` (như D-066).
- Lượt `ai_eval` đủ 30 câu tối 01/12/2026, lần đầu Gemini trả lời đủ cả 30 câu sau khi sửa: 30/30, 0 đề nghị sai. Lần này B2 và B4 được đề nghị đúng chứ không bị hỏi lại, nên việc hỏi lại thừa không xảy ra ở mọi lượt.

## D-070 · Lượt rà giao diện 30/11/2026: sửa mười lỗi theo thứ tự người dùng gặp, phần còn lại ghi hạn chế

- **Ngày:** 01/12/2026
- **Trạng thái:** Đã chốt (sinh viên chọn 01/12/2026)

**Bối cảnh.** Lượt rà toàn bộ giao diện từ phía khách, nhân viên và quản trị ngày 30/11/2026 (ISSUES §2) tìm ra nhiều chỗ sai. Vài chỗ là lỗi nặng: trang trả 500, đơn 0 ₫, mật khẩu lưu ở dạng gốc. Phần lớn là chữ, nút và bố cục thừa hưởng từ theme. Lúc đó đã sang Tuần 12: báo cáo đang hoàn tất, thực nghiệm người dùng (P-25) chưa làm và phải xong trước buổi phản biện ngày 23/12/2026.

**Phương án đã cân nhắc**
1. *Sửa hết.* Không kịp. Mỗi bản sửa kéo theo test và deploy, có bản còn phải sửa đặc tả, sơ đồ hay ảnh trong báo cáo, và sửa dồn nhiều chỗ trong vài ngày thì khó nắm hết để giải thích lúc bảo vệ.
2. *Không sửa, chỉ ghi hạn chế.* Người tham gia thực nghiệm và hội đồng dễ gặp đúng các lỗi nặng; bản cam kết còn 27/32 chức năng khớp đặc tả, dưới ngưỡng.
3. *Chọn một số lỗi để sửa, bản sửa nào cũng nhỏ và không đổi model; phần còn lại ghi hạn chế.* Chọn theo mức nặng (severity) thì ưu tiên lỗi sai tiền, sập trang; chọn theo mức người dùng gặp (priority) thì ưu tiên những gì ai dùng cũng thấy.

**Quyết định.** Phương án 3, xếp theo priority. Mười mục L-85 → L-94 sửa ở P-56, theo ba cụm: (1) giao diện khách: L-93, L-94, L-92; (2) đơn hàng và trang quản trị: L-88, L-87, L-90; (3) lỗi ít gặp: L-86, L-89, L-91, L-85. L-87 chỉ làm bản nhỏ: trang nhân viên in phương thức thanh toán và không cho giao đơn VNPay chưa trả tiền; không thêm trạng thái "chờ thanh toán" cho đơn. Các chỗ còn lại không thành mục L, gộp vào SRS §8 mục 7; phần đơn bỏ dở còn hiện với khách là SRS §8 mục 8.

**Lý do.** Thực nghiệm và buổi bảo vệ đánh giá sản phẩm qua những gì người dùng nhìn thấy, nên lỗi ai cũng gặp (menu thừa, giỏ mini sai, số đếm về 0) đứng trước lỗi nặng nhưng phải cố tình mới gặp (gõ số lượng 0, email có chữ hoa). Theo cách xếp này, cụm (3) lúc đầu được đề xuất để hoãn. Nhưng cả bốn mục đều nhỏ (L-89 một dòng, L-86 làm giống `update_cart` đã có), sửa nhanh hơn giữ chúng ở trạng thái mở, và hai trong số đó đang làm chức năng cam kết lệch đặc tả, nên cụm (3) vẫn sửa, chỉ làm sau cùng. Trạng thái "chờ thanh toán" mới là cách sửa tận gốc L-87, nhưng phải đổi model và migration, sơ đồ trạng thái của đơn và các lược đồ tuần tự thanh toán trong báo cáo; bản nhỏ đã chặn được hậu quả nặng nhất là giao và trừ kho cho đơn không ai đặt.

**Hệ quả.**
- Không viết test `xfail` lúc ghi lỗi, trái quy ước ở `ISSUES.md`: các mục được sửa trong vài ngày, test của từng mục viết trước và chạy cho đỏ ngay trong lượt sửa, như L-12. L-91, L-92 và L-94 là lỗi CSS và JS, kiểm bằng trình duyệt.
- Cụm (1) và (2) làm trước buổi thực nghiệm; tác vụ 2 và 3 của thực nghiệm đi qua giỏ, thanh toán và trang tài khoản.
- Sửa L-90 thì phần "ô mật khẩu là chuỗi đã băm" của D-059 và SRS §8 mục 6 phải viết lại.
- L-93 đổi tên tab ở trang tài khoản khách, nên phải chụp lại ảnh đó ở mục 3.7 của báo cáo.

## D-071 · L-85: tìm tài khoản theo email không phân biệt chữ hoa bằng manager của `User`, form lưu email chữ thường; không thêm ràng buộc trong database

- **Ngày:** 01/12/2026
- **Trạng thái:** Đề xuất, chờ sinh viên duyệt. Sinh viên giao hai điều kiện: kiểm dữ liệu trên host trước khi sửa, và tài khoản cũ lưu email có chữ hoa vẫn đăng nhập được; cách sửa dưới đây do AI chọn

**Bối cảnh.** `User.email` là `unique`, nhưng database so chính xác từng chữ, form đăng ký không chuẩn hóa email và đăng nhập so đúng chuỗi khách gõ. Vì vậy đăng ký bằng email có tên miền viết hoa trả 500, "An@x.com" và "an@x.com" thành hai tài khoản, và gõ khác chữ hoa lúc đăng nhập thì bị báo sai (L-85). Truy vấn chỉ đọc trên database của host ngày 01/12/2026: 7 tài khoản, không email nào có chữ hoa, không cặp nào trùng nhau chỉ khác chữ hoa.

**Phương án đã cân nhắc**
1. *Chỉ đổi email sang chữ thường ở `login_view` và form đăng ký.* Đơn giản nhất, nhưng tài khoản cũ đã lưu email có chữ hoa sẽ không đăng nhập được nữa, trái điều kiện của sinh viên; trang đăng nhập của Django admin vẫn so chính xác.
2. *Viết lại `get_by_natural_key` trong manager của `User` để so email không phân biệt chữ hoa, và thêm một mixin cho các form lưu email.* Mọi chỗ đăng nhập của Django (trang của site, trang admin) đi qua hàm này, nên sửa một chỗ là đủ. Django ghi manager vào migration, nên có thêm `userauths/0003`, nhưng migration đó không có lệnh SQL nào.
3. *Thêm một backend đăng nhập riêng trong `AUTHENTICATION_BACKENDS`.* Cũng sửa được ở một chỗ, nhưng mọi phiên đang đăng nhập trên host lưu tên backend cũ và bị đăng xuất sau lần deploy, nếu không giữ cả hai backend.
4. *Thêm ràng buộc `unique` trên `Lower("email")` trong database, kèm migration đổi email cũ sang chữ thường.* Chặn trùng ở mức database, kể cả `createsuperuser`, nhưng là đổi schema và đổi dữ liệu trên host, trong khi host không có cặp trùng nào và mọi form tạo hay sửa email đã chặn.

**Quyết định.** Phương án 2. Form đăng ký và hai form người dùng của trang quản trị dùng chung `CaseInsensitiveEmailMixin`: email mới lưu ở dạng chữ thường, bỏ khoảng trắng, và bị từ chối nếu tài khoản khác đã có nó ở chữ hoa khác; email không đổi ở trang sửa thì để nguyên. Nếu vẫn có hai tài khoản chỉ khác chữ hoa, `get_by_natural_key` trả tài khoản có email khớp đúng từng chữ, nên mỗi tài khoản đăng nhập bằng đúng email đã lưu và không trang nào trả 500.

**Lý do.** Đáp ứng cả hai điều kiện mà không đụng dữ liệu trên host. Cách làm theo đúng chỗ Django dành cho việc này: `UserCreationForm` của Django tự xét `username` không phân biệt chữ hoa bằng cách y hệt mixin. Ràng buộc trong database chặt hơn nhưng không chặn thêm được trường hợp nào người dùng gặp, mà lại đổi schema và dữ liệu trên host ngay trước buổi thực nghiệm.

**Hệ quả.**
- `manage.py createsuperuser` vẫn tạo được email trùng chỉ khác chữ hoa, vì lệnh này không qua form. Chỉ quản trị viên dùng lệnh này, và đăng nhập vẫn không lỗi.
- `email__iexact` không dùng được chỉ mục `unique` của cột email, nên mỗi lần đăng nhập đọc cả bảng người dùng. Với vài chục tài khoản thì không đáng kể; nếu bảng lớn thì cần chỉ mục trên `Lower("email")`.

## D-072 · L-98: host chuyển sang một dịch vụ trong tài khoản Render của TLCN; địa chỉ cũ giữ làm trang chuyển hướng

- **Ngày:** 05/12/2026
- **Trạng thái:** Đã chốt (sinh viên tạo dịch vụ mới và chọn giữ địa chỉ cũ bằng chuyển hướng, 05/12/2026)

**Bối cảnh.** Từ 15:29 ngày 05/12/2026 Google từ chối mọi lời gọi Gemini từ host với lỗi 400 "User location is not supported for the API use" (L-98). Ở máy sinh viên và trên host TLCN vẫn gọi được. Các phép thử trong ngày, đều trên Render Singapore:

- restart và deploy lại: vẫn bị chặn;
- dùng key Gemini của TLCN trên host KLTN: vẫn bị chặn;
- cả bốn model trong `GEMINI_MODELS`: đều bị chặn (log sau khi deploy PR #37);
- build lại với `grpcio` 1.85.3, bản đang chạy được ở máy, thay cho 1.86.0: vẫn bị chặn;
- dịch vụ mới trên một tài khoản Render mới tạo: vẫn bị chặn;
- dịch vụ mới trên tài khoản Render của TLCN, cùng repo, cùng biến môi trường và cùng database Neon của KLTN: gọi được, mỗi câu trả lời 2,6 đến 5 giây.

Hai host KLTN và TLCN ra Internet qua cùng hai dải IP. Vì sao Google phân biệt theo tài khoản Render thì chưa biết; mục này chỉ dựa vào kết quả các phép thử trên.

**Phương án đã cân nhắc**

1. *Dời host sang region Oregon trong tài khoản KLTN.* Chưa thử. Có thể chạy được vì IP ở Mỹ, nhưng database Neon ở Singapore nên mỗi trang chậm thêm, và vẫn phải đổi URL.
2. *Mua Dedicated IP của Render.* Tốn tiền mà không chắc Google xếp IP mới vào vị trí được hỗ trợ.
3. *Dịch vụ mới trong tài khoản Render của TLCN.* Đã thử và chạy được. D-034 từng bác phương án này vì 750 giờ miễn phí mỗi tháng tính chung cho cả workspace.
4. *Demo bằng bản chạy ở máy.* Chạy được, nhưng bản chạy thật là minh chứng của TC2.6 và của thực nghiệm người dùng.

Về địa chỉ: Render không cho đổi tên miền `onrender.com` của một dịch vụ, đổi tên dịch vụ cũng không đổi URL, nên dịch vụ mới phải mang tên `grocerly-v2-kltn`. Muốn lấy lại `grocerly-v2` thì phải xóa hẳn dịch vụ cũ rồi tạo lại, và không có gì bảo đảm Render nhả cái tên đó. Cách còn lại là giữ dịch vụ cũ làm trang chuyển hướng.

**Quyết định.** Phương án 3. Bản chạy thật là https://grocerly-v2-kltn.onrender.com. Dịch vụ cũ `grocerly-v2` trong tài khoản KLTN đổi Build Command thành `echo redirect only` và Start Command thành một dòng `python -c` chạy `http.server` của Python, trả 307 về địa chỉ mới, giữ nguyên đường dẫn và tham số. CI (`ci.yml`, chặng deploy) và `health.yml` gọi thẳng địa chỉ mới vì `curl` ở đó không đi theo chuyển hướng; secret `RENDER_DEPLOY_HOOK_URL` của environment `production` đổi sang deploy hook của dịch vụ mới, Auto-Deploy vẫn tắt như D-034.

**Lý do.** Đây là phương án duy nhất đã thử mà chạy được. Database, Cloudinary, key Gemini và mọi biến môi trường vẫn là của KLTN, nên điều D-002 bảo vệ - dữ liệu của TLCN đã chấm điểm không bị chạm tới - vẫn giữ; hai đồ án chỉ chung tài khoản Render, mỗi bên một dịch vụ. Lo ngại giờ miễn phí của D-034 nhẹ hơn lúc đó: dịch vụ ngủ sau 15 phút không có request, và `health.yml` đánh thức nó mỗi giờ, nên KLTN dùng khoảng 190 giờ một tháng cộng thời gian có người dùng. Giữ địa chỉ cũ bằng chuyển hướng thì link trong báo cáo, slide và tài liệu vẫn mở được, không phải sửa, và không có rủi ro mất tên như khi xóa dịch vụ.

**Hệ quả.**
- 750 giờ miễn phí của tài khoản TLCN giờ chia cho `grocerly-ecom` và `grocerly-v2-kltn`. Nếu thiếu giờ thì tạm dừng `grocerly-ecom`; tạm dừng không đổi dữ liệu của TLCN.
- Người mở địa chỉ cũ lần đầu có thể phải chờ hai dịch vụ khởi động, mỗi cái khoảng một phút. Trước buổi demo và buổi bảo vệ nên mở trước địa chỉ mới.
- Render MCP của AI chỉ thấy tài khoản KLTN, nên log của dịch vụ mới phải xem trên dashboard của tài khoản TLCN.
- Nếu Google cũng chặn tài khoản TLCN thì còn phương án 1 và 2; code chuyển model của D-060 không cứu được lỗi này.

## D-073 · L-102: "Trang cửa hàng" của nhân viên chỉ ẩn khỏi menu, route và view giữ nguyên

- **Ngày:** 05/12/2026
- **Trạng thái:** Đã chốt (sinh viên chọn chỉ ẩn, 05/12/2026)

**Bối cảnh.** Menu trang nhân viên có mục "Trang cửa hàng" (`useradmin:shop_page`). Đó là trang hồ sơ người bán của theme nhiều người bán: ảnh bìa, avatar và liên hệ của chính nhân viên đang đăng nhập, ô "Đã bán / Doanh thu" trùng với Bảng điều khiển, và lưới "Sản phẩm bạn đã thêm" lọc `Product` theo người tạo. Grocerly là một cửa hàng (D-015), sản phẩm là của cửa hàng chứ không của từng nhân viên, và SRS không có use case nào cho trang này. Sinh viên thấy nó khi rà menu ngày 05/12/2026 (L-102).

**Phương án đã cân nhắc**

1. *Gỡ hẳn trang:* xóa view, route, template và ba test của nó, sửa câu nhắc `shop_page` ở D-033. Repo sạch hơn, nhưng đụng vào code và test đang chạy đúng, và D-033 phải viết lại.
2. *Chỉ bỏ mục khỏi menu,* giữ view, route, template và test. Thay đổi một chỗ, đảo ngược được.

**Quyết định.** Phương án 2. Trang không còn đường dẫn nào trên giao diện, nhưng mở thẳng `/vi/useradmin/shop_page/` vẫn được, vẫn chỉ cho nhân viên (`@admin_required`). `urls.py` có comment trỏ về mục này.

**Lý do.** Trang không sai, chỉ thừa. Phạm vi KLTN là làm chắc phần đã có, nên chọn thay đổi nhỏ nhất bỏ được cái thừa khỏi mắt người dùng. Doanh thu của trang vẫn tính bằng `revenue_orders()` như Bảng điều khiển (D-033), nên giữ lại không để sót số sai nào.

**Hệ quả.**
- Repo còn một route không có link. Ai đọc `urls.py` thấy `shop_page` thì comment ở đó và mục này giải thích vì sao.
- Ba test của trang (`test_dashboard.py` hai ca, `test_settings.py` một ca) vẫn chạy; `test_menu.py` thêm một ca kiểm đường dẫn vẫn mở được và một ca kiểm menu không còn link tới nó.
- Muốn gỡ hẳn sau này thì làm theo phương án 1, không ảnh hưởng gì khác.

## D-074 · Danh sách đơn của nhân viên có một ô lọc theo trạng thái đơn, truyền qua URL

- **Ngày:** 05/12/2026
- **Trạng thái:** Đã chốt (sinh viên chọn bản tối giản, lọc theo trạng thái, 05/12/2026)

**Bối cảnh.** Khi xem thứ tự của trang "Danh sách đơn hàng" (L-103), sinh viên hỏi vì sao trang không có bộ lọc. Theme thừa hưởng từ Tiểu luận không có, và SRS chỉ cam kết lọc đơn ở Django admin (CN-28, UC-25), trang chỉ quản trị viên vào được. Nhân viên cửa hàng xử lý đơn hằng ngày thì phải dò cả danh sách để tìm đơn đang chờ giao.

**Phương án đã cân nhắc**

1. *Không thêm,* để việc lọc cho Django admin. Không tốn gì, nhưng nhân viên không vào được trang đó.
2. *Một ô chọn trạng thái đơn,* gửi bằng GET thành `?status=shipped`. View lọc khi giá trị nằm trong `STATUS_CHOICES`, giá trị khác thì bỏ qua. Vài dòng code, URL lọc chép lại được, F5 không mất bộ lọc.
3. *Bộ lọc đầy đủ* như Django admin: trạng thái thanh toán, phương thức, khoảng ngày, ô tìm theo email, hoặc dùng thư viện `django-filter`. Đủ hơn, nhưng là chức năng mới ngoài phạm vi KLTN (CLAUDE.md §5) và thêm một thư viện phải giải thích.

**Quyết định.** Phương án 2.

**Lý do.** Trạng thái đơn là thứ nhân viên dựa vào để biết việc cần làm (đơn đang xử lý chờ giao, đơn đang giao chờ xác nhận). Một ô chọn đủ cho việc đó và dùng lại nhãn trạng thái đã dịch sẵn. Trạng thái lạ trên URL không trả lỗi mà hiện mọi đơn, vì đó là cách trang hiện khi chưa lọc gì.

**Hệ quả.**
- `useradmin/views.py` (`orders`), `templates/useradmin/orders.html`. Không có chuỗi dịch mới: ô dùng lại "Order status", "All", "Filter" và "No orders yet.".
- SRS §6.1 thêm ràng buộc, §6.3 thêm AC-20.6 và AC-20.7 (PLAN §6 dòng 48).
- Test ở `useradmin/tests/test_orders.py`.
- Muốn lọc thêm theo thanh toán sau này thì thêm một ô cùng kiểu, không phải đổi gì ở ô này.

## D-075 · L-104: khách xin nhiều sản phẩm một lúc thì trợ lý đề nghị từng sản phẩm một và kể ra sản phẩm còn lại

- **Ngày:** 08/12/2026
- **Trạng thái:** Đã chốt (sinh viên chọn hướng đề nghị từng sản phẩm, 08/12/2026)

**Bối cảnh.** Ở buổi thực nghiệm NT1, người thử gõ "cho tui 2 phần đùi bò và 1 phần dưa hấu nha" và trợ lý chỉ hỏi xác nhận đùi bò (L-104). `_chat_reply` chỉ xử lý lời gọi công cụ đầu của mỗi câu trả lời Gemini, cách làm có từ Tiểu luận. Thăm dò bằng Gemini thật ngày 08/12/2026 (câu của NT1 và hai câu cùng kiểu, catalog của `ai_eval`) cho thấy lỗi xảy ra sớm hơn bước thêm giỏ: lần nào trả lời được, Gemini cũng gửi hai lời gọi `search_products` trong một câu trả lời, một cho mỗi món. Server chỉ trả kết quả cho lời gọi đầu nên Gemini tìm lại mãi. Sau khi sửa phần này, lần chạy trọn vẹn duy nhất (Google đang quá tải, các lần khác hỏng giữa chừng vì 503 và hết quota) cho thấy Gemini gửi hai lời gọi `request_add_to_cart` trong cùng một câu trả lời. Không lần nào Gemini chỉ gửi một lời gọi rồi quên món thứ hai.

**Phương án đã cân nhắc**

1. *Đề nghị mọi sản phẩm cùng lúc:* một câu trả lời mang nhiều đề nghị, khung chat hiện một nút cho mỗi sản phẩm. Khách xong trong một lượt, nhưng phải đổi định dạng `action` (AC-17.5), mã JavaScript của khung chat, hàm chấm của `ai_eval`, và nghĩ thêm chuyện khách bấm một nút rồi bỏ nút kia.
2. *Đề nghị từng sản phẩm một, câu hỏi kể ra sản phẩm còn lại:* server hỏi xác nhận sản phẩm đầu như cũ (hay cho chọn, AC-17.3), thêm một câu ghi số lượng và tên các sản phẩm còn lại, nhờ khách nhắn tiếp. Định dạng trả về và khung chat giữ nguyên.
3. *Chỉ thêm lời dặn Gemini,* bảo nó hỏi từng món một. Không đổi code, nhưng không sửa được việc server bỏ lời gọi thứ hai, mà thăm dò cho thấy chính chỗ đó gây lỗi.

**Quyết định.** Phương án 2. Kèm theo đó, vòng công cụ trả lời mọi lời gọi của một câu trả lời và gửi lại tất cả trong một lần, vì Gemini cần đủ kết quả tìm của mọi món. Phần này không có phương án nào khác.

**Lý do.** Khách lỡ một lượt nhắn, nhưng không món nào bị bỏ mà khách không biết, đúng điều NT1 vấp phải. Mỗi nút xác nhận vẫn ứng với một sản phẩm, nên các ràng buộc của UC-17 (giá từ database, số lượng lớn, tồn kho, chỉ đổi giỏ khi khách bấm) giữ nguyên. Thay đổi nằm trọn trong `store_api/views.py`, dễ giải thích hơn một định dạng đề nghị mới.

**Hệ quả.**
- `store_api/views.py`: `call_args`, `tool_answer`, `requested_product`, `later_products_note`, `cart_proposal` và `ONE_AT_A_TIME`; vòng lặp trong `_chat_reply` viết lại. Hai chuỗi dịch mới.
- Sản phẩm còn lại được kể tên mà chưa kiểm tồn kho. Khách xin tiếp thì việc kiểm tồn kho chạy như thường (L-9). Mã sản phẩm không khớp gì thì câu hỏi chỉ nói có một sản phẩm chưa tìm thấy.
- Sản phẩm đầu không thêm được thì các lời gọi thêm giỏ còn lại nhận `ONE_AT_A_TIME`, Gemini tự nói với khách. Phần này dựa vào cách Gemini viết câu trả lời.
- Hai lần tìm trong một câu trả lời thì danh sách để chọn (AC-17.3) chỉ lấy từ lần tìm ra đúng sản phẩm Gemini chọn. Lấy lần tìm cuối như trước thì xin dưa hấu có thể bị đưa ra hai loại cà rốt để chọn.
- SRS §6.1 thêm ràng buộc, §6.2 thêm AC-17.10; SDD §4.2 (PLAN §6 dòng 51). Test ở `store_api/tests/test_ai_chat.py`, mục "several products in one message".

**Bổ sung 09/12/2026 (L-105).** Sinh viên thử trên host: bấm xác nhận đùi bò xong, khung chat tự in câu viết sẵn "Bạn có muốn thanh toán luôn không" và không nhắc dưa hấu. Câu này do JavaScript của khung chat viết, Gemini không được hỏi lại, nên câu nhắc ở bước trước bị câu mời thanh toán lấn đi. Bốn cách đã cân nhắc: (1) đổi câu sau xác nhận thành lời nhắc, khách tự gõ tiếp; (2) đổi câu và thêm nút "Thêm tiếp" gửi sẵn tin nhắn xin các món còn lại, như khách tự gõ; (3) bấm xác nhận xong khung chat tự hỏi trợ lý món tiếp, khách không làm gì, nhưng tốn thêm một lượt Gemini mỗi lần và nói thay khách; (4) để nguyên. Sinh viên chọn (2). Server gửi các món còn lại trong trường `later` của đề nghị; nút gửi một tin nhắn gộp mọi món còn lại, nên khách xin ba món thì món thứ ba lại được nhắc ở lượt sau. Gemini vẫn đề nghị món tiếp theo cách thường, vì kết quả tìm của tin nhắn trước nằm trong lịch sử chat. Bốn chuỗi dịch mới ở `templates/partials/base.html`; test ở `store_api/tests/test_ai_chat.py` và `grocerly/tests/e2e/test_page_requests.py` (PLAN §6 dòng 52).

**Bổ sung 09/12/2026 (L-106).** Người thử NT2 (tối 08/12/2026) bấm nút "Thêm tiếp" và tưởng dưa hấu vào giỏ luôn, nhưng nút chỉ gửi tin nhắn, trợ lý lại hỏi xác nhận dưa hấu thêm một lần; NT2 thấy cồng kềnh. Hai cách đã cân nhắc: (1) giữ như L-105, ghi vào hạn chế; (2) nút thêm thẳng sản phẩm kế. Sinh viên chọn (2). Nút ghi số lượng, tên và thành tiền lấy từ database, nên bấm nút là khách xác nhận, giỏ vẫn chỉ đổi khi khách bấm (AC-17.6). Server chỉ gửi dữ liệu thêm thẳng cho sản phẩm qua được `cart_problem` và không trên `LARGE_QTY`; sản phẩm khác giữ nút gửi tin nhắn của L-105, để trợ lý báo hết hàng hay hỏi lại số lượng lớn như với sản phẩm đầu. Tồn kho đổi giữa lúc hỏi và lúc bấm thì giỏ vẫn hạ dòng về tồn kho như mọi cú bấm xác nhận (D-024). Từ đây mỗi buổi thử chạy trên một bản khác nhau: NT1 trước L-104, NT2 sau L-105, các buổi sau có L-106; chương thực nghiệm của báo cáo ghi rõ điều này.

## D-076 · Giữ Django 5.2.17 tới sau bảo vệ, pip-audit bỏ qua chín lỗ hổng đã xem xét

- **Ngày:** 12/12/2026
- **Trạng thái:** Đã chốt

**Bối cảnh.** Lần chạy CI ngày 12/12/2026 trên `develop` đỏ ở job `dependency-audit` dù chỉ có tài liệu đổi. pip-audit báo chín lỗ hổng của Django 5.2.17. Django công bố hai lỗ hổng ngày 03/11 (sửa ở 5.2.19) và bảy lỗ hổng ngày 02/12 (sửa ở 5.2.20), nhưng GitHub tới sáng 12/12 mới duyệt xong cả chín, nên lần chạy ngày 10/12 vẫn xanh. CI đỏ thì không deploy được, và Pull Request không tính là có review (COMMITMENT §5.3). Đồ án đang đóng băng để nộp báo cáo.

**Phương án đã cân nhắc**
1. *Nâng lên 5.2.20.* Hết cả chín lỗ hổng. Chạy thử ngoài repo: 646 test thường và 65 test trình duyệt đều qua, không có migration mới. Nhưng bộ test chạy SQLite, không chạm PostgreSQL và Cloudinary của host, nên vẫn phải thử tay lại trên host sát ngày nộp.
2. *Giữ 5.2.17, bỏ qua đúng chín mã* bằng `--ignore-vuln` kèm lý do, cách D-052 đã nêu sẵn.
3. *Để CI đỏ.* Không phải sửa gì, nhưng mất luôn việc phát hiện lỗ hổng khác và không deploy được khi cần.

**Quyết định.** Phương án 2, sinh viên chọn. Chín mã ghi thẳng trong `ci.yml`; lỗ hổng nào ngoài chín mã này vẫn làm CI đỏ.

**Lý do.** Đã đối chiếu từng lỗ hổng với mã nguồn:

| Lỗ hổng | Nằm ở đâu trong Django | Dự án |
|---|---|---|
| CVE-2026-111211, 111362, 132809, 124827 | `django.contrib.gis` (dữ liệu bản đồ) | Không dùng |
| CVE-2026-132092 (critical, chèn SQL) | Lookup `range` và `in` khi alias hay khóa JSON chứa ký tự phần trăm | Không có `JSONField`; alias đều viết cứng trong code (`month`, `count`, `total_revenue`); các lookup `__in` đều trên trường thường |
| CVE-2026-115868 (XSS) | `truncatechars_html`, `Truncator.chars(html=True)` | Không dùng |
| CVE-2026-125673 | `cache_page`, `UpdateCacheMiddleware` | Không dùng |
| CVE-2026-119642 | Django admin, model có khóa chính là `OneToOneField` | Không có model nào như vậy |
| CVE-2026-127929 | Django admin, nhân viên có quyền xem một model dò được giá trị của model liên quan qua URL | Có dính, nhưng phải đăng nhập Django admin với quyền xem. Nhân viên (`is_staff`) mở được `/admin/` nhưng code không cấp cho họ quyền xem model nào; chỉ quản trị viên cấp tay được, và quản trị viên vốn đã xem được các dữ liệu đó |

Khách vào trang không khai thác được lỗ hổng nào trong chín cái. Đổi framework sát ngày nộp có rủi ro lớn hơn.

**Hệ quả.**
- NFR-03 (c) trong SRS ghi phần thư viện không còn đạt từ 12/12/2026, không hạ ràng buộc xuống cho vừa số đo.
- Không cấp tay quyền xem model nào trong Django admin cho nhân viên khi còn ở 5.2.17.
- Viết thêm code dùng một trong các chỗ ở bảng trên thì phải xem lại quyết định này.
- Sau bảo vệ: nâng Django lên 5.2.20 trở lên và xóa cả danh sách trong `ci.yml`.

<!--
Mẫu cho quyết định mới — sao chép xuống dưới cùng:

## D-00x · <Tiêu đề ngắn, ở thể khẳng định>

- **Ngày:** DD/MM/YYYY
- **Trạng thái:** Đề xuất | Đã chốt | Thay thế bởi D-0yy

**Bối cảnh.** Điều gì buộc phải ra quyết định lúc này?

**Phương án đã cân nhắc**
1. *Phương án A* — đánh đổi gì.
2. *Phương án B* — đánh đổi gì.

**Quyết định.** Chọn phương án nào.

**Lý do.** Vì sao đánh đổi đó chấp nhận được với đề tài này.

**Hệ quả.** Việc gì phát sinh sau quyết định này.
-->
