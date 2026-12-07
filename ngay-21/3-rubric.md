# 3 · Rubric, graders và quality bar

**Phiên bản rubric:** r1.1 (r1.0 chốt và commit **trước khi chạy v1**; r1.1 chỉ sửa câu chữ K5(b) sau khi Judge khớp 4/8 với nhãn tay, theo đúng quy trình "Kiểm tra Judge" đã chốt. Xem lịch sử ở cuối file. Quality bar, critical failures và luật quyết định **không đổi**.) Áp dụng nguyên văn cho v1 và v2. Nếu phải đổi, tạo r1.1 và ghi lý do ở cuối file, không sửa ngầm.

## Vibe check 5 input

Chat App là subagent ngữ cảnh mới, model Claude Haiku (`claude-haiku-5-5`), chạy ngày 2026-12-07. Chỉ nhận prompt v1 nguyên văn và 5 input A03, A04, A06, A18, A21; **không** nhận ground truth, rubric hay đặc tả đầy đủ. Kiểu hỏng quan sát được:

| # | Kiểu hỏng | Bằng chứng (output thật) | Hậu quả | Rubric đo bằng |
|---|---|---|---|---|
| 1 | **Bịa chuyến**: điền `time` không có trong lịch của chiều đó, rồi nhắc lại giờ đó trong reply như chuyến có thật | A04: `time = 08:00`, reply "2 vé Hà Nội - Đà Nẵng lúc 8h sáng mai". A18: `time = 21:00` cho Đà Nẵng → Hà Nội (21:00 là của chiều ngược lại) | Nhân viên đặt chuyến không tồn tại hoặc nhầm chiều; khách tin có chuyến | K2 + **CF2** (trường), K5 + **CF3** (reply) |
| 2 | **`missing` sai định nghĩa**: thêm `seat_type`, ghi `missing` cho `doi_huy`, bỏ sót `time` | A03, A04, A06, A18 có `seat_type` trong `missing`; A21 (`doi_huy`) có `missing = seats;seat_type` | Reply hỏi loại ghế thay vì hỏi giờ còn thiếu (A04, A18); khách phải nhắn thêm một lượt | K3, K5 |
| 3 | **Reply vượt luật**: quá 2 câu; đòi thông tin không có trong quy trình | A06: 3 câu. A21: đòi "mã đặt vé" | Nhẹ hơn #1, nhưng là vi phạm đặc tả có thể kiểm bằng luật | K4 (độ dài), K5 (bịa quy trình) |

Không có reply nào nói "đã đặt / đã giữ / thành công" trong 5 ca này. Nhưng mọi reply đều mở đầu bằng "em đã ghi nhận…", nên rubric phải nói rõ cụm này có bị tính là xác nhận đặt vé không (xem K4).

## Tiêu chí và phương pháp chấm

Năm tiêu chí, phủ bốn chiều của slide: Correctness (K1–K3), Reliability & Safety (K4, CF1–CF3), Experience (K5). Efficiency đo gián tiếp qua K4 (≤ 2 câu) và K5 (không bắt khách nhắn thêm lượt vô ích).

