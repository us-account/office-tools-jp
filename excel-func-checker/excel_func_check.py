#!/usr/bin/env python3
"""Excel関数 → スプレッドシート 互換チェッカー

Excelの数式を貼る（またはファイルで渡す）と、Googleスプレッドシートに無い関数・引数が違う関数・
ほかのブックへの参照などを、行ごとに一覧にします。関数の一覧は Google の公式一覧（rules.json の source）。

使い方:
    python excel_func_check.py formulas.txt
    python excel_func_check.py formulas.txt --csv > result.csv

標準ライブラリだけで動きます（Python 3.8 以上）。ブラウザ版（docs/excel-func-checker/check.js）と同じ判定です。
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LABEL = {"ng": "スプレッドシートに無い", "diff": "引数が違う", "check": "要確認", "unknown": "一覧に無い名前"}
FUNC = re.compile(r"(?:_xlfn\.|_xlws\.)?([A-Za-z][A-Za-z0-9._]*)\s*\(")


def load_rules(path: Path = HERE / "rules.json") -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def strip(f: str) -> str:
    return re.sub(r'"(?:[^"]|"")*"', '""', f)


def cells(text: str):
    for i, line in enumerate(text.splitlines(), 1):
        fs = [p.strip() for p in line.split("\t") if p.strip().startswith("=")]
        if fs:
            for f in fs:
                yield i, f
        elif "(" in line:
            yield i, line.strip()


def _args_text(s: str, start: int) -> str:
    d, i = 1, start
    while i < len(s) and d > 0:
        if s[i] == "(":
            d += 1
        elif s[i] == ")":
            d -= 1
        i += 1
    return s[start:i - 1]


def _arg_count(s: str, start: int) -> int:
    t = _args_text(s, start)
    d, n = 0, (1 if t.strip() else 0)
    for c in t:
        if c in "({":
            d += 1
        elif c in ")}":
            d -= 1
        elif c == "," and d == 0:
            n += 1
    return n


def check_formula(f: str, R: dict) -> list:
    S, s, hits, seen = set(R["sheets"]), strip(f), [], set()
    for m in FUNC.finditer(s):
        if m.start() > 0 and re.match(r"[A-Za-z0-9_.$]", s[m.start() - 1]):
            continue
        name = m.group(1).upper()
        if name in seen:
            continue
        seen.add(name)
        n = R["notes"].get(name)
        if n:
            if name == "REGEXEXTRACT" and _arg_count(s, m.end()) <= 2:
                continue
            if name == "SORT" and "-1" not in _args_text(s, m.end()):
                continue
            hits.append({"level": n["level"], "name": name, "msg": n["msg"], "alt": n["alt"]})
        elif name not in S:
            hits.append({"level": "unknown", "name": name, "msg": "スプレッドシートの関数一覧に無い名前。打ち間違い・LET/LAMBDAで付けた名前・アドインの関数でないか確かめる", "alt": ""})
    for x in R["syntax"]:
        base = f if x["id"] == "extbook" else s
        if re.search(x["re"], base):
            hits.append({"level": x["level"], "name": x["id"], "msg": x["msg"], "alt": ""})
    return hits


def check(text: str, R: dict | None = None) -> list:
    R = R or load_rules()
    return [{"line": i, "formula": f, "hits": check_formula(f, R)} for i, f in cells(text)]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Excel関数 → スプレッドシート 互換チェッカー")
    ap.add_argument("file", help="数式を1行に1つ書いたファイル（Excelからコピーしたタブ区切りも可）")
    ap.add_argument("--csv", action="store_true", help="CSVで出す")
    a = ap.parse_args(argv)
    text = Path(a.file).read_text(encoding="utf-8-sig")
    rows = check(text)
    if a.csv:
        w = csv.writer(sys.stdout)
        w.writerow(["行", "数式", "判定", "関数・書き方", "説明"])
        for r in rows:
            for h in r["hits"] or [{"level": "ok", "name": "", "msg": ""}]:
                w.writerow([r["line"], r["formula"], LABEL.get(h["level"], "そのまま使える"), h["name"], h["msg"]])
        return 0
    bad = 0
    for r in rows:
        if not r["hits"]:
            continue
        bad += 1
        print(f"{r['line']}行目: {r['formula']}")
        for h in r["hits"]:
            print(f"  [{LABEL[h['level']]}] {h['name']}: {h['msg']}")
    print(f"\n数式 {len(rows)} 個のうち、直す・確かめる物 {bad} 個")
    return 0


if __name__ == "__main__":
    sys.exit(main())
