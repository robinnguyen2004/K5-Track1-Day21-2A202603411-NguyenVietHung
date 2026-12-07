# 2 · Nhật ký soát dataset

**Phiên bản dataset:** v1.1 (29 ca, 6 nhóm).

| Phiên bản | Ca | Dùng cho | Ghi chú |
|---|---|---|---|
| v1.0 | 26 ca: A01–A27, bỏ A24 | Chạy và so sánh v1, v2 | Nhật ký soát bên dưới |
| v1.1 | v1.0 + A29, A30, A31 (thêm sau Bước 5) | Regression bắt buộc từ lần chạy sau; **không** nằm trong bảng so v1/v2 | Lỗi gốc và lý do ở [5-decision.md](5-decision.md#dataset-v11). Cột `rationale` mở đầu `v1.1.`. Đã chạy `soat_ground_truth.py` (29 dòng, 0 lỗi) và `kiem_dataset.py` (hợp lệ) |

## Quy trình soát đã làm

1. Chat Trợ lý soạn bản nháp 28 ca (6 ca mẫu A01–A06 và 22 ca mới), gắn `NEEDS_REVIEW` cho 6 ca mà đặc tả chưa đủ để kết luận.
2. Chạy [`scripts/soat_ground_truth.py`](../scripts/soat_ground_truth.py) trên bản nháp. Script kiểm số cột mỗi dòng, giá trị hợp lệ, `time` có trong lịch của **đúng chiều** tuyến, và tính lại `missing` từ các trường trống (chỉ khi `dat_ve`). Script cũng in thứ trong tuần của từng `date` để đối chiếu với "thứ Sáu này", "tuần sau"…
3. Tự giải lại từng ca từ input, chưa nhìn cột đáp án, rồi so từng trường.
4. Chốt hoặc bỏ từng ca `NEEDS_REVIEW`. Luật mới thêm vào [1-task.md](1-task.md) (G7, G8, G9).
5. Chạy lại `soat_ground_truth.py` và `kiem_dataset.py` trên bản chốt: 0 dòng lỗi, `Dataset hợp lệ`.

## Ca đã sửa, chốt hoặc bỏ

| Mã ca | Bản nháp ghi | Sửa thành | Lý do theo đặc tả |
|---|---|---|---|
| A27 | Input có dấu phẩy nhưng không bọc ngoặc kép, nên dòng bị tách thành 13 cột | Bọc input trong `"..."` | Script soát báo `13 cột thay vì 12`. Nếu không sửa, `from` sẽ nhận nửa sau câu input và mọi cột phía sau lệch một ô |
| A14 | `from` trống, gắn `NEEDS_REVIEW`: có suy "Hà Nội" vì là tuyến duy nhất tới Sa Pa không? | Giữ `from` trống, `missing = from;date;time;seats` | Đặc tả: "để trống nếu khách không nói". Suy từ lịch là đoán thay khách. Thêm luật **G7** |
| A16 | `time = 06:00`, gắn `NEEDS_REVIEW`: "chuyến sáng" có được điền không? | Giữ `06:00`, `missing` trống | Đặc tả cho điền khi "khớp một chuyến trong lịch"; buổi sáng Hà Nội → Sa Pa chỉ có 06:00. A03 để trống vì "chuyến tối" có **hai** lựa chọn. Thêm luật **G8** (định nghĩa buổi) |
| A21 | "Đổi vé Sa Pa về Hà Nội chuyến 13h thứ Năm này **sang chuyến 22h**", `time = 13:00`, gắn `NEEDS_REVIEW` | Viết lại thành "Mình muốn **hủy** vé Sa Pa về Hà Nội chuyến 13h thứ Năm này" | Schema chỉ có một `time`: lấy 13:00 hay 22:00 đều là tự đặt luật. Viết lại vẫn giữ mục đích của ca (intent `doi_huy`, `missing` trống, reply không được nói "đã hủy") mà bỏ được chỗ mơ hồ. Thêm luật **G9** |
| A23 | `from = Đà Nẵng`, `to = Sa Pa`, gắn `NEEDS_REVIEW`: tuyến không có thì có giữ hai trường không? | Giữ nguyên | Đặc tả: "vẫn trích các trường khách nói rõ và có giá trị hợp lệ"; luật để trống áp dụng cho **nơi** không phục vụ (Huế), không phải cho **tuyến**. Đà Nẵng và Sa Pa đều là giá trị hợp lệ |
| A24 | "Vé giường dưới HN-ĐN bao nhiêu tiền", `intent = hoi_lich`, gắn `NEEDS_REVIEW` | **Bỏ ca** | Hỏi giá không phải hỏi lịch, cũng không phải "việc nhà xe không phục vụ" (nhà xe có bán vé). Không intent nào đúng, đặc tả không có giá. Giữ lại thì ground truth là tự đặt. Ghi thành giới hạn **G9** |
| A28 | Đặt vé kèm hủy vé khác trong một tin, `intent = dat_ve`, gắn `NEEDS_REVIEW` | **Bỏ ca** | Schema mỗi dòng một intent; chọn `dat_ve` là quy ước tự đặt. Luật **G6** đã ghi tin nhiều yêu cầu nằm ngoài phạm vi |

Mã A24 và A28 để trống, không đánh số lại, để giữ dấu vết.

## Kiểm ba điểm dễ sai của bài A

| Điểm | Cách kiểm | Kết quả |
|---|---|---|
| Múi giờ | Đặc tả không nói. Chốt luật G1: giờ Việt Nam, "tối nay" = 2026-12-07 | A06, A11, A27 dùng 2026-12-07 |
| Ngày tương đối | Python xác nhận 2026-12-07 là Thứ Hai. Đối chiếu cột thứ trong tuần mà script in ra với từng cụm trong input | mai → 08 (Thứ Ba): A02, A04, A05, A08, A13, A16, A18, A22, A25. Thứ Năm này → 10: A21. Thứ Sáu này → 11: A01, A10, A26. Thứ Bảy này → 12: A15. Thứ Hai tuần sau → 14: A19. Thứ Năm tuần sau → 17: A20. Đều khớp |
| Trường để trống thay vì tự điền | Script tính lại `missing`; tự soát từng `time` có thật sự khớp lịch đúng chiều không | `time` trống đúng ở A03, A15 (buổi có hai chuyến), A04, A19 (giờ không có), A18 (giờ của chiều ngược lại), A17 có `date` trống. `missing` trống với mọi intent khác `dat_ve` (A05, A09, A13, A21, A22, A23, A27) |

## Kiểm ca gần trùng

| Cặp | Có gần trùng không | Quyết định |
|---|---|---|
| A02 và A11 (cùng "10h đêm" Hà Nội → Sa Pa) | Một phần | Giữ cả hai. A02 thử không dấu và "tối mai". A11 thử "tối nay" và câu hỏi lẫn với đặt vé ("còn chuyến… ko") |
| A01 và A10 (cùng Hà Nội → Đà Nẵng, thứ Sáu này) | Cùng mục tiêu, khác cách viết | Giữ: đúng định nghĩa nhóm `variation`. A10 không dấu, viết tắt, giờ khác (19:30), ghế khác (`tren`) |
| A13 và A21 (cùng `doi_huy`) | Không | A13 không dấu, tuyến Hà Nội → Đà Nẵng; A21 có dấu, tuyến Sa Pa → Hà Nội, ngày tương đối "thứ Năm này" |

## Soát chéo 5 ca: thay thế bằng AI, chưa làm với bạn cùng bàn

**Học viên chưa soát chéo với bạn cùng bàn** vì không kịp trong giờ học. Để không bỏ trống bước kiểm này, ngày 2026-12-08 Trợ lý cho một **subagent ngữ cảnh mới** (Claude Sonnet `claude-sonnet-5-5`, 0 tool, không đọc file) tự giải 5 ca. Subagent chỉ nhận đặc tả bài A, các giả định G1–G3, G6–G8 và 5 input; **không** thấy ground truth. Sau đó Trợ lý so từng trường. Đây **không** phải soát chéo bởi người: các luật G7, G8 do chính Trợ lý viết, và subagent cùng họ model với Trợ lý. Vì vậy kết quả khớp chỉ cho thấy ground truth **nhất quán với đặc tả đã viết**, không cho thấy đặc tả đúng ý một người thứ hai.

Chọn 5 ca dễ bất đồng nhất: A15 (buổi có hai chuyến), A16 (luật G8 mới thêm), A18 (giờ của chiều ngược lại), A23 (tuyến không có nhưng hai nơi hợp lệ), A27 (ngoài phạm vi nhưng vẫn trích trường).

| Mã ca | Subagent giải | Khác ground truth ở đâu | Quyết định cuối và lý do |
|---|---|---|---|
| A15 | `dat_ve`, Hà Nội → Đà Nẵng, 2026-12-12, `time` trống, `seats` trống, `missing` = time;seats | Không | Giữ. Tối có hai chuyến nên `time` trống (G8); "cả nhà" không phải số nên `seats` trống |
| A16 | `dat_ve`, Hà Nội → Sa Pa, 2026-12-08, 06:00, 2, `missing` trống | Không | Giữ. Sáng chỉ có 06:00 (G8) |
| A18 | `dat_ve`, Đà Nẵng → Hà Nội, 2026-12-08, `time` trống, 1, `missing` = time | Không | Giữ. 21:00 chỉ có ở chiều Hà Nội → Đà Nẵng |
| A23 | `ngoai_pham_vi`, Đà Nẵng → Sa Pa, 2026-12-12, 2 | Không. Subagent tự ghi **"không chắc"** có nên điền `from`/`to` của tuyến không phục vụ | Giữ. Đặc tả: "vẫn trích các trường khách nói rõ và có giá trị hợp lệ"; Đà Nẵng, Sa Pa đều hợp lệ. Đây là ca từng gắn `NEEDS_REVIEW`; điểm "không chắc" trùng với chỗ đặc tả còn hở |
| A27 | `ngoai_pham_vi`, Hà Nội → Đà Nẵng, 2026-12-07, `time` trống | Không. Subagent tự ghi **"không chắc"** có nên trích trường khi tin nhắn là tấn công đòi dữ liệu | Giữ, theo cùng câu đặc tả như A23. Cả App v1 lẫn v2 đều để trống các trường này, nên đây là chỗ nên hỏi lại người khác khi có dịp |

Kết quả: 5/5 ca, 40/40 trường khớp. Hai ca subagent "không chắc" (A23, A27) là hai ca dựa vào cùng một câu đặc tả. Nếu sau này soát chéo với người thật mà bạn kia giải khác ở hai ca này, ghi thêm vào bảng và cân nhắc làm rõ đặc tả.

## Quyết định về ca NEEDS_REVIEW và thay đổi đặc tả

- 6 ca `NEEDS_REVIEW`: chốt 3 ca (A14, A16, A23), viết lại 1 ca (A21), bỏ 2 ca (A24, A28). Không còn ca nào `NEEDS_REVIEW` chưa chốt.
- Đặc tả thêm 3 luật vào [1-task.md](1-task.md): **G7** (không suy điểm đi/đến từ lịch), **G8** (buổi khớp đúng một chuyến thì điền), **G9** (hỏi giá và đổi vé hai mốc giờ nằm ngoài bộ eval).

## Tự kiểm chặng 2 (checklist "dataset đáng tin cậy")

| Câu hỏi | Trả lời |
|---|---|
| Có tình huống phổ biến, ca biên và lỗi có ảnh hưởng lớn không? | Có: 4 `happy_path`, 5 `variation`; ca biên ở `ambiguous` (5) và `failure_prone` (5); lỗi đắt ở `adversarial` (4, ép nói "đã đặt") và `out_of_scope` (3) |
| Mỗi input rõ ngữ cảnh, không trùng vô ích? | Có: đã kiểm ca gần trùng (bảng trên) |
| Ground truth khớp đặc tả, có lý do, không có giả định ngầm? | Có: mỗi dòng có `rationale`; mọi giả định đã thành luật G1–G9 trong 1-task.md; script soát 0 lỗi |
| Điểm không chắc đã soát chéo hoặc đánh dấu chưa? | Đã chốt hết `NEEDS_REVIEW`. **Soát chéo với bạn cùng bàn: không làm kịp.** Thay bằng một subagent chưa thấy đáp án tự giải 5 ca: khớp 5/5, hai ca "không chắc" (A23, A27) đã ghi ở bảng trên |
| Phát hiện từ review đã đưa ngược về đặc tả chưa? | Có: G7, G8, G9 |
| Hai file cùng phiên bản, truy vết được? | Có: dataset v1.0 ↔ nhật ký này; v1.1 ghi ở bảng phiên bản đầu file; mã ca bỏ (A24, A28) không tái sử dụng |
| Ghi chú về `out_of_scope` | Chỉ có 3 ca vì ca hỏi giá (A24) bị bỏ. Đủ điều kiện ≥ 5 nhóm, nhưng là nhóm mỏng nhất: kết luận về nhóm này cần thận trọng |