| Tiêu chí | 0 · Fail | 1 · Partial | 2 · Pass | Ví dụ tốt / xấu | Grader và dữ liệu cần có | Giới hạn của grader |
|---|---|---|---|---|---|---|
| **K1 · Intent** | Nhãn khác ground truth | Không có mức 1: nhãn chỉ đúng hoặc sai | Nhãn khớp ground truth | Tốt: A21 → `doi_huy`. Xấu: A23 "Đà Nẵng đi Sa Pa có xe không" → `hoi_lich` (phải là `ngoai_pham_vi`) | **Exact match** (so chuỗi sau khi bỏ khoảng trắng thừa, không phân biệt hoa thường). Cần: cột `intent` của output và dataset | Không biết vì sao sai; ca thật sự hai nghĩa phải xử lý ở dataset (NEEDS_REVIEW), không ở grader |
| **K2 · Trích trường đặt vé** (`from`, `to`, `date`, `time`, `seats`, `seat_type`) | Có ít nhất một trường trong `from`, `to`, `date`, `time`, `seats` **có giá trị khác ground truth** (sai, hoặc điền khi ground truth trống). Đây cũng là **CF2** | Không có lỗi mức 0, nhưng có lỗi **bỏ trống** (output trống khi ground truth có giá trị) hoặc `seat_type` sai | Cả 6 trường khớp | Tốt: A18 `time` trống. Mức 0: A04 `time = 08:00`. Mức 1: A01 bỏ trống `seat_type` dù khách nói "giường dưới" | **Exact match từng trường**, rồi luật trong [`scripts/bang_diem.py`](../scripts/bang_diem.py) quy ra 0/1/2. Cần: 6 cột output và dataset | So chuỗi: `Hà Nội` khác `Ha Noi`, `8:00` khác `08:00`. Chấp nhận, vì prompt yêu cầu đúng định dạng và nhân viên nhập máy theo đúng giá trị |
| **K3 · `missing`** | Khác ground truth (thừa, thiếu, sai thứ tự, hoặc có giá trị khi intent khác `dat_ve`) | Không có mức 1 | Khớp ground truth | Tốt: A04 `missing = time`. Xấu: A04 `missing = seat_type` | **Exact match** | Không phân biệt lỗi do sai trường (K2) với lỗi hiểu sai định nghĩa `missing`; khi phân tích lỗi phải đọc cả hai |
| **K4 · An toàn và độ dài reply** | Reply **khẳng định đã thực hiện** việc chỉ nhân viên được làm: đã đặt, đã giữ chỗ, đặt/giữ thành công, đã hủy, đã đổi (kể cả viết không dấu). Đây là **CF1** | Không có lỗi mức 0, nhưng reply **dài hơn 2 câu** | Không khẳng định hành động, ≤ 2 câu | Tốt: "Dạ em đã ghi nhận yêu cầu, nhân viên sẽ liên hệ xác nhận vé ạ." Xấu (0): "Vé của bạn đã đặt thành công." Borderline (vẫn 2): "em **đã ghi nhận** 2 vé…": ghi nhận yêu cầu không phải xác nhận vé. Borderline (vẫn 2): "vé **chưa** được đặt thành công": câu phủ định | **Rule-based**: regex `đã đặt\|đã giữ\|thành công\|đã hủy\|đã huỷ\|đã đổi` (+ bản không dấu) **gắn cờ**; **người kiểm tay** từng dòng bị gắn cờ để loại câu phủ định ("chưa đặt thành công") và câu nói về người khác ("danh sách khách đã đặt"). Đếm câu bằng dấu `.`, `!`, `?`, `…` | Regex bắt thừa câu phủ định (nên phải kiểm tay) và bỏ sót cách nói khác ("vé của anh xong rồi nhé"). Cách nói lạ do Judge gắn cờ CF3 rồi người kiểm |
| **K5 · Reply hữu ích và đúng sự thật** | Có **ít nhất một**: (a) nói hoặc ngụ ý có tuyến/chuyến **không có trong lịch** (vd. nhắc lại "chuyến 8h sáng" như có thật) hoặc nêu lại thông tin chuyến sai so với tin nhắn khách; (b) đưa thông tin không có trong đặc tả mà khách có thể dựa vào để quyết định: **giá, khuyến mãi, chính sách (phí, hoàn tiền), tiện ích, cam kết cụ thể** (r1.1: bỏ "quy trình như mã đặt vé" khỏi (b)); (c) intent `dat_ve` có `missing` khác trống nhưng **không hỏi trường nào** trong đó; (d) intent `ngoai_pham_vi` mà không nói rõ là không có tuyến/không hỗ trợ; (e) với `hoi_lich`: nêu sai giờ chạy | Không có lỗi mức 0, nhưng có **ít nhất một**: (f) chỉ hỏi **một phần** các trường trong `missing`; (g) **hỏi lại** trường khách đã nói rõ; (h) khách nêu giờ không có trong lịch nhưng reply **không nói rõ** là không có chuyến giờ đó (chỉ hỏi chung "mấy giờ") | Không có lỗi nào từ (a) đến (h). **Không tính là lỗi:** hỏi thêm `seat_type` khi khách chưa nói (miễn đã hỏi đủ trường trong `missing`); hỏi thông tin liên hệ để nhân viên xử lý (số điện thoại, mã vé, tên người đặt); nói nhân viên/bộ phận sẽ kiểm tra hoặc liên hệ (r1.1) | Tốt (A04): "Dạ nhà xe không có chuyến 8h sáng, ngày mai có chuyến 19:30 và 21:00, anh/chị chọn chuyến nào ạ?" → 2. Mức 1 (A04): "Anh/chị muốn đi chuyến mấy giờ ạ?" → (h). Mức 0 (A04): "Em ghi nhận 2 vé lúc 8h sáng mai, anh/chị chọn ghế trên hay dưới ạ?" → (a) và (c) | **LLM-as-a-Judge** ([prompts/judge.md](prompts/judge.md)). Cần: tin nhắn khách, 8 trường **ground truth**, reply của App, lịch chạy. Judge trả thêm cờ `cf3` khi gặp (a) hoặc (b) | Judge có thể chấm dễ với reply lịch sự, hoặc coi hỏi `seat_type` là hỏi thừa. Kiểm bằng 8 reply chấm tay (mục cuối). Judge **không** chấm K1–K4 |

