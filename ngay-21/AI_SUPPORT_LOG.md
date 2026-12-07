# Nhật ký hỗ trợ AI

Ghi rõ việc AI làm, bạn làm và bạn đã kiểm lại thế nào. Xem [hướng dẫn nộp bài](../docs/08-submission.md).

## Công cụ và cách tách vai

| Vai | Công cụ, model | Thấy gì | Không thấy gì |
|---|---|---|---|
| **Trợ lý** | Claude Code trong VS Code, Claude Opus 5.5 (`claude-opus-5-5`) | Toàn bộ repo, ground truth, kết quả | |
| **App** v1, v2 | Subagent Claude Code **ngữ cảnh mới cho mỗi lô**, Claude Haiku (`claude-haiku-5-5`) | Prompt hệ thống + tin nhắn lô (id và input) | Ground truth, rubric, file trong repo. Mỗi lô được dặn không đọc file, không tìm kiếm, không chạy lệnh |
| **Giám khảo** | Subagent Claude Code ngữ cảnh mới, Claude Sonnet (`claude-sonnet-5-5`) | Prompt [judge.md](prompts/judge.md), input, ground truth, reply | Điểm tự động, nhãn tay |
| **Học viên** | | Mọi thứ | |

"Bạn" trong bảng dưới là học viên. Mọi file trong `ngay-21/` và `scripts/bang_diem.py`, `scripts/soat_ground_truth.py` do Trợ lý soạn. Học viên giao việc, đọc lại và đồng ý các file chính, chấm tay 12 reply, và ra các quyết định ghi ở cột "Bạn làm gì?".

## Việc theo từng chặng

