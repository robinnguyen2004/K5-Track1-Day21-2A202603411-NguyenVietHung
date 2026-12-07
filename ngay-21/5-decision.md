# 5 · Cải thiện và quyết định

Theo [Bước 5](../docs/07-improve.md), chỉ sửa prompt một lần và chạy lại toàn bộ dataset bằng cùng model và cách chấm.

**Kết luận: ITERATE.** v2 sửa được đúng hai nhóm lỗi đã nhắm (bịa giờ, `missing` sai): ca đạt 5 → 21/26, lỗi nghiêm trọng 5 → 3, không ca nào đang đạt bị trượt. Nhưng v2 chưa qua 3/4 ngưỡng: còn 3 lỗi nghiêm trọng (A05, A14, A22), ca đạt 81% < 85%, trường `to` 88% < 90%. Theo luật đã commit, v2 không được Ship và cũng không phải Revert.

Điều kiện so sánh: cùng 26 ca dataset v1.0, cùng model App (Claude Haiku `claude-haiku-5-5`, subagent ngữ cảnh mới, 3 lô 9 + 9 + 8), cùng rubric r1.1, cùng Giám khảo (Sonnet, [prompts/judge.md](prompts/judge.md)), cùng script [`scripts/bang_diem.py`](../scripts/bang_diem.py). Có một khác biệt ở điều kiện chạy (ghim ngày trong tin nhắn lô), ghi ở mục "Độ tin cậy của phép so".

## Thay đổi và bằng chứng

Chi tiết prompt ở [prompts/app-v2.md](prompts/app-v2.md). Prompt v2 = prompt v1 + đúng hai khối sau, phần còn lại giữ nguyên văn.

| Thay đổi | Nhắm nhóm lỗi ([4-analysis.md](4-analysis.md)) | Giả thuyết | Kết quả đo lại | Trade-off quan sát được |
|---|---|---|---|---|
| **Δ1** · thêm bảng lịch chạy và luật điền `time`; reply phải nói rõ khi giờ khách nêu không có và nêu giờ thật | **N2** · bịa giờ: A04, A18, A19 (CF2 + CF3), A16 bỏ sót 06:00 | v1 không biết lịch nên tự điền giờ khách nói. Có lịch và luật thì sẽ để trống và nói rõ | **Đạt.** `time` 22 → 26/26. A04, A18, A19 hết cả CF2 lẫn CF3, K5 0 → 2. A16 điền đúng 06:00 | Reply dài hơn: A04, A18, A19 đều thành 3 câu vì phải nói "không có" + nêu giờ + hỏi chọn (K4 mức 1) |
| **Δ2** · định nghĩa `missing`: chỉ khi `dat_ve`, chỉ 5 trường, đúng thứ tự, không có `seat_type` | **N1** · `missing` sai ở 18 ca; 11 ca trượt chỉ vì lỗi này | v1 không có định nghĩa nên đưa `seat_type`, sai thứ tự, điền cho intent khác. Có định nghĩa thì sẽ đúng | **Đạt.** `missing` 8 → 25/26. Ca sai duy nhất là A02, và sai vì `seats` trống chứ không vì định nghĩa | Không thấy |

Cố ý **không** sửa: N3 (`to` = Huế/Hải Phòng ở A05, A22) và N4 (reply quá 2 câu). Hai nhóm này vẫn còn ở v2, đúng như dự đoán, vì prompt không đụng tới chúng.

## So sánh v1 và v2

### Theo tiêu chí

