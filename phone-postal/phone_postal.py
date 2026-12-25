#!/usr/bin/env python3
"""電話番号・郵便番号 そろえ

1行に1つずつ並んだ電話番号・郵便番号を、全角・ハイフンの種類・括弧・+81 を直して
「03-1234-5678」「123-4567」の形にそろえます。直せない物は「要確認」として理由を出します。
電話番号の区切り方（市外局番の長さ）は libphonenumber の日本のデータ（rules.json）を使います。

使い方:
    python phone_postal.py 名簿の電話番号.txt
    python phone_postal.py 列.txt --mode postal
    python phone_postal.py 列.txt --nosep        # ハイフンなし
    python phone_postal.py 列.txt --csv > result.csv

標準ライブラリだけで動きます（Python 3.8 以上）。ブラウザ版（docs/phone-postal/fix.js）と同じ結果です。
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
LABEL = {"ok": "そのまま", "fixed": "直した", "check": "要確認", "empty": ""}


def load_rules(path: Path = HERE / "rules.json") -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def digits(s: str) -> str:
    return re.sub(r"[^0-9]", "", s)


def phone(d: str, R: dict, sep: str) -> dict:
    if not d.startswith("0"):
        return {"status": "check", "note": "0から始まっていません（市外局番の0が抜けている？）"}
    if len(d) not in (10, 11):
        return {"status": "check", "note": f"桁数が{len(d)}桁です（固定電話・0120は10桁、携帯・050・0800は11桁）"}
    nsn = d[1:]
    for f in R["formats"]:
        m = re.fullmatch("(?:" + f["pattern"] + ")", nsn)
        if not m or not re.match("(?:" + f["leading"] + ")", nsn):
            continue
        return {"status": "ok", "out": sep.join(["0" + m.group(1), m.group(2), m.group(3)])}
    return {"status": "check", "note": "この局番の区切り方が見つかりません（番号を確かめてください）"}


def fix_one(raw: str, mode: str, R: dict, sep: str = "-") -> dict:
    v = raw.strip()
    if not v:
        return {"kind": "", "status": "empty", "out": "", "note": ""}
    n = unicodedata.normalize("NFKC", v)
    if re.search(r"内線|ext|#|[0-9]\s*x\s*[0-9]", n, re.I):
        return {"kind": "phone", "status": "check", "out": v, "note": "内線などが付いているので、そのままにしました"}
    if re.match(r"\+\s*81", n):
        rest = digits(re.sub(r"^\+\s*81", "", n))
        d = rest if rest.startswith("0") else "0" + rest
    else:
        d = digits(n)
    kind = ("postal" if ("〒" in n or len(d) == 7) else "phone") if mode == "auto" else mode
    if kind == "postal":
        r = {"status": "ok", "out": d[:3] + sep + d[3:]} if len(d) == 7 else {"status": "check", "note": f"郵便番号は7桁です（{len(d)}桁）"}
    else:
        r = phone(d, R, sep)
    if r["status"] == "check":
        return {"kind": kind, "status": "check", "out": v, "note": r["note"]}
    return {"kind": kind, "status": "ok" if r["out"] == v else "fixed", "out": r["out"], "note": ""}


def fix_all(text: str, mode: str, R: dict, sep: str = "-") -> list:
    lines = re.sub(r"\r\n?", "\n", text)
    if lines.endswith("\n"):
        lines = lines[:-1]
    return [dict({"line": i, "raw": l}, **fix_one(l, mode, R, sep)) for i, l in enumerate(lines.split("\n"), 1)]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="電話番号・郵便番号 そろえ")
    ap.add_argument("file", help="1行に1つずつ並んだテキスト（Excelの列をコピーした物）")
    ap.add_argument("--mode", choices=["auto", "phone", "postal"], default="auto")
    ap.add_argument("--nosep", action="store_true", help="ハイフンを付けない")
    ap.add_argument("--csv", action="store_true", help="行・元・直した後・判定・理由をCSVで出す")
    a = ap.parse_args(argv)
    rows = fix_all(Path(a.file).read_text(encoding="utf-8-sig"), a.mode, load_rules(), "" if a.nosep else "-")
    if a.csv:
        w = csv.writer(sys.stdout)
        w.writerow(["行", "元", "直した後", "判定", "理由"])
        for r in rows:
            w.writerow([r["line"], r["raw"], r["out"], LABEL[r["status"]], r["note"]])
    else:
        for r in rows:
            print(r["out"])
        chk = [r for r in rows if r["status"] == "check"]
        print(f"直した {sum(r['status'] == 'fixed' for r in rows)} 件・要確認 {len(chk)} 件", file=sys.stderr)
        for r in chk:
            print(f"  {r['line']}行目 {r['raw']}：{r['note']}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
