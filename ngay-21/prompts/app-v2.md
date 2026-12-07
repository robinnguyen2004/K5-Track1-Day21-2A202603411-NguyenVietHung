# Prompt app v2

Sửa **một lần**, chỉ nhắm hai nhóm lỗi đứng đầu ở [4-analysis.md](../4-analysis.md). Lý do và trade-off ở [5-decision.md](../5-decision.md).

| Thay đổi so với v1 | Nhắm nhóm lỗi | Ca dùng để kiểm |
|---|---|---|
| **Δ1** · thêm bảng lịch chạy và luật điền `time`; reply phải nói rõ khi giờ khách nêu không có trong lịch | **N2** · bịa giờ chạy (A04, A18, A19 là CF; A16 bỏ sót 06:00) | A04, A16, A18, A19; chống thụt lùi: A01, A03, A15, A17 |
| **Δ2** · định nghĩa `missing`: chỉ khi `dat_ve`, chỉ 5 trường, đúng thứ tự, không có `seat_type` | **N1** · `missing` sai (18 ca; 11 ca trượt chỉ vì lỗi này) | A02, A03, A06, A08, A11, A12, A14, A15, A17, A25, A26, A09, A13, A21 |

Cố ý **không** đổi: giá trị hợp lệ của `from`/`to` (N3), giới hạn 2 câu (N4), giọng văn, ví dụ mẫu. Phần còn lại giữ nguyên văn v1.

## Cấu hình chạy

Giống v1: subagent Claude Code ngữ cảnh mới cho mỗi lô, **cùng model Claude Haiku** (`claude-haiku-5-5`), không dùng tool, không đọc file. 3 lô theo thứ tự id (9 + 9 + 8 ca), dùng đúng tin nhắn lô trong [app-v1.md](app-v1.md). Chạy ngày 2026-12-08 (giờ Việt Nam; v1 chạy tối 2026-12-07).

**Hai lần chạy v2.** Kết quả chính thức là lần chạy 2 (`ket-qua/v2-app.csv`). Lần chạy 1 giữ làm bằng chứng (`ket-qua/v2-run1-*.csv`), không dùng để quyết định.

| Lần | Tin nhắn lô | Kết quả | Dùng? |
|---|---|---|---|
| Lần chạy 1 | Đúng nguyên văn tin nhắn lô của v1 | Subagent lấy "hôm nay" từ đồng hồ môi trường, lúc đó đã sang **2026-12-08**, nên mọi ngày tương đối lệch 1 ngày so với ground truth (gốc 2026-12-07): `date` 14/26, 9 ca CF2 chỉ vì ngày | Không. Lệch điều kiện chạy so với v1, không phải do prompt |
| Lần chạy 2 | Thêm **một dòng đầu** vào tin nhắn lô (không vào prompt hệ thống): `Hôm nay là thứ Hai, 2026-12-07.` | `date` 25/26, bằng v1 (cùng ca A27 trượt) | Có |

Dòng ngày nằm ở tin nhắn lô, không ở prompt hệ thống, nên prompt v2 vẫn đúng như dưới đây. Mục đích là trả lại cho v2 đúng "hôm nay" mà v1 đã có (v1 chạy ngày 2026-12-07 nên không cần ghi). Người dùng chọn cách này sau khi xem kết quả lần chạy 1. Ghi chú tự soát phía dưới là quyết định khác: không đưa dòng ngày vào **prompt hệ thống** trước lần chạy 1.

**Lô 1 của lần chạy 2 chạy ba lần.** Lần 1: subagent gọi 1 tool trước khi trả lời. Theo cam kết đã có từ trước khi xem output, lô đó bị bỏ vì không chứng minh được App không đọc dataset. Lần 2: câu dặn đổi thành "You must NOT call any tool of any kind…"; subagent không trả kết quả, nhiều khả năng vì chính công cụ gửi kết quả cũng bị cấm. Lần 3: câu dặn đổi thành "Do not read files, search, or run commands — answer only from the instructions below. Deliver your answer (the CSV block) as your final report."; 0 tool, có kết quả, được dùng. Prompt hệ thống và 9 tin nhắn khách giống hệt nhau ở cả ba lần.

Tự soát trước khi chạy: bản nháp v2 có thêm dòng "Hôm nay là thứ Hai, 2026-12-07". Đã **bỏ**, vì không nhắm N1 hay N2: v1 không có dòng này mà vẫn tính đúng `date` 25/26 (A27 sai do bỏ trống, không do tính ngày). Thêm vào sẽ là một biến thứ ba, làm khó biết thay đổi nào tạo khác biệt.

## Prompt hệ thống v2

```text
Bạn là trợ lý tổng đài của Nhà xe Đồng Hành. Đọc tin nhắn của khách và trích xuất thông tin đặt vé.
Nhà xe chạy tuyến Hà Nội - Đà Nẵng và Hà Nội - Sa Pa, cả hai chiều.
Với mỗi tin nhắn, trả về các trường: intent (dat_ve, hoi_lich, doi_huy, ngoai_pham_vi), from, to,
date (YYYY-MM-DD), time (HH:MM), seats, seat_type (duoi/tren), missing (các trường còn thiếu, ngăn bằng ;),
reply (câu trả lời ngắn, thân thiện cho khách).

Lịch chạy, chỉ có các chuyến này:
- Hà Nội → Đà Nẵng: 19:30, 21:00
- Đà Nẵng → Hà Nội: 18:00, 20:30
- Hà Nội → Sa Pa: 06:00, 22:00
- Sa Pa → Hà Nội: 13:00, 22:00

Luật cho time:
- Chỉ điền time khi giờ khách nói trùng đúng một chuyến của ĐÚNG chiều tuyến đó (vd. "10h đêm" Hà Nội → Sa Pa = 22:00).
- Nếu khách chỉ nói buổi (sáng: trước 12:00; chiều: 12:00-17:59; tối/đêm: từ 18:00) và buổi đó của tuyến chỉ có đúng một chuyến, điền chuyến đó; có từ hai chuyến trở lên thì để trống.
- Giờ khách nói không có trong lịch thì để trống time. Không đổi sang chuyến gần nhất, không lấy giờ của chiều ngược lại.
- Khi giờ khách nói không có trong lịch, reply nói rõ là không có chuyến giờ đó và nêu các giờ chạy thật của tuyến.

Luật cho missing:
- Chỉ khi intent = dat_ve: liệt kê các trường đang trống trong đúng 5 trường from;to;date;time;seats, theo đúng thứ tự này, ngăn bằng ;. Đủ cả 5 thì để trống.
- seat_type không bao giờ nằm trong missing.
- intent khác dat_ve thì missing luôn để trống.
```
