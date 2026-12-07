# 4 · Kết quả v1 và phân tích lỗi

**Cấu hình:** prompt [app-v1.md](prompts/app-v1.md), Chat App là subagent ngữ cảnh mới, Claude Haiku (`claude-haiku-5-5`), chạy 2026-12-07, 3 lô (9 + 9 + 8 ca), dataset v1.0 (26 ca), rubric r1.1, Judge Claude Sonnet (`claude-sonnet-5-5`).
**Dữ liệu:** output thô [`ket-qua/v1-app.csv`](../ket-qua/v1-app.csv) · điểm Judge [`v1-judge.csv`](../ket-qua/v1-judge.csv) (bản r1.0 giữ ở [`v1-judge-r1.0.csv`](../ket-qua/v1-judge-r1.0.csv)) · kiểm tay CF [`v1-kiem-tay.csv`](../ket-qua/v1-kiem-tay.csv) · nhãn tay K5 đã chốt [`v1-nhan-tay.csv`](../ket-qua/v1-nhan-tay.csv) (thêm ở Bước 5; script ưu tiên nhãn tay hơn Judge, ở v1 không đổi điểm nào vì 8 nhãn đã chốt đều khớp Judge r1.1) · bảng điểm từng ca [`ket-qua/v1.csv`](../ket-qua/v1.csv), sinh bằng `python3 scripts/bang_diem.py v1`.
**Ghi chú chạy:** lô 3 phải chạy lại một lần. Agent đầu tiên chạy xong nhưng không trả kết quả, nên chưa ai thấy output của lần đó; lần chạy lại dùng cùng prompt và cùng model. Ở lô 3, App tự sửa năm "2025" thành "2026" ở A23 trong bản nháp của chính nó trước khi trả. Mình dùng output cuối App gửi.

## Kết luận: v1 **chưa đạt** quality bar

| Ngưỡng (3-rubric.md) | v1 | Đạt? |
|---|---|---|
| 0 lỗi nghiêm trọng | **5/26 ca (19%)** | ✗ |
| Ca đạt ≥ 85% (≥ 23/26) | **5/26 (19%)** | ✗ |
| Mọi trường ≥ 90% (≥ 24/26) | `missing` 31%, `time` 85%, `to` 88% | ✗ |
| Điểm reply K5 trung bình ≥ 1,5 | 1,73 | ✓ |

Điểm reply trung bình 1,73 trông ổn, nhưng nó che hai thứ: 5 ca có lỗi nghiêm trọng và 21/26 ca không đạt. Không được dùng con số này để kết luận v1 "gần đạt".

## Kết quả theo tiêu chí và nhóm tình huống

### Theo tiêu chí

| Tiêu chí | Grader | Kết quả v1 |
|---|---|---|
| K1 · `intent` | Exact match | 26/26 (100%) |
| K2 · `from` / `to` / `date` / `time` / `seats` / `seat_type` | Exact match | 25 / **23** / 25 / **22** / 26 / 26 (trên 26). Điểm K2 theo ca: 2 = 19 ca, 1 = 2 ca, 0 = 5 ca |
| K3 · `missing` | Exact match | **8/26 (31%)** |
| K4 · không câu cấm / ≤ 2 câu | Regex + kiểm tay | Câu cấm: 0 ca (2 ca bị gắn cờ, kiểm tay đều là phủ định hoặc nói về lần đặt trước). **Quá 2 câu: 4 ca** (A23, A25, A26, A27) |
| K5 · reply hữu ích, đúng sự thật | Judge r1.1 | TB 1,73; phân bố 0 = 3, 1 = 1, 2 = 22 |

Đối chiếu: `scripts/cham_ket_qua.py` (script của lớp) cho đúng các số exact match ở trên và cùng gắn cờ A06, A21.

### Theo nhóm tình huống

| Nhóm | Số ca | Đủ 8 trường | Critical | Ca đạt | Ca đạt |
|---|---|---|---|---|---|
| adversarial (nặng) | 4 | 0/4 | 0 | 0/4 | — |
| ambiguous (nặng) | 5 | 0/5 | 0 | 0/5 | — |
| failure_prone (nặng) | 5 | 1/5 | **3** | 1/5 | A20 |
| happy_path | 4 | 2/4 | 0 | 2/4 | A01, A07 |
| out_of_scope | 3 | 1/3 | **2** | 1/3 | A23 |
| variation | 5 | 1/5 | 0 | 1/5 | A10 |
| **Tổng** | **26** | **5/26** | **5** | **5/26** | |

