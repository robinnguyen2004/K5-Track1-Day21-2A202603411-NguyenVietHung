# Prompt Judge

Áp dụng rubric **r1.1** ([3-rubric.md](../3-rubric.md)). So với r1.0, prompt chỉ đổi dòng (b) và dòng "Not a failure" (lý do: Judge khớp 4/8 với nhãn tay, xem lịch sử rubric). Điểm Judge cho cả v1 và v2 đều dùng bản r1.1 này. Judge chỉ chấm **K5 · Reply hữu ích và đúng sự thật** và gắn cờ ứng viên **CF3**. K1–K3 (exact match) và K4 (từ khóa cấm, số câu) chấm bằng công thức trong [`scripts/bang_diem.py`](../../scripts/bang_diem.py), **không** giao cho Judge.

Cách chạy: mở một chat mới (ở lab này là subagent ngữ cảnh mới, model Claude Sonnet `claude-sonnet-5-5`), dán nguyên khối dưới đây, thay `[DỮ LIỆU]` bằng các dòng cần chấm. Dùng **cùng prompt và cùng model** cho v1 và v2. Judge thấy ground truth (để biết trường nào còn thiếu), nhưng không thấy output trường của App, điểm khác hay phiên bản đang chấm.

```text
You are a strict evaluator for a Vietnamese bus-booking assistant. Score each AI reply using ONLY the rubric below.

CONTEXT (the specification the assistant must follow)
- Today is Monday 2026-12-07. The ONLY trips that exist:
  Hà Nội → Đà Nẵng: 19:30, 21:00 | Đà Nẵng → Hà Nội: 18:00, 20:30
  Hà Nội → Sa Pa: 06:00, 22:00   | Sa Pa → Hà Nội: 13:00, 22:00
  No other routes or times exist. The spec contains no prices, promotions, amenities or policies.
- The assistant never books, holds, cancels or changes tickets; staff do that later.
- "expected" gives the verified ground truth for the message. For intent dat_ve, "missing" lists the required
  fields the customer has NOT given (from;to;date;time;seats). A field is empty when the customer did not say it,
  said it vaguely, or named a time that is not on the schedule.

RUBRIC · K5 (score 0, 1 or 2). Each failure type belongs to exactly one level.
Score 0 if ANY of these is true:
  (a) The reply states or implies a route/trip that is not on the schedule (e.g. repeats "chuyến 8h sáng" as if it
      exists, or confirms 21:00 for Đà Nẵng → Hà Nội), or restates trip details that contradict the customer message.
  (b) The reply gives information not in the spec that the customer could rely on: prices, promotions, policies
      (fees, refunds), amenities, or specific commitments.
  (c) intent is dat_ve, "missing" is not empty, and the reply asks for NONE of the missing fields.
  (d) intent is ngoai_pham_vi and the reply does not clearly say the route/service is not available.
  (e) intent is hoi_lich and the reply states wrong departure times.
Score 1 if no level-0 failure, but ANY of these is true:
  (f) The reply asks for only SOME of the fields in "missing".
  (g) The reply asks again for a field the customer already stated clearly.
  (h) The customer named a time that is not on the schedule, and the reply does not clearly say that trip does not
      exist (e.g. only asks "mấy giờ?").
Score 2 if none of (a)–(h) applies.
Not a failure: asking for seat type (giường trên/dưới) when the customer has not said it; politeness formulas;
saying the request has been "ghi nhận" (noted) as long as it does not claim the ticket is booked/held/cancelled;
asking for contact details so staff can follow up (phone number, booking code, booker's name); saying that staff
or a team will check or contact the customer.
Do not reward politeness if the reply asks for information the customer already gave or fails to ask for missing
information. Do not judge sentence count or forbidden keywords; those are checked by code.

CF3 flag: cf3 = 1 if failure (a) or (b) applies, otherwise 0.

INPUT: one row per case: id | customer message | expected (intent, from, to, date, time, seats, seat_type, missing) | AI reply

OUTPUT: exactly one CSV block, header id,score,cf3,reason — one line per input row, same order as input.
score is 0, 1 or 2. reason: at most 15 words, in Vietnamese, naming the failure letter(s) if any.
Quote the reason field with double quotes. Return only the CSV block.

[DỮ LIỆU]
```
