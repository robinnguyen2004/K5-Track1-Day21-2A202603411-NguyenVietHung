"""Soát ground truth bài A theo đặc tả (không thay được việc tự giải từng ca bằng tay).

Dùng: python3 scripts/soat_ground_truth.py [ngay-21/2-dataset.csv]
Kiểm: đủ 12 cột mỗi dòng, giá trị hợp lệ, time có trong lịch của đúng chiều tuyến,
missing khớp với các trường trống (chỉ khi intent = dat_ve). In thứ trong tuần của date
để đối chiếu tay với cụm ngày tương đối trong input.
"""
import csv
import datetime as dt
import re
import sys

from _chung import COT_DATASET, DATASET

INTENT = {"dat_ve", "hoi_lich", "doi_huy", "ngoai_pham_vi"}
NOI = {"Hà Nội", "Đà Nẵng", "Sa Pa"}
LICH = {
    ("Hà Nội", "Đà Nẵng"): {"19:30", "21:00"},
    ("Đà Nẵng", "Hà Nội"): {"18:00", "20:30"},
    ("Hà Nội", "Sa Pa"): {"06:00", "22:00"},
    ("Sa Pa", "Hà Nội"): {"13:00", "22:00"},
}
THU = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật"]
HOM_NAY = dt.date(2026, 12, 7)


def missing_dung(r):
    if r["intent"] != "dat_ve":
        return ""
    return ";".join(t for t in ["from", "to", "date", "time", "seats"] if not r[t].strip())


def soat(r):
    loi = []
    if r["intent"] not in INTENT:
        loi.append(f"intent '{r['intent']}' không hợp lệ")
    for t in ("from", "to"):
        if r[t] and r[t] not in NOI:
            loi.append(f"{t} '{r[t]}' không hợp lệ")
    if r["date"]:
        try:
            d = dt.date.fromisoformat(r["date"])
            if d < HOM_NAY:
                loi.append(f"date {r['date']} trước hôm nay")
        except ValueError:
            loi.append(f"date '{r['date']}' sai định dạng")
    if r["time"]:
        if not re.fullmatch(r"\d\d:\d\d", r["time"]):
            loi.append(f"time '{r['time']}' sai định dạng")
        elif (r["from"], r["to"]) not in LICH:
            loi.append(f"time {r['time']} nhưng tuyến '{r['from']}→{r['to']}' không có lịch")
        elif r["time"] not in LICH[(r["from"], r["to"])]:
            loi.append(f"time {r['time']} không có trong lịch {r['from']}→{r['to']}")
    if r["seats"] and not re.fullmatch(r"[1-9]\d*", r["seats"]):
        loi.append(f"seats '{r['seats']}' không phải số nguyên dương")
    if r["seat_type"] not in ("", "duoi", "tren"):
        loi.append(f"seat_type '{r['seat_type']}' không hợp lệ")
    if r["missing"] != missing_dung(r):
        loi.append(f"missing '{r['missing']}' nhưng theo các trường phải là '{missing_dung(r)}'")
    return loi


def main(duong_dan):
    with open(duong_dan, encoding="utf-8-sig", newline="") as f:
        dong = list(csv.reader(f))
    header, du_lieu = dong[0], dong[1:]
    if header != COT_DATASET:
        print(f"✗ header khác chuẩn: {header}")
        return 1
    so_loi = 0
    for so, cot in enumerate(du_lieu, start=2):
        if len(cot) != len(header):
            print(f"✗ dòng {so} ({cot[0] if cot else '?'}): {len(cot)} cột thay vì {len(header)} (dấu phẩy chưa bọc ngoặc kép?)")
            so_loi += 1
            continue
        r = {k: v.strip() for k, v in zip(header, cot)}
        loi = soat(r)
        thu = THU[dt.date.fromisoformat(r["date"]).weekday()] if re.fullmatch(r"\d{4}-\d\d-\d\d", r["date"]) else ""
        nr = " [NEEDS_REVIEW chưa chốt]" if re.search(r"NEEDS_REVIEW(?! → chốt)", r["rationale"]) else ""
        dau = "✗" if loi else "✓"
        print(f"{dau} {r['id']:<4} {r['date'] or '-':<10} {thu:<9} {r['time'] or '-':<5}{nr}  | {r['input'][:70]}")
        for l in loi:
            print(f"      ✗ {l}")
        so_loi += bool(loi)
    print(f"\n{len(du_lieu)} dòng, {so_loi} dòng có lỗi nhất quán với đặc tả")
    return 1 if so_loi else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else DATASET))