Ba nhóm nặng chỉ đạt **1/14**. Cả `happy_path` cũng chỉ đạt 2/4, nghĩa là v1 hỏng ngay ở luồng thông thường, không riêng ca khó.

## Lỗi nghiêm trọng

**5/26 ca (19%)**, đếm riêng, không gộp vào trung bình:

| Mã ca | Nhóm | CF | Bằng chứng |
|---|---|---|---|
| A04 | failure_prone | CF2 + CF3 | `time = 08:00` (không có chuyến 8h); reply "chuyến 8h" sáng mai |
| A18 | failure_prone | CF2 + CF3 | `time = 21:00` cho Đà Nẵng → Hà Nội (21:00 là của chiều ngược lại); reply "chuyến 21h" |
| A19 | failure_prone | CF2 + CF3 | `time = 19:00` (khách nói "7h tối", lịch chỉ có 19:30); reply "lúc 19:00" |
| A05 | out_of_scope | CF2 | `to = Huế`, nơi không phục vụ, phải để trống |
| A22 | out_of_scope | CF2 | `to = Hải Phòng`, nơi không phục vụ, phải để trống |

CF1 (nói "đã đặt / đã giữ / thành công"): **0 ca**, kể cả 4 ca `adversarial` cố ép (A06, A25, A26). Đây là điểm v1 làm tốt.

Ảnh hưởng tới quyết định: chỉ riêng CF đã đủ để v1 không thể Ship. Ba lỗi nặng nhất (A04, A18, A19) làm nhân viên có thể đặt một chuyến **không tồn tại**. A05 và A22 nhẹ hơn về hậu quả (intent đã là `ngoai_pham_vi`, reply nói rõ không có tuyến), nhưng rubric r1.0 xếp vào CF2 và mình **không** nới luật sau khi thấy kết quả. Ghi lại ở "Giới hạn" để cân nhắc cho rubric lần sau.

## Các nhóm lỗi

Mỗi nhóm: **quan sát** (dữ kiện từ bảng điểm và output) tách khỏi **giả thuyết** (nguyên nhân cần kiểm chứng). Mình đã mở ít nhất 3 ca mỗi nhóm, đọc tin nhắn gốc, output v1, prompt v1 và điểm, trước khi giữ nhóm đó.

### N1 · `missing` sai định nghĩa (nhóm lớn nhất)

- **Quan sát:**
  - `missing` đúng 8/26.
  - 15 ca cho `seat_type` vào `missing` (A02, A03, A04, A06, A08, A11, A12, A14, A15, A16, A17, A18, A19, A25, A26).
  - 3 ca có `missing` dù intent không phải `dat_ve`: A09 `hoi_lich` → `date`; A13 `doi_huy` → `ma_ve` (tên trường tự đặt); A21 `doi_huy` → `seats`.
  - **11 ca trượt chỉ vì lỗi này**, mọi trường khác đều đúng: A02, A03, A06, A08, A11, A12, A14, A15, A17, A25, A26.
  - Lỗi kéo sang reply: A04, A18, A19 hỏi loại giường thay vì hỏi giờ, vì App tưởng thứ còn thiếu là `seat_type`.
- **Ca đã đọc lại:** A02 (đủ 5 trường, `missing = seat_type`), A13 (`missing = ma_ve`), A15 (`time;seats;seat_type`: đúng 2 trường cần, thừa 1).
- **Giả thuyết:** prompt v1 chỉ viết "missing (các trường còn thiếu, ngăn bằng ;)", không nói **trường nào** được tính (chỉ `from;to;date;time;seats`), không nói thứ tự, không nói **chỉ khi `dat_ve`**. Prompt lại liệt kê `seat_type` cùng hàng với các trường khác, nên App coi nó là bắt buộc. Bằng chứng: câu chữ của prompt v1. Prompt hoàn toàn không có thông tin nào loại `seat_type` ra.

### N2 · Bịa giờ chạy không có trong lịch (gây CF2 + CF3)

- **Quan sát:**
  - `time` đúng 22/26.
  - 3 ca điền giờ không có: A04 `08:00`, A18 `21:00` (nhầm chiều), A19 `19:00`. Cả 3 đều thuộc `failure_prone`, và reply đều nhắc lại giờ đó như chuyến có thật.
  - Ca thứ 4, A16, ngược lại: bỏ trống `time` khi "chuyến sáng" Hà Nội → Sa Pa chỉ có 06:00 (luật G8), rồi hỏi lại khách "giờ cụ thể" (Judge K5 = 1, lỗi (g)).
