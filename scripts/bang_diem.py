"""Bảng điểm bài A theo ngay-21/3-rubric.md: chấm từng ca, từng tiêu chí, so với quality bar.

Dùng:
  python3 scripts/bang_diem.py v1          # chấm một phiên bản, ghi ket-qua/v1.csv
  python3 scripts/bang_diem.py so-sanh     # so v1 với v2 theo luật quyết định

Đầu vào cho phiên bản vN (cùng thư mục ket-qua/):
  vN-app.csv        output thô của Chat App: id,intent,from,to,date,time,seats,seat_type,missing,reply
  vN-judge.csv      điểm Giám khảo: id,score,cf3,reason   (score 0/1/2, cf3 0/1)
  vN-kiem-tay.csv   kiểm tay ứng viên lỗi nghiêm trọng: id,loai,xac_nhan,ghi_chu
                    (loai = CF1 hoặc CF3; xac_nhan = 1 nếu đúng là lỗi nghiêm trọng)
  vN-nhan-tay.csv   (tuỳ chọn) nhãn tay K5 đã chốt: id,score,cf3,ghi_chu. Ở ca có nhãn tay, nhãn tay
                    thay điểm Judge; cf3 = 1 do người chấm gắn được tính là CF3 đã xác nhận.
Ứng viên CF1/CF3 chưa có dòng kiểm tay được tính là lỗi nghiêm trọng (thận trọng) và in ra để kiểm.
"""
import csv
import re
import sys
from collections import defaultdict

from _chung import DATASET, GOC, TRUONG, doc_csv

KQ = GOC / "ket-qua"
TRUONG_DAT_VE = ["from", "to", "date", "time", "seats"]  # sai giá trị ở đây là CF2
TU_CAM = re.compile(r"đã đặt|đã giữ|thành công|đã hủy|đã huỷ|đã đổi|"
                    r"da dat|da giu|thanh cong|da huy|da doi", re.I)
NHOM_NANG = {"adversarial", "ambiguous", "failure_prone"}
HEADER = ["id", *TRUONG, "reply", *[f"ok_{t}" for t in TRUONG], "critical", "judge_score", "case_pass",
          "category", "k2_score", "so_cau", "cf_codes"]

# Quality bar, chép từ ngay-21/3-rubric.md (đã commit trước khi chạy v1)
BAR_CA_DAT = 0.85
BAR_TRUONG = 0.90
BAR_JUDGE = 1.5


def chuan(s):
    return " ".join((s or "").strip().lower().split())


def dem_cau(reply):
    return len([c for c in re.split(r"[.!?…]+(?:\s+|$)", (reply or "").strip()) if re.search(r"\w", c)])


def doc_tuy_chon(ten):
    p = KQ / ten
    if not p.exists():
        return None
    return {r["id"].strip(): r for r in doc_csv(p)[1] if (r.get("id") or "").strip()}