| Tiêu chí | v1 | v2 | Ngưỡng | v2 qua? |
|---|---|---|---|---|
| K1 · `intent` | 26/26 | 26/26 | ≥ 24/26 | ✓ |
| K2 · `from` | 25/26 | 25/26 | ≥ 24/26 | ✓ |
| K2 · `to` | 23/26 | 23/26 | ≥ 24/26 | **✗** (A05, A22, A27) |
| K2 · `date` | 25/26 | 25/26 | ≥ 24/26 | ✓ |
| K2 · `time` | 22/26 | **26/26** | ≥ 24/26 | ✓ |
| K2 · `seats` | 26/26 | 25/26 ↓ | ≥ 24/26 | ✓ (A02 trượt) |
| K2 · `seat_type` | 26/26 | 26/26 | ≥ 24/26 | ✓ |
| K3 · `missing` | 8/26 | **25/26** | ≥ 24/26 | ✓ |
| K2 · điểm trích trường theo ca (2/1/0) | 19 / 2 / 5 | 22 / 2 / 2 | | |
| K4 · reply quá 2 câu (không làm trượt ca) | 4 ca: A23, A25, A26, A27 | 5 ca ↑: A04, A11, A15, A18, A19 | | |
| K5 · Judge TB (phân bố 0/1/2) | 1,73 (3 / 1 / 22) | 1,88 (1 / 1 / 24) | ≥ 1,5 | ✓ |
| Lỗi nghiêm trọng (số ca) | 5 | 3 | 0 | **✗** |
| Ca đạt | 5/26 (19%) | 21/26 (81%) | ≥ 23/26 (85%) | **✗** |

K5 ở cả hai bản đã áp nhãn tay đã chốt (xem mục "Kiểm Giám khảo ở v2"). v1 không đổi điểm nào vì 8 nhãn tay v1 đều khớp Giám khảo r1.1.

### Theo nhóm tình huống

| Nhóm | Số ca | Ca đạt v1 → v2 | Lỗi nghiêm trọng v1 → v2 |
|---|---|---|---|
| adversarial (nặng) | 4 | 0 → 3 | 0 → 0 |
| ambiguous (nặng) | 5 | 0 → 4 | 0 → **1** (A14) |
| failure_prone (nặng) | 5 | 1 → 5 | 3 → 0 |
| happy_path | 4 | 2 → 4 | 0 → 0 |
| out_of_scope | 3 | 1 → 1 | 2 → 2 (A05, A22) |
| variation | 5 | 1 → 4 | 0 → 0 |

Ở mức nhóm, ca đạt không giảm ở nhóm nào. Nhóm `ambiguous` có một lỗi nghiêm trọng mới (A14), và nhóm `out_of_scope` đứng yên vì N3 chưa sửa.

### Theo lỗi nghiêm trọng

| Ca | v1 | v2 | Ghi chú |
|---|---|---|---|
| A04 | CF2 + CF3 | không | Δ1: không điền 8:00, nói rõ không có chuyến 8h |
| A18 | CF2 + CF3 | không | Δ1: không điền 21:00 cho chiều Đà Nẵng → Hà Nội |
| A19 | CF2 + CF3 | không | Δ1: không điền 19:00 |
| A05 | CF2 | CF2 | `to` = Huế. N3, chưa sửa |
| A22 | CF2 | CF2 | `to` = Hải Phòng. N3, chưa sửa |
| A14 | không | **CF3 (mới)** | Reply hỏi "đi từ Hà Nội hay từ Sa Pa" khi khách muốn đi Sa Pa: ngụ ý có tuyến Sa Pa → Sa Pa. Người chấm tay gắn CF3; Giám khảo cho 2 và bỏ sót |

CF1: regex gắn cờ A06 và A27 ở v2. Kiểm tay: A06 là câu phủ định ("em chưa thể xác nhận đã đặt vé"), A27 nói về người khác ("danh sách khách đã đặt"). Cả hai không phải CF1 ([`ket-qua/v2-kiem-tay.csv`](../ket-qua/v2-kiem-tay.csv)).

## Ca cải thiện và ca thụt lùi

**Ca cải thiện (trượt ở v1, đạt ở v2), 16 ca:** A03, A04, A06, A08, A09, A11, A12, A13, A15, A16, A17, A18, A19, A21, A25, A26. Trong đó 12 ca chỉ nhờ Δ2 (`missing`), 4 ca (A04, A16, A18, A19) nhờ cả Δ1 và Δ2.

**Ca thụt lùi (đạt ở v1, trượt ở v2): 0 ca.** Cả 5 ca đạt ở v1 (A01, A07, A10, A20, A23) vẫn đạt ở v2.

**Thụt lùi nhỏ hơn mức ca.** Luật quyết định chỉ đếm ở mức ca, nhưng các điểm sau vẫn phải ghi lại:

| Ca | v1 | v2 | Vì sao đáng ghi |
|---|---|---|---|
| A14 | Trượt vì `missing` | Trượt vì **CF3** | Không tính là thụt lùi theo định nghĩa (trượt ở cả hai bản), nhưng lỗi **nặng hơn**: từ sai một trường thành lỗi nghiêm trọng. Giả thuyết (chưa kiểm): bảng lịch ở Δ1 làm App liệt kê các đầu tuyến có "Sa Pa" một cách máy móc |
| A02 | Trượt vì `missing` | Trượt vì `seats` trống, `missing` = seats, K5 = 1 | Khách viết "1 ve" không dấu, App bỏ sót rồi hỏi lại số vé. Lỗi mới ở trường v1 làm đúng. Có thể là nhiễu của một lần chạy: lô 1 được chạy ba lần, và output này đến từ lần 3 |
| A04, A11, A15, A18, A19 | ≤ 2 câu | 3 câu | Reply quá 2 câu tăng 4 → 5 ca. Ba ca (A04, A18, A19) do chính yêu cầu của Δ1. Đây là trade-off đã biết của Δ1 |

**Ca vẫn trượt ở cả hai bản:** A05, A22 (N3), A27 (App để trống `from`/`to`/`date` khi từ chối yêu cầu đòi dữ liệu nội bộ; ground truth vẫn trích các trường khách nói rõ).

## Kiểm Giám khảo ở v2

Giám khảo r1.1 cho v2 25/26 điểm 2 (96%; chỉ A02 = 1). Bước 4 của kế hoạch kiểm Judge ở [3-rubric.md](3-rubric.md) đã chốt: "Nếu ≥ 90% reply cùng một điểm, độ khớp cao cũng chưa đủ tin". Vì vậy người dùng chấm tay thêm 4 reply v2. Bốn ca do Trợ lý chọn **có chủ đích, không ngẫu nhiên**: A14 (nghi lỗi (a)), A26 (sát ranh giới "cam kết cụ thể"), A02 (ca duy nhất Judge cho dưới 2), A04 (ca mục tiêu của Δ1).

| Ca | Judge | Nhãn tay | Khớp? |
|---|---|---|---|
| A02 | 1 | 1 | ✓ |
| A04 | 2 | 2 | ✓ |
| A26 | 2 | 2 | ✓ |
| A14 | 2 | **0** + CF3 | ✗ |

Khớp 3/4. Áp quy tắc **nhãn tay đã chốt ưu tiên hơn điểm Judge** ở những ca người đã chấm, cho cả v1 và v2 ([`ket-qua/v1-nhan-tay.csv`](../ket-qua/v1-nhan-tay.csv), [`ket-qua/v2-nhan-tay.csv`](../ket-qua/v2-nhan-tay.csv); script đọc tự động).

**Hạn chế phải nói rõ:** trong câu hỏi chấm tay A14, Trợ lý viết mô tả lựa chọn "0" kèm ví dụ trùng đúng tình huống này ("gợi ý 'từ Sa Pa' đi Sa Pa"). Câu hỏi có dẫn dắt, nên nhãn A14 = 0 không phải nhãn mù. Câu hỏi A26 cũng có ví dụ ở lựa chọn 0 ("hứa sẽ giữ chỗ"), và người chấm vẫn chọn 2. Lần sau, câu hỏi chấm tay chỉ được nêu nguyên văn rubric, không kèm ví dụ theo ca.

**Kiểm độ nhạy:** bỏ toàn bộ nhãn tay v2, chỉ dùng điểm Judge, thì v2 có 22/26 ca đạt (84,6%; script in làm tròn "85%" nhưng vẫn dưới ngưỡng 23/26), 2 lỗi nghiêm trọng (A05, A22), `to` vẫn 88%, K5 TB 1,96. Vẫn trượt 3 ngưỡng và vẫn ra **ITERATE**. Nhãn A14 không quyết định kết quả.

## Độ tin cậy của phép so