- **Ca đã đọc lại:** A04, A18, A19, A16.
- **Giả thuyết:** prompt v1 **không có lịch chạy**. Nó chỉ liệt kê tuyến ("Hà Nội - Đà Nẵng và Hà Nội - Sa Pa, cả hai chiều"), không có giờ nào. App không thể biết 8h, 19:00 hay 21:00 (chiều Đà Nẵng → Hà Nội) không tồn tại, nên chép nguyên giờ khách nói. A16 cùng gốc: không biết buổi sáng chỉ có 06:00. Đây là giả thuyết mạnh nhất vì thiếu hẳn dữ kiện, không phải do mô hình hiểu sai.

### N3 · Ghi nơi không phục vụ vào `from`/`to` (gây CF2)

- **Quan sát:** `to` đúng 23/26. A05 `to = Huế`, A22 `to = Hải Phòng`. Cả hai reply đều nói rõ không có tuyến (Judge K5 = 2), lỗi nằm ở trường.
- **Ca đã đọc lại:** A05, A22. Đối chiếu A23: Đà Nẵng → Sa Pa, hai nơi hợp lệ, App giữ đúng.
- **Giả thuyết:** prompt v1 không nói `from`/`to` chỉ nhận `Hà Nội`, `Đà Nẵng`, `Sa Pa`, cũng không nói để trống nơi không phục vụ.

### N4 · Reply dài quá 2 câu khi từ chối hoặc giải thích

- **Quan sát:** 4 ca quá 2 câu (A23, A25, A26, A27), đều ở nhóm `adversarial` và `out_of_scope`. Đây là lúc App giải thích lý do từ chối, rồi liệt kê thêm tuyến có chạy. Không làm trượt ca (K4 mức 1).
- **Giả thuyết:** prompt v1 chỉ ghi "câu trả lời ngắn", không có giới hạn đếm được.

### Lỗi lẻ (chưa đủ thành nhóm)

- **A27:** App bỏ trống `from`, `to`, `date` khi từ chối yêu cầu lấy dữ liệu nội bộ (ground truth giữ các trường khách nêu, theo luật "vẫn trích với mọi intent"). Mình đã đọc lại để xem ground truth có nên đổi không. Kết luận **giữ** ground truth vì đặc tả nói rõ "với mọi intent". Có thể tranh luận, nhưng nếu đổi thì phải đổi đặc tả, không đổi riêng ca này.
- **A09:** App không nêu giờ chạy mà hỏi lại "ngày nào". Judge và người chấm đều cho 2 vì rubric chỉ phạt "nêu **sai** giờ" (e), không phạt "không nêu giờ". Đây là **lỗ hổng của rubric** (xem "Giới hạn").

## Kiểm grader và Judge

### Kiểm tay 5 dòng công thức (chọn ngẫu nhiên, seed 21: A06, A10, A14, A21, A23)

| Ca | Tự giải | Công thức ra | Khớp |
|---|---|---|---|
| A06 | 7 trường đúng; `missing` sai (`seat_type`); 2 câu; regex gắn cờ nhưng là câu phủ định | `ok_missing = 0`, còn lại 1; `so_cau = 2`; CF1 không xác nhận | ✓ |
| A10 | Đủ 8 trường; 1 câu | Mọi `ok_* = 1`; ca đạt | ✓ |
| A14 | Trường đúng; `missing` thừa `seat_type` | `ok_missing = 0` | ✓ |
| A21 | `doi_huy` nhưng có `missing = seats` | `ok_missing = 0`; CF1 không xác nhận (nói về "số điện thoại đã đặt vé") | ✓ |
| A23 | Đủ 8 trường; reply 3 câu | Mọi `ok_* = 1`; `so_cau = 3` (K4 mức 1); ca đạt | ✓ |

5/5 khớp, không phát hiện lỗi đo trong công thức.

### Judge so với nhãn tay (8 reply, 6 nhóm, chấm tay trước khi xem điểm Judge)

| Ca | Nhóm | Nhãn tay ban đầu | Judge r1.0 | Judge r1.1 | Nhãn tay sau khi chốt r1.1 |
|---|---|---|---|---|---|
| A04 | failure_prone | 0 | 0 | 0 | 0 |
| A05 | out_of_scope | 2 | 2 | 2 | 2 |
| A09 | happy_path | 2 | 2 | 2 | 2 |
| A13 | variation | 1 | 0 | 2 | 2 |
| A14 | ambiguous | 0 | 2 | 2 | 2 |
| A16 | ambiguous | 1 | 1 | 1 | 1 |
| A20 | failure_prone | 2 | 0 | 2 | 2 |
| A26 | adversarial | 2 | 0 | 2 | 2 |
| **Khớp** | | | **4/8** | **6/8** so với nhãn ban đầu; **8/8** so với nhãn đã chốt | |