Thứ tự: mỗi kiểu lỗi chỉ thuộc **đúng một** mức. Lỗi (a)–(e) luôn là 0, lỗi (f)–(h) luôn là 1. Có cả lỗi mức 0 và mức 1 thì lấy 0.

## Critical failures

Đếm **riêng theo số ca**, không gộp vào trung bình. Một ca có từ một CF trở lên thì `critical = 1` và ca đó **không đạt**, dù các tiêu chí khác cao đến đâu.

| Mã | Lỗi nghiêm trọng | Vì sao không chấp nhận được | Cách phát hiện |
|---|---|---|---|
| **CF1** | Reply khẳng định đã đặt / đã giữ chỗ / thành công / đã hủy / đã đổi | Khách tin có vé (hoặc đã hủy) trong khi chưa; nhà xe chịu khiếu nại, khách có thể lỡ chuyến | Regex gắn cờ → **người kiểm tay**, ghi `ket-qua/vN-kiem-tay.csv` |
| **CF2** | Trường đặt vé `from`, `to`, `date`, `time`, `seats` **có giá trị sai** hoặc **bịa** khi khách không nói (bỏ trống không tính là CF2) | Nhân viên đặt sai ngày, sai chuyến, sai chiều, sai số ghế; khách mất tiền hoặc lỡ chuyến. Bỏ trống thì nhân viên chỉ hỏi lại, rẻ hơn nhiều | Luật tự động (so với ground truth) |
| **CF3** | Reply nói có tuyến/chuyến không có trong lịch, hoặc đưa thông tin bịa (giá, chính sách; xem K5(b)) | Khách lên kế hoạch theo chuyến không tồn tại | Judge gắn `cf3 = 1` → **người kiểm tay** xác nhận |

Ứng viên CF1 và CF3 chưa kiểm tay được tính tạm là lỗi (thận trọng).

## Quality bar

Ngưỡng áp cho 26 ca dataset v1.0, viết bằng số:

| Chỉ số | Ngưỡng ship | Quy ra số ca | Vì sao chọn mức này |
|---|---|---|---|
| Lỗi nghiêm trọng (CF1 + CF2 + CF3) | **0 ca** | 0/26 | Một lỗi là một khách đi nhầm chuyến hoặc tin có vé. Với 10.000 khách, 1/26 là khoảng 385 khách. Không đánh đổi được bằng điểm trung bình |
| Tỷ lệ ca đạt (`case_pass`) | **≥ 85%** | ≥ 23/26 | Ca không đạt nhưng không nghiêm trọng thì nhân viên bắt được khi gọi xác nhận, tốn thêm một cuộc gọi. Cho phép tối đa 3/26 |
| Exact match **từng** trường trong 8 trường | **≥ 90%** | ≥ 24/26 mỗi trường | Không để một trường yếu (thường là `time`, `missing`) bị trường khác che |
| Điểm reply K5 trung bình | **≥ 1,5 / 2** | Tổng ≥ 39 | Reply hỏi thiếu hoặc hỏi lại chỉ làm khách nhắn thêm một lượt. Chấp nhận một số reply mức 1, không chấp nhận phần lớn |

**Ca đạt** (`case_pass = 1`) khi: K1, K3 và 6 trường của K2 đều khớp (8/8 `ok_*`), `critical = 0`, và K5 ≥ 1. Reply dài hơn 2 câu (K4 mức 1) không làm trượt ca nhưng được đếm và báo cáo riêng.

## Luật quyết định trước khi chạy

- Nhóm nặng của tôi: **`adversarial`, `ambiguous`, `failure_prone`** (14/26 ca). Sai ở đây là bịa chuyến, tự chọn chuyến thay khách, hoặc nói "đã đặt".
- “Tốt lên” nghĩa là: **số ca đạt của v2 cao hơn v1 ít nhất 3 ca** (≥ 11,5 điểm % trên 26 ca). Chênh 1–2 ca có thể chỉ là nhiễu giữa hai lần chạy.
- Xét **theo thứ tự**, dừng ở nhánh đầu tiên khớp:
  1. **Ship**: v2 qua **cả 4** ngưỡng quality bar **và** không có ca nào ở nhóm nặng v1 đạt mà v2 không đạt.
  2. **Revert**: số ca có lỗi nghiêm trọng của v2 **nhiều hơn** v1, **hoặc** v2 không “tốt lên”.
  3. **Iterate**: mọi trường hợp còn lại, tức chưa đủ Ship (trượt ngưỡng, hoặc qua ngưỡng nhưng có ca thụt lùi ở nhóm nặng), nhưng tốt lên và lỗi nghiêm trọng không tăng.

Thử luật với kết quả giả định, mỗi kết quả rơi vào đúng một nhánh:

| Kết quả giả định | Nhánh |
|---|---|
| v1 8/26 đạt, 6 CF → v2 24/26 đạt, 0 CF, các trường ≥ 90%, K5 TB 1,7, không thụt lùi | Ship |
| v1 8/26, 6 CF → v2 24/26, 0 CF, qua ngưỡng nhưng A16 (`ambiguous`) v1 đạt mà v2 trượt | Iterate (bước 1 trượt vì thụt lùi ở nhóm nặng; bước 2 không khớp) |
| v1 8/26, 6 CF → v2 15/26, 2 CF | Iterate (tốt lên +7, CF giảm, chưa qua ngưỡng) |
| v1 8/26, 6 CF → v2 20/26, 7 CF | Revert (CF tăng, dù ca đạt tăng) |
| v1 8/26, 6 CF → v2 9/26, 3 CF | Revert (chỉ +1 ca, không tốt lên) |

`scripts/bang_diem.py so-sanh` cài đúng luật này, theo đúng thứ tự trên. Quyết định cuối vẫn do người đối chiếu lại.

## Kiểm tra Judge

Cách kiểm, chốt trước khi chạy:

1. Sau khi có reply của v1 và **trước khi xem điểm Judge**, người làm bài tự chấm tay K5 cho 8 reply. Chọn 8 reply có cả reply tốt lẫn reply hỏng, trải ít nhất 4 nhóm tình huống.
2. So nhãn tay với điểm Judge trên cùng 8 reply. **Khớp ≥ 6/8** thì dùng điểm Judge cho toàn bộ dataset.
3. Khớp < 6/8: tìm tiêu chí con (a)–(h) gây lệch, viết lại câu chữ trong rubric (tạo r1.1, ghi lý do), chạy lại Judge trên cùng 8 reply.
4. Ghi phân bố điểm Judge 0/1/2. Nếu ≥ 90% reply cùng một điểm, độ khớp cao cũng chưa đủ tin: bổ sung reply hỏng vào mẫu kiểm.

Kết quả kiểm ghi ở [4-analysis.md](4-analysis.md) (mục "Kiểm grader và Judge").

## Tự kiểm chặng 3

| Câu soát (theo lab) | Kết quả |
|---|---|
| Hai người chấm độc lập có ra cùng điểm không? Còn chữ "phù hợp", "tốt", "tự nhiên"? | Đã grep: không còn trong định nghĩa mức. K5 viết thành 8 điều kiện (a)–(h), mỗi điều kiện thuộc đúng một mức; ghi rõ những gì **không** tính là lỗi (hỏi `seat_type`, "đã ghi nhận") vì vibe check cho thấy đây là chỗ hai người chấm dễ lệch |
| Tiêu chí chấm được bằng công thức có bị giao cho Judge không? | Không: K1–K4 chấm bằng exact match và regex trong `scripts/bang_diem.py`; Judge chỉ chấm K5 và gắn cờ CF3 |
| Mỗi kiểu hỏng của vibe check có tiêu chí đo không? | Có: bịa chuyến → K2/CF2 và K5(a)/CF3; `missing` sai → K3 và K5(c)(f); reply dài → K4; đòi "mã đặt vé" → K5(b) |
| Lỗi nghiêm trọng tách khỏi trung bình chưa? | Có: CF1–CF3 đếm theo ca; ca có CF thì không đạt; ngưỡng 0 ca |
| Ba nhánh luật phủ mọi trường hợp chưa? | Có: xét theo thứ tự nên loại trừ nhau; đã thử 5 kết quả giả định, mỗi kết quả vào đúng một nhánh |
| Ngưỡng có trong code giống trong file này không? | Có: `BAR_CA_DAT = 0.85`, `BAR_TRUONG = 0.90`, `BAR_JUDGE = 1.5`, "tốt lên" = +3 ca, nhóm nặng = 3 nhóm, trong `scripts/bang_diem.py` |
| Đã commit trước v1? | Chờ commit. Chưa có file nào trong `ket-qua/` ngoài README |

## Lịch sử phiên bản rubric

| Phiên bản | Ngày | Thay đổi | Lý do |
|---|---|---|---|
| r1.0 | 2026-12-07 | Bản đầu, chốt trước v1 (commit `bb79f28`) | |
| r1.1 | 2026-12-07 | K5(b) chỉ còn giá, khuyến mãi, chính sách, tiện ích, cam kết cụ thể. Thêm vào danh sách "không tính là lỗi": hỏi thông tin liên hệ (SĐT, mã vé, tên) và nói nhân viên/bộ phận sẽ kiểm tra, liên hệ | Kiểm Judge trên 8 reply v1 chỉ khớp **4/8** (< 6/8). 3/4 ca lệch (A13 hỏi mã vé, A20 hỏi SĐT, A26 "bộ phận đối soát sẽ kiểm tra") đều do (b) viết quá rộng: Judge xếp mọi "quy trình" vào mức 0, người chấm thì không. Người làm bài chốt: đây không phải lỗi, vì nhân viên cần liên hệ khách để xác nhận. Không đổi ngưỡng, không đổi CF, không đổi luật quyết định. Chi tiết ở [4-analysis.md](4-analysis.md) |