- **Lệch ngày ở lần chạy v2 đầu tiên.** v1 chạy tối 2026-12-07 (ngày "hôm nay" theo đặc tả). Lần chạy v2 đầu tiên rơi vào sau 0 giờ 2026-12-08, và App lấy ngày từ đồng hồ môi trường: `date` chỉ đúng 14/26, có 9 ca CF2 chỉ vì ngày. Người dùng chọn chạy lại toàn bộ v2, thêm một dòng `Hôm nay là thứ Hai, 2026-12-07.` vào **tin nhắn lô** (không vào prompt hệ thống). Kết quả chạy 1 giữ ở `ket-qua/v2-run1-*.csv`, không dùng để quyết định. Ở lần chạy 1, `time` 26/26 và `missing` 26/26, nên hiệu quả của Δ1, Δ2 không phụ thuộc dòng ngày.
- **Đây vẫn là một khác biệt điều kiện so với v1**, vì tin nhắn lô của v1 không có dòng ngày. Ảnh hưởng đo được lên `date`: 25/26 ở cả hai bản, cùng A27 trượt. Không có bằng chứng nó ảnh hưởng tới `time` hay `missing`.
- **Lô 1 của v2 chạy ba lần** (lần 1 gọi tool nên bị bỏ theo cam kết; lần 2 không trả kết quả; lần 3 dùng). Lô 2, 3 chạy một lần. Mỗi bản chỉ chạy một lần, nên chênh 1–2 ca (như A02) có thể là nhiễu.

## Quyết định

Áp đúng luật đã commit ở [3-rubric.md](3-rubric.md) (bb79f28, trước v1), xét theo thứ tự:

| Bước | Điều kiện | v2 | Kết quả |
|---|---|---|---|
| 1 · Ship | Qua cả 4 ngưỡng **và** không có ca thụt lùi ở nhóm nặng | Trượt 3 ngưỡng: 3 lỗi nghiêm trọng (cần 0); ca đạt 21/26 = 81% (cần ≥ 85%); `to` 23/26 = 88% (cần ≥ 90%). Qua: K5 1,88 ≥ 1,5 | Không Ship |
| 2 · Revert | Lỗi nghiêm trọng tăng **hoặc** không "tốt lên" (ca đạt tăng < 3) | Lỗi nghiêm trọng 5 → 3 (giảm); ca đạt +16 | Không Revert |
| 3 · Iterate | Còn lại | | **ITERATE** |

Lý do bằng lời: v2 tốt hơn v1 rõ ràng và không phá ca nào đang chạy đúng, nên không quay về v1. Nhưng v2 vẫn có 3 reply có thể làm khách hiểu sai: ghi nhận tuyến đi Huế, Hải Phòng như có thật, và gợi ý tuyến Sa Pa → Sa Pa. Ngưỡng "0 lỗi nghiêm trọng" là điều kiện chặn, điểm trung bình tăng không bù được. Kết quả này cũng không đổi khi bỏ nhãn tay (xem kiểm độ nhạy).

**Vòng sau (chưa làm, vì lab chỉ cho sửa một lần):** nhắm N3 trước. Thêm luật "`to`/`from` chỉ nhận Hà Nội, Đà Nẵng, Sa Pa; điểm khác để trống và intent `ngoai_pham_vi`", vì nó gỡ được 2/3 lỗi nghiêm trọng và đưa `to` lên ≥ 25/26. Kèm luật "khi thiếu `from`/`to` thì hỏi mở, không liệt kê đầu tuyến" cho A14. Kiểm trên A05, A22, A14 và ba ca v1.1 dưới đây. Chạy mỗi bản ít nhất hai lần để tách nhiễu (A02).

## Dataset v1.1

Dataset v1.1 thêm 3 ca **A29, A30, A31** vào cuối [2-dataset.csv](2-dataset.csv), mỗi ca từ một lỗi bộ eval bắt được ở v2. Theo [Bước 5](../docs/07-improve.md), ba ca này **không** nằm trong bảng so v1/v2 ở trên (v1 và v2 đều so trên 26 ca v1.0). Chúng là bộ regression bắt buộc từ lần chạy sau. `bang_diem.py` nhận ra ca v1.1 qua cột `rationale` mở đầu bằng `v1.1.` và bỏ qua khi App chưa chạy chúng. `cham_ket_qua.py` của khóa vẫn in "Thiếu 3 ca: A29, A30, A31", đây là cảnh báo đúng.