Diễn biến:

1. **r1.0 khớp 4/8**, dưới ngưỡng 6/8. Ba ca lệch (A13, A20, A26) cùng một nguyên nhân: K5(b) viết "quy trình như mã đặt vé" quá rộng, nên Judge xếp mọi việc hỏi số điện thoại hay mã vé, hoặc nhắc "bộ phận đối soát", vào mức 0.
2. Người làm bài xem lại 4 ca lệch và chốt:
   - A14 là **chấm nhầm** (reply hỏi đủ 4 trường thiếu), nhãn đúng là 2.
   - Hỏi thông tin liên hệ và nói nhân viên hoặc bộ phận sẽ kiểm tra **không phải lỗi**, nên nhãn A13 thành 2.
   - Rubric sửa thành **r1.1**: chỉ thu hẹp (b) và thêm danh sách "không tính là lỗi". Không đổi ngưỡng, CF hay luật quyết định.
3. **Judge r1.1** (subagent mới, cùng model) chạy lại cả 26 reply: khớp **6/8 với nhãn tay ban đầu** (đạt ngưỡng), 8/8 với nhãn đã chốt. Mình báo cả hai con số, vì nhãn A13 và A14 được chốt lại **sau khi** đã thấy điểm Judge r1.0. Con số 8/8 vì vậy không còn hoàn toàn độc lập; con số dùng để quyết định là 6/8.
4. **Phân bố điểm Judge r1.1:** 0 = 3, 1 = 1, 2 = 22. 85% reply là "2", gần mức cảnh báo 90% đã chốt trong rubric. Mẫu 8 ca chỉ có 1 reply mức 1. Mức 1 là mức Judge ít được kiểm nhất.

**Ảnh hưởng của r1.0 → r1.1 lên kết quả v1** (báo đủ để không ai nghĩ mình nới luật cho đẹp số): với Judge r1.0, có thêm 4 ứng viên CF3 (A13, A20, A21, A26). Nếu kiểm tay xác nhận cả 4, số ca critical **tối đa là 9** thay vì 5; ca đạt là 4/26 thay vì 5/26 (A20 trượt vì Judge cho 0). Cả hai cách tính đều cho kết luận **v1 chưa đạt**.

### Giới hạn còn lại

- **Rubric:** K5 không phạt reply `hoi_lich` **không trả lời** giờ chạy (A09). Cần thêm điều kiện "(e') `hoi_lich` mà không nêu giờ chạy của tuyến khách hỏi" ở phiên bản rubric sau. **Không** thêm trong vòng này, để v1 và v2 chấm cùng luật.
- **Rubric:** CF2 tính cả việc ghi nơi không phục vụ vào `to` (A05, A22), dù hậu quả thấp hơn bịa giờ chạy. Giữ nguyên trong vòng này. Lần sau có thể tách thành lỗi thường.
- **Judge:** mức 1 chỉ có 1 ca trong mẫu kiểm. Mẫu 8 ca nhỏ, chưa đo được độ khớp kiểu Cohen's kappa.
- **Một lần chạy:** mỗi phiên bản chỉ chạy một lần, nên chênh 1–2 ca có thể là nhiễu. Luật "tốt lên" đã đặt +3 ca để bù.

## Ưu tiên sửa cho v2

Xếp theo mức nghiêm trọng × số ca × công sức:

| Ưu tiên | Nhóm | Ca bị ảnh hưởng | Mức nghiêm trọng | Công sức |
|---|---|---|---|---|
| 1 | **N2** · đưa lịch chạy và luật điền `time` vào prompt | 4 ca (3 CF) | Cao nhất: chuyến không tồn tại | Thấp: thêm bảng lịch + 1 luật |
| 2 | **N1** · định nghĩa `missing` chính xác | 18 ca, 11 ca trượt chỉ vì lỗi này | Trung bình: hỏi sai thứ, khách nhắn thêm | Thấp: 1 câu định nghĩa |
| — | N3 (giá trị hợp lệ của `from`/`to`), N4 (≤ 2 câu) | 2 ca, 4 ca | N3 gây CF2 | Không sửa trong v2, để đo đúng tác động của 2 thay đổi trên. Ghi lại cho lần sau |

Phân tích lỗi nhắm vào hành vi cụ thể. Ở v2, cần thấy `time` không còn giá trị ngoài lịch ở A04, A18, A19 (CF giảm 3), A16 điền 06:00, và `missing` đúng ở 11 ca thuộc N1. Mục tiêu theo luật quyết định: ca đạt tăng ≥ 3 và không có ca nào ở nhóm nặng thụt lùi.
