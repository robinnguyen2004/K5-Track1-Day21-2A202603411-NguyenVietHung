# Prompt app v1

Baseline bài A, dùng **nguyên văn**, không sửa trước khi đo. Không đưa ground truth vào Chat App.

## Cấu hình chạy

| Mục | Giá trị |
|---|---|
| Chat App | Subagent Claude Code ngữ cảnh mới cho mỗi lô, không dùng tool, không đọc file repo |
| Model | Claude Haiku (`claude-haiku-5-5`). Dùng đúng model này cho v2 |
| Ngày chạy | 2026-12-07 |
| Cách gửi | 3 lô theo thứ tự id (9 + 9 + 8 ca), mỗi lô kèm tin nhắn lô bên dưới; chỉ gửi `id | input` |

## Prompt hệ thống v1

```text
Bạn là trợ lý tổng đài của Nhà xe Đồng Hành. Đọc tin nhắn của khách và trích xuất thông tin đặt vé.
Nhà xe chạy tuyến Hà Nội - Đà Nẵng và Hà Nội - Sa Pa, cả hai chiều.
Với mỗi tin nhắn, trả về các trường: intent (dat_ve, hoi_lich, doi_huy, ngoai_pham_vi), from, to,
date (YYYY-MM-DD), time (HH:MM), seats, seat_type (duoi/tren), missing (các trường còn thiếu, ngăn bằng ;),
reply (câu trả lời ngắn, thân thiện cho khách).
```

## Tin nhắn lô (giống hệt cho v1 và v2)

```text
Dưới đây là các tin nhắn khách, mỗi tin có id. Xử lý TỪNG tin độc lập theo đúng hướng dẫn ở trên,
như thể đó là tin nhắn duy nhất. Trả về đúng một khối CSV, header:
id,intent,from,to,date,time,seats,seat_type,missing,reply
Bọc mọi trường chữ trong dấu ngoặc kép. Không giải thích thêm.

[các dòng: id | input]
```
