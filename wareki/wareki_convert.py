#!/usr/bin/env python3
"""和暦⇔西暦 一括変換

「令和6年4月1日」「R6.4.1」「H31/4/30」「2024/4/1」「20240401」などが混ざった列を、
西暦（2024/04/01）・和暦（令和6年4月1日）・略号（R6.4.1）にそろえて書き出します。
存在しない日付（平成31年5月1日・2月30日など）は理由つきで知らせます。

使い方:
    python wareki_convert.py 日付.txt               # 1行に1つ
    python wareki_convert.py 日付.txt --csv 結果.csv
    echo 令和元年5月1日 | python wareki_convert.py -

標準ライブラリだけで動きます（Python 3.8 以上）。
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import re
import sys
import unicodedata
from pathlib import Path

# (名前, 略号, 始まりの日)。明治は改暦後（1873年）からを主に想定し、明治元年=1868年として数える。
ERAS = [
    ("令和", "R", dt.date(2019, 5, 1)),
    ("平成", "H", dt.date(1989, 1, 8)),
    ("昭和", "S", dt.date(1926, 12, 25)),
    ("大正", "T", dt.date(1912, 7, 30)),
    ("明治", "M", dt.date(1868, 1, 25)),
]
BY_KEY = {}
for name, abbr, start in ERAS:
    BY_KEY[name] = BY_KEY[abbr] = BY_KEY[abbr.lower()] = (name, abbr, start)
BY_KEY["㋿"] = BY_KEY["令和"]
for k, v in {"㍻": "平成", "㍼": "昭和", "㍽": "大正", "㍾": "明治"}.items():
    BY_KEY[k] = BY_KEY[v]

RE_WAREKI = re.compile(r"^(令和|平成|昭和|大正|明治|[RHSTMrhstm])\s*(元|\d{1,2})\s*(?:年|[./\-])?\s*(?:(\d{1,2})\s*(?:月|[./\-])?\s*(?:(\d{1,2})\s*日?)?)?$")
RE_SEIREKI = re.compile(r"^(\d{4})\s*(?:年|[./\-])?\s*(?:(\d{1,2})\s*(?:月|[./\-])?\s*(?:(\d{1,2})\s*日?)?)?$")
RE_COMPACT = re.compile(r"^(\d{4})(\d{2})(\d{2})$")


def era_of(d: dt.date):
    for name, abbr, start in ERAS:
        if d >= start:
            return name, abbr, d.year - start.year + 1
    return None


def era_of_year(y: int):
    """年だけの時: その年の12月31日時点の元号（年の途中で変わる年は注意を付ける）。"""
    return era_of(dt.date(y, 12, 31))


def fmt_wareki(name: str, n: int) -> str:
    return f"{name}{'元' if n == 1 else n}年"


def convert(raw: str) -> dict:
    s = unicodedata.normalize("NFKC", raw).strip()
    s = s.translate(str.maketrans("", "", "（）()"))
    s = re.sub(r"[(（](.)[)）]", r"\1", s)
    for k in ("㋿", "㍻", "㍼", "㍽", "㍾"):
        if raw.strip().startswith(k):
            s = BY_KEY[k][0] + raw.strip()[1:]
            s = unicodedata.normalize("NFKC", s)
    out = {"input": raw.strip(), "seireki": "", "wareki": "", "abbr": "", "note": ""}
    if not s:
        return out
    m = RE_WAREKI.match(s)
    if m:
        name, abbr, start = BY_KEY[m.group(1)]
        n = 1 if m.group(2) == "元" else int(m.group(2))
        y = start.year + n - 1
        if m.group(3) and m.group(4):
            return _full(out, y, int(m.group(3)), int(m.group(4)), expect=name)
        if m.group(3):
            mo = int(m.group(3))
            if not 1 <= mo <= 12:
                out["note"] = "月が1〜12ではありません"
                return out
            out["seireki"] = f"{y}/{mo:02d}"
            out["wareki"] = f"{fmt_wareki(name, n)}{mo}月"
            out["abbr"] = f"{abbr}{n}.{mo}"
            return out
        out["seireki"] = f"{y}年"
        out["wareki"] = fmt_wareki(name, n)
        out["abbr"] = f"{abbr}{n}"
        return out
    m = RE_COMPACT.match(s) or RE_SEIREKI.match(s)
    if m:
        y = int(m.group(1))
        if m.group(2) and m.group(3):
            return _full(out, y, int(m.group(2)), int(m.group(3)))
        e = era_of_year(y)
        if not e:
            out["note"] = "明治より前は変換しません"
            return out
        name, abbr, n = e
        out["seireki"] = f"{y}年"
        out["wareki"] = fmt_wareki(name, n)
        out["abbr"] = f"{abbr}{n}"
        start = BY_KEY[name][2]
        if start.year == y and start != dt.date(y, 1, 1):
            prev = era_of(start - dt.timedelta(days=1))
            if prev:
                out["note"] = f"{start.month}月{start.day}日より前は{fmt_wareki(prev[0], prev[2])}です"
        return out
    out["note"] = "日付として読めません"
    return out


def _full(out: dict, y: int, mo: int, d: int, expect: str | None = None) -> dict:
    try:
        date = dt.date(y, mo, d)
    except ValueError:
        out["note"] = "存在しない日付です"
        return out
    e = era_of(date)
    if not e:
        out["note"] = "明治より前は変換しません"
        return out
    name, abbr, n = e
    out["seireki"] = date.strftime("%Y/%m/%d")
    out["wareki"] = f"{fmt_wareki(name, n)}{mo}月{d}日"
    out["abbr"] = f"{abbr}{n}.{mo}.{d}"
    if expect and expect != name:
        out["note"] = f"{expect}にはない日付です（正しくは{out['wareki']}）"
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="和暦⇔西暦 一括変換")
    ap.add_argument("path", help="1行に1つ日付を書いたファイル（- で標準入力）")
    ap.add_argument("--csv", help="結果をCSVで保存（UTF-8 BOM 付き）")
    a = ap.parse_args(argv)
    if a.path == "-":
        text = sys.stdin.read()
    else:
        raw = Path(a.path).read_bytes()
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = raw.decode("cp932", errors="replace")
    rows = [convert(x) for x in text.splitlines()]
    if a.csv:
        with open(a.csv, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=["input", "seireki", "wareki", "abbr", "note"])
            w.writeheader()
            w.writerows(rows)
        print(f"保存しました: {a.csv}")
    else:
        for r in rows:
            print("\t".join([r["input"], r["seireki"], r["wareki"], r["abbr"], r["note"]]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