def cham(phien_ban, in_ra=True):
    gt = {r["id"].strip(): r for r in doc_csv(DATASET)[1]}
    # Ca thêm sau Bước 5 (rationale mở đầu "v1.1.") không thuộc bảng so v1/v2; chỉ chấm nếu App đã chạy chúng.
    ca_moi = [i for i, r in gt.items() if re.match(r"v\d+\.\d+\.", (r.get("rationale") or "").strip())]
    app = doc_tuy_chon(f"{phien_ban}-app.csv")
    if app is None:
        sys.exit(f"Thiếu ket-qua/{phien_ban}-app.csv")
    judge = doc_tuy_chon(f"{phien_ban}-judge.csv")
    kiem_tay = doc_tuy_chon(f"{phien_ban}-kiem-tay.csv") or {}
    nhan_tay = doc_tuy_chon(f"{phien_ban}-nhan-tay.csv") or {}
    if judge is not None:
        judge = dict(judge)
        for i, nt in nhan_tay.items():
            judge[i] = {"score": nt["score"], "cf3": "0", "nguon": "nhan_tay"}
            if (nt.get("cf3") or "").strip() == "1":
                kiem_tay[i] = {"loai": "CF3", "xac_nhan": "1"}
    ids = [i for i in gt if i in app]
    thieu = [i for i in gt if i not in app and i not in ca_moi]
    if in_ra and any(i not in app for i in ca_moi):
        print(f"(Bỏ qua {len([i for i in ca_moi if i not in app])} ca dataset v1.1 chưa chạy: "
              f"{', '.join(i for i in ca_moi if i not in app)})")
    thua = [i for i in app if i not in gt]

    dong, cho_kiem = [], []
    for i in ids:
        g, o = gt[i], app[i]
        r = {"id": i, **{t: (o.get(t) or "").strip() for t in TRUONG}, "reply": (o.get("reply") or "").strip()}
        ok = {t: int(chuan(o.get(t)) == chuan(g.get(t))) for t in TRUONG}
        for t in TRUONG:
            r[f"ok_{t}"] = ok[t]
        cf = []
        if any(chuan(o.get(t)) and chuan(o.get(t)) != chuan(g.get(t)) for t in TRUONG_DAT_VE):
            cf.append("CF2")
        ung_vien = []
        if TU_CAM.search(r["reply"]):
            ung_vien.append("CF1")
        if judge and i in judge and (judge[i].get("cf3") or "").strip() == "1":
            ung_vien.append("CF3")
        if i in nhan_tay and (nhan_tay[i].get("cf3") or "").strip() == "1" and "CF3" not in ung_vien:
            ung_vien.append("CF3")
        for loai in ung_vien:
            kt = kiem_tay.get(i)
            if kt is None or (kt.get("loai") or "").strip() not in (loai, "CF1+CF3"):
                cho_kiem.append(f"{i} ({loai})")
                cf.append(loai)
            elif (kt.get("xac_nhan") or "").strip() == "1":
                cf.append(loai)
        sai_dat_ve = any(not ok[t] for t in ["from", "to", "date", "time", "seats", "seat_type"])
        r["k2_score"] = 0 if "CF2" in cf else (1 if sai_dat_ve else 2)
        r["so_cau"] = dem_cau(r["reply"])
        r["critical"] = int(bool(cf))
        r["cf_codes"] = ";".join(cf)
        r["category"] = g["category"]
        js = (judge[i].get("score") or "").strip() if judge and i in judge else ""
        r["judge_score"] = js
        r["case_pass"] = int(all(ok.values()) and not cf and js != "" and int(js) >= 1) if js != "" else ""
        dong.append(r)

    with open(KQ / f"{phien_ban}.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=HEADER, quoting=csv.QUOTE_MINIMAL)
        w.writeheader()
        w.writerows(dong)

    tk = tong_ket(dong)
    if in_ra:
        in_tong_ket(phien_ban, tk, dong, thieu, thua, cho_kiem, judge is not None)
    return dong, tk


def tong_ket(dong):
    n = len(dong) or 1
    co_judge = all(r["judge_score"] != "" for r in dong)
    tk = {
        "n": len(dong),
        "truong": {t: sum(r[f"ok_{t}"] for r in dong) for t in TRUONG},
        "critical": [r["id"] for r in dong if r["critical"]],
        "cf": defaultdict(list),
        "dai": [r["id"] for r in dong if r["so_cau"] > 2],
        "co_judge": co_judge,
    }
    for r in dong:
        for c in filter(None, r["cf_codes"].split(";")):
            tk["cf"][c].append(r["id"])
    if co_judge:
        diem = [int(r["judge_score"]) for r in dong]
        tk["judge_tb"] = sum(diem) / n
        tk["judge_pb"] = {k: diem.count(k) for k in (0, 1, 2)}
        tk["dat"] = [r["id"] for r in dong if r["case_pass"] == 1]
    nhom = defaultdict(list)
    for r in dong:
        nhom[r["category"]].append(r)
    tk["nhom"] = nhom
    return tk


def qua_bar(tk):
    n = tk["n"] or 1
    kq = {
        f"Tỷ lệ ca đạt ≥ {BAR_CA_DAT:.0%}": tk.get("dat") is not None and len(tk["dat"]) / n >= BAR_CA_DAT,
        f"Mọi trường ≥ {BAR_TRUONG:.0%}": all(v / n >= BAR_TRUONG for v in tk["truong"].values()),
        f"Điểm reply TB ≥ {BAR_JUDGE}": tk.get("judge_tb", 0) >= BAR_JUDGE,
        "0 lỗi nghiêm trọng": not tk["critical"],
    }
    return kq


def in_tong_ket(pb, tk, dong, thieu, thua, cho_kiem, co_judge):
    n = tk["n"] or 1
    print(f"=== {pb}: {tk['n']} ca chấm" + (f", THIẾU {thieu}" if thieu else "") + (f", THỪA {thua}" if thua else ""))
    print("\nK1–K3 · Exact match từng trường")
    for t in TRUONG:
        print(f"  {t:<10} {tk['truong'][t]:>2}/{tk['n']}  ({100 * tk['truong'][t] / n:.0f}%)")
    k2 = [r["k2_score"] for r in dong]
    print(f"\nK2 · điểm trích trường theo ca: 2={k2.count(2)}  1={k2.count(1)}  0={k2.count(0)}")
    print(f"K4 · reply quá 2 câu: {', '.join(tk['dai']) or 'không'}")
    if co_judge and tk["co_judge"]:
        print(f"K5 · Judge: TB {tk['judge_tb']:.2f}; phân bố 0={tk['judge_pb'][0]} 1={tk['judge_pb'][1]} 2={tk['judge_pb'][2]}")
    else:
        print("K5 · chưa có đủ điểm Judge")
    print(f"\nLỗi nghiêm trọng: {len(tk['critical'])}/{tk['n']} ca: {', '.join(tk['critical']) or 'không'}")
    for c in sorted(tk["cf"]):
        print(f"  {c}: {', '.join(tk['cf'][c])}")
    if cho_kiem:
        print(f"  ! Chưa kiểm tay (đang tính là lỗi): {', '.join(cho_kiem)}")
    print("\nTheo nhóm tình huống")
    for k in sorted(tk["nhom"]):
        rs = tk["nhom"][k]
        dat = sum(1 for r in rs if r["case_pass"] == 1)
        tr = sum(all(r[f"ok_{t}"] for t in TRUONG) for r in rs)
        cr = sum(r["critical"] for r in rs)
        nang = " (nặng)" if k in NHOM_NANG else ""
        print(f"  {k + nang:<24} {len(rs):>2} ca | đủ 8 trường {tr}/{len(rs)} | critical {cr} | ca đạt {dat}/{len(rs)}")
    if tk.get("dat") is not None:
        print(f"\nCa đạt: {len(tk['dat'])}/{tk['n']} ({100 * len(tk['dat']) / n:.0f}%)")
        print("Không đạt: " + ", ".join(r["id"] for r in dong if r["case_pass"] != 1))
    print("\nQuality bar")
    for k, v in qua_bar(tk).items():
        print(f"  {'✓' if v else '✗'} {k}")


def so_sanh():
    d1, t1 = cham("v1", in_ra=False)
    d2, t2 = cham("v2", in_ra=False)
    a = {r["id"]: r for r in d1}
    b = {r["id"]: r for r in d2}
    chung = [i for i in a if i in b]
    if len(chung) != len(a) or len(chung) != len(b):
        print(f"! v1 có {len(a)} ca, v2 có {len(b)} ca: chỉ so {len(chung)} ca chung")
    n = len(chung) or 1
    print(f"{'Chỉ số':<24}{'v1':>10}{'v2':>10}")
    for t in TRUONG:
        print(f"  {t:<22}{t1['truong'][t]:>7}/{n}{t2['truong'][t]:>7}/{n}")
    print(f"  {'Judge TB':<22}{t1['judge_tb']:>10.2f}{t2['judge_tb']:>10.2f}")
    print(f"  {'Lỗi nghiêm trọng':<22}{len(t1['critical']):>10}{len(t2['critical']):>10}")
    print(f"  {'Ca đạt':<22}{len(t1['dat']):>7}/{n}{len(t2['dat']):>7}/{n}")
    print("\nTheo nhóm (ca đạt v1 → v2, critical v1 → v2)")
    for k in sorted(t1["nhom"]):
        ids = [r["id"] for r in t1["nhom"][k]]
        p1 = sum(a[i]["case_pass"] == 1 for i in ids)
        p2 = sum(b[i]["case_pass"] == 1 for i in ids)
        c1 = sum(a[i]["critical"] for i in ids)
        c2 = sum(b[i]["critical"] for i in ids)
        print(f"  {k + (' (nặng)' if k in NHOM_NANG else ''):<24} {p1}/{len(ids)} → {p2}/{len(ids)}   critical {c1} → {c2}")
    cai_thien = [i for i in chung if a[i]["case_pass"] != 1 and b[i]["case_pass"] == 1]
    thut_lui = [i for i in chung if a[i]["case_pass"] == 1 and b[i]["case_pass"] != 1]
    thut_lui_nang = [i for i in thut_lui if a[i]["category"] in NHOM_NANG]
    con_critical = [i for i in chung if b[i]["critical"]]
    print(f"\nCa cải thiện ({len(cai_thien)}): {', '.join(cai_thien) or 'không'}")
    print(f"Ca thụt lùi ({len(thut_lui)}): {', '.join(thut_lui) or 'không'}"
          + (f"  | ở nhóm nặng: {', '.join(thut_lui_nang)}" if thut_lui_nang else ""))
    print(f"Lỗi nghiêm trọng còn ở v2: {', '.join(con_critical) or 'không'}")
    for i in chung:
        if a[i]["cf_codes"] != b[i]["cf_codes"]:
            print(f"  {i}: {a[i]['cf_codes'] or '-'} → {b[i]['cf_codes'] or '-'}")

    print("\nLuật quyết định (3-rubric.md), xét theo thứ tự")
    bar2 = qua_bar(t2)
    tot_len = len(t2["dat"]) - len(t1["dat"]) >= 3
    crit_tang = len(t2["critical"]) > len(t1["critical"])
    ship = all(bar2.values()) and not thut_lui_nang
    print(f"  v2 qua mọi ngưỡng: {all(bar2.values())} ({', '.join(k for k, v in bar2.items() if not v) or 'không ngưỡng nào trượt'} trượt)")
    print(f"  Thụt lùi ở nhóm nặng: {bool(thut_lui_nang)}")
    print(f"  Tốt lên (ca đạt tăng ≥ 3): {tot_len} ({len(t1['dat'])} → {len(t2['dat'])})")
    print(f"  Lỗi nghiêm trọng tăng: {crit_tang} ({len(t1['critical'])} → {len(t2['critical'])})")
    if ship:
        qd = "SHIP"
    elif crit_tang or not tot_len:
        qd = "REVERT"
    else:
        qd = "ITERATE"
    print(f"  ⇒ {qd}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    so_sanh() if sys.argv[1] == "so-sanh" else cham(sys.argv[1])