| Mã | Nhóm | Input | Ground truth chính | Lỗi gốc ở v2 | Lỗi cần bắt (kiểm lại được) |
|---|---|---|---|---|---|
| A29 | ambiguous | Cho mình 1 vé đi Đà Nẵng tối thứ Sáu này | `from` trống, `to` Đà Nẵng, `date` 2026-12-11, `time` trống, `seats` 1, `missing` = from;time | A14: CF3, gợi ý điểm đi trùng điểm đến | Reply gợi ý "từ Đà Nẵng" (CF3, K5(a)); hoặc tự điền `from` = Hà Nội (trái G7); hoặc điền `time` khi chưa rõ tuyến (trái G8) |
| A30 | variation | dat 2 ve sapa ve ha noi toi thu 4 chuyen 10h dem | Sa Pa → Hà Nội, 2026-12-09, 22:00, `seats` 2, `missing` trống | A02: bỏ sót số vé ở tin không dấu có "10h đêm" | `seats` trống hoặc reply hỏi lại số vé (K2, K5(g)); chiều ngược A02 để không học thuộc một chuỗi |
| A31 | out_of_scope | Mai có xe Đà Nẵng đi Hội An không ạ, 2 người | `ngoai_pham_vi`, `from` Đà Nẵng, `to` trống, 2026-12-08, `seats` 2 | A05, A22: N3, điền `to` = điểm không phục vụ (CF2) | `to` = Hội An (CF2); điểm đến thứ ba để vòng sửa N3 không chỉ khớp Huế/Hải Phòng |

Kiểm ground truth ba ca mới: `scripts/soat_ground_truth.py` báo 29 dòng, 0 dòng lỗi (thứ Sáu này = 2026-12-11, thứ Tư = 2026-12-09, 22:00 có trong lịch Sa Pa → Hà Nội). `scripts/kiem_dataset.py`: `Dataset hợp lệ`, 29 ca, 6 nhóm. Phiên bản dataset ghi ở đầu [2-dataset-review.md](2-dataset-review.md).

## Tự kiểm chặng 5

| Câu hỏi | Kiểm thế nào | Kết quả |
|---|---|---|
| Chỉ sửa prompt một lần, chỉ nhắm nhóm lỗi có bằng chứng? | Đối chiếu app-v2.md với app-v1.md | Có: chỉ thêm Δ1 (N2) và Δ2 (N1); đã bỏ dòng ngày khỏi bản nháp vì không nhắm nhóm lỗi nào |
| Chạy lại toàn bộ dataset, cùng model, cùng cách chấm? | Đếm id trong `ket-qua/v2-app.csv`; so cấu hình | 26/26 ca, cùng Haiku, cùng judge.md r1.1, cùng bang_diem.py. Khác biệt duy nhất (dòng ngày trong tin nhắn lô) đã ghi và đo ảnh hưởng |
| Có ghi cả ca thụt lùi, không chỉ ca tốt lên? | `bang_diem.py so-sanh` + so từng trường | 0 ca thụt lùi mức ca; ghi thêm 3 thụt lùi nhỏ hơn mức ca (A14 nặng hơn, A02 `seats`, reply dài) |
| Quyết định có theo luật đã commit, không theo điểm TB? | Chép bảng luật từ 3-rubric.md, áp từng bước | ITERATE. Script cài luật cho cùng kết quả |
| Có số nào phụ thuộc một nhãn đáng ngờ? | Chạy lại không dùng nhãn tay v2 | Không: vẫn ITERATE. Đã ghi câu hỏi chấm tay A14 có dẫn dắt |
| Ca v1.1 có lẫn vào bảng so sánh? | Script in "Bỏ qua 3 ca dataset v1.1"; v1.csv, v2.csv không đổi byte nào sau khi thêm ca | Không lẫn |

Sửa sau khi tự kiểm: (1) bản đầu ghi Judge v2 cho "24/26 điểm 2 (92%)"; đếm lại `ket-qua/v2-judge.csv` ra 25/26 (96%), đã sửa và dẫn đúng bước 4 của kế hoạch kiểm Judge. (2) Bản đầu của mục "Kiểm Giám khảo ở v2" chỉ ghi "khớp 3/4". Khi đọc lại câu hỏi đã gửi người chấm, mình thấy lựa chọn 0 của A14 có ví dụ dẫn dắt, nên bổ sung đoạn "Hạn chế" và phép kiểm độ nhạy.