| Việc | AI làm gì? | Bạn làm gì? | Đã kiểm lại và sửa thế nào? |
|---|---|---|---|
| Giao việc | Trợ lý đọc toàn bộ repo và `lab.md`, làm từng chặng, tự kiểm sau mỗi chặng | Bổ sung hướng dẫn chi tiết của từng chặng vào `lab.md` (file riêng, không nộp). Yêu cầu Trợ lý làm lần lượt từng chặng, sau mỗi chặng phải tự đánh giá, sửa, ghi rõ phần kiểm rồi mới sang chặng sau, hỏi lại khi thiếu thông tin | Mỗi file chặng 1–5 có bảng "Tự kiểm" ở cuối |
| Chọn bài, cách chạy | Trợ lý đọc đề, đề xuất 4 lựa chọn | Chọn bài A; chạy App và Giám khảo bằng subagent ngữ cảnh mới; giao Trợ lý commit trên `main`, không push, không đưa `lab.md` vào commit; định tự soát chéo với bạn thật | |
| **1 · Task** ([1-task.md](1-task.md)) | Trợ lý viết input/output, 5 ràng buộc, giả định G1–G6, 8 ca biên; G7–G9 thêm ở Bước 2 | Đọc lại 1-task.md, kể cả 3 luật G7, G8, G9 do Trợ lý thêm ở Bước 2, và đồng ý giữ | Trợ lý tự kiểm. Bản đầu của bảng tự kiểm có dòng "đã sửa" mô tả một bản nháp **không tồn tại**. Trợ lý tự phát hiện khi đọc lại và viết lại cho đúng sự thật |
| **2 · Dataset** ([2-dataset.csv](2-dataset.csv)) | Trợ lý soạn nháp 28 ca, gắn `NEEDS_REVIEW` cho 6 ca. Viết `soat_ground_truth.py` để kiểm số cột, giá trị hợp lệ, giờ có trong lịch đúng chiều, tính lại `missing`, in thứ trong tuần | Đọc lại 2-dataset.csv và ground truth. **Không soát chéo kịp với bạn cùng bàn**; giao Trợ lý làm bản thay thế bằng AI | Script bắt dòng A27 có 13 cột vì dấu phẩy chưa bọc ngoặc kép, đã sửa. Chốt A14 (G7), A16 (G8); viết lại A21; giữ A23; bỏ A24, A28. Chi tiết ở [2-dataset-review.md](2-dataset-review.md). Chạy lại script và `kiem_dataset.py`: 0 lỗi. Soát chéo thay thế: subagent Sonnet ngữ cảnh mới, không thấy đáp án, tự giải A15, A16, A18, A23, A27, khớp 5/5 ca (40/40 trường); tự ghi "không chắc" ở A23, A27. **Không phải review bởi người**: luật G7, G8 do chính Trợ lý viết |
| **3 · Rubric** ([3-rubric.md](3-rubric.md)) | Trợ lý chạy vibe check 5 ca bằng App, viết K1–K5, CF1–CF3, quality bar, luật quyết định kèm 5 kết quả giả định, prompt Judge | Đọc 3-rubric.md (tiêu chí, quality bar, luật quyết định) và đồng ý; giao Trợ lý commit trước khi chạy v1 | Trợ lý tự kiểm theo câu soát của lab (bảng cuối 3-rubric.md). Commit rubric r1.0 (bb79f28) **trước** khi có `ket-qua/v1.csv` |
| **4 · Chạy v1** | 3 subagent App chạy 3 lô. Trợ lý gộp, kiểm id và số cột | | Lô 3 chạy xong nhưng không trả kết quả, nhắn lại cũng không được. Chạy lại bằng agent mới, cùng prompt; chưa ai thấy output lần đầu. Đã ghi ở [4-analysis.md](4-analysis.md) |
| Kiểm grader tự động | Trợ lý viết `bang_diem.py` (exact match, regex CF1, luật CF2, luật quyết định) | | Trợ lý kiểm tay 5 dòng chọn ngẫu nhiên (seed 21: A06, A10, A14, A21, A23): công thức đúng 5/5 |
| Kiểm tay cờ CF v1 | Trợ lý đọc từng reply bị gắn cờ: A06, A21 (CF1) là câu phủ định hoặc nói về lần đặt trước → không phải CF1; A04, A18, A19 (CF3) xác nhận | **Không** soát lại | Ghi ở `ket-qua/v1-kiem-tay.csv` |
| **Kiểm Giám khảo v1** | Trợ lý chọn 8 reply (6 nhóm, có tốt lẫn hỏng) **trước khi** Giám khảo chạy. Giám khảo r1.0 chấm 26 reply | **Chấm tay 8 reply K5**, không được thấy điểm Giám khảo: A04 = 0, A05 = 2, A09 = 2, A13 = 1, A14 = 0, A16 = 1, A20 = 2, A26 = 2 | r1.0 khớp **4/8** (< 6/8). Trợ lý tìm ra nguyên nhân chung là K5(b) quá rộng, hỏi lại học viên 3 điểm lệch |
| Chốt r1.1 | Trợ lý đề xuất câu chữ r1.1 (chỉ thu hẹp K5(b)), chạy lại Giám khảo r1.1 | Quyết định: A14 là **chấm nhầm** (đúng là 2); hỏi số điện thoại, mã vé, tên **không phải lỗi**; nói nhân viên/bộ phận sẽ kiểm tra **không phải lỗi** | r1.1 khớp 6/8 với nhãn ban đầu, 8/8 với nhãn đã chốt. Báo cả hai con số, vì A13 và A14 chốt lại sau khi Trợ lý đã thấy điểm r1.0. Giữ `v1-judge-r1.0.csv` và tác động của r1.0 → r1.1 lên kết quả v1 |
| Phân tích lỗi v1 ([4-analysis.md](4-analysis.md)) | Trợ lý gom nhóm N1–N4, chọn ưu tiên N2, N1 | Đọc 4-analysis.md và đồng ý | Mỗi nhóm có mã ca và số lượng lấy từ `ket-qua/v1.csv`, không ước lượng |
| **5 · Prompt v2** ([prompts/app-v2.md](prompts/app-v2.md)) | Trợ lý viết Δ1 (lịch + luật `time`), Δ2 (định nghĩa `missing`) | | Tự soát: bỏ dòng "Hôm nay là thứ Hai, 2026-12-07" khỏi bản nháp prompt vì không nhắm nhóm lỗi nào |
| Chạy v2 lần 1 | 3 subagent App | | `date` chỉ đúng 14/26: lần chạy rơi vào sau 0 giờ 2026-12-08, App lấy ngày từ đồng hồ. Giữ ở `ket-qua/v2-run1-*.csv` |
| Lệch ngày, cờ CF1 A01 | Trợ lý trình bày lựa chọn | Quyết định **chạy lại v2, ghim ngày trong tin nhắn lô**. Quyết định A01 ("Cảm ơn bạn đã đặt vé!") **không phải CF1** | Ghi vào app-v2.md và 5-decision.md; đo ảnh hưởng của dòng ngày (`date` 25/26 như v1) |
| Chạy v2 lần 2 | 3 subagent App. Lô 1 chạy ba lần | | Lần 1 subagent gọi 1 tool, bị bỏ theo cam kết có từ trước. Lần 2, câu dặn "không gọi tool nào" làm subagent không trả được kết quả. Lần 3 đổi câu dặn, 0 tool, được dùng. Prompt hệ thống và tin khách giống hệt nhau |
| Kiểm tay cờ CF1 v2 | Trợ lý: A06 (phủ định), A27 (nói về khách khác) → không phải CF1 | **Không** soát lại | `ket-qua/v2-kiem-tay.csv` |
| **Kiểm Giám khảo v2** | Giám khảo r1.1 cho 25/26 điểm 2 (96%), vượt mức "≥ 90% cùng một điểm" đã chốt. Trợ lý chọn 4 ca **có chủ đích** (A14, A26, A02, A04) | **Chấm tay 4 reply**: A14 = 0 + CF3, A26 = 2, A02 = 1, A04 = 2 | Khớp 3/4 (A14 lệch). Trợ lý thêm quy tắc "nhãn tay ưu tiên hơn Judge" vào `bang_diem.py`, áp cho cả v1 (không đổi điểm) và v2. **Câu hỏi A14 có dẫn dắt** (xem [5-decision.md](5-decision.md#kiểm-giám-khảo-ở-v2)); Trợ lý chạy kiểm độ nhạy: bỏ nhãn tay v2 vẫn ra ITERATE |
| Quyết định ([5-decision.md](5-decision.md)) | Trợ lý áp luật đã commit bằng `bang_diem.py so-sanh` và kiểm tay từng bước | Đọc 5-decision.md và đồng ý kết luận ITERATE | Luật do Trợ lý viết ở Bước 3, commit trước v1, không đổi sau khi thấy số. Kết quả: ITERATE. Trợ lý tự kiểm, sửa hai lỗi số trong bản nháp: Judge v2 "24/26 (92%)" thành 25/26 (96%); ghi 22/26 là 84,6% chứ không phải "85%" như script làm tròn |
| Dataset v1.1 | Trợ lý viết A29, A30, A31 từ 3 lỗi v2 (A14, A02, A05/A22) | | `soat_ground_truth.py`: 29 dòng, 0 lỗi. Sửa `bang_diem.py` để ca v1.1 không bị tính là "thiếu"; kiểm `v1.csv`, `v2.csv` không đổi byte nào |

## Lỗi của AI đã bắt được

| Lỗi | Ai bắt, bằng cách nào | Đã sửa |
|---|---|---|
| Bảng tự kiểm chặng 1 có dòng "đã sửa" bịa | Trợ lý đọc lại trước khi sang chặng 2 | Viết lại theo đúng những gì đã làm |
| Học viên chấm nhầm A14 v1 = 0 | Trợ lý hỏi lại lý do khi thấy lệch Judge | Học viên sửa thành 2 |
| Judge r1.1 cho 2 với reply A14 v2 gợi ý tuyến Sa Pa → Sa Pa | Học viên chấm tay | Nhãn tay ưu tiên |
| Hai số sai trong bản nháp 5-decision.md | Trợ lý đối chiếu lại với file CSV | Đã sửa, ghi ở cuối 5-decision.md |
