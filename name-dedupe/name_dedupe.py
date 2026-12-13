#!/usr/bin/env python3
"""名簿・取引先の重複チェッカー（表記ゆれを無視）

「株式会社」「(株)」の有無、全角・半角、空白、ひらがな・カタカナ、「御中」「様」の違いを無視して、
同じ相手らしい行をまとめて一覧にします。取引先マスター・顧客名簿・会員名簿の名寄せの下調べ用です。

使い方:
    python name_dedupe.py 取引先.csv                 # 1行目は見出し。名前の列は自動で選ぶ
    python name_dedupe.py 取引先.csv --col 会社名
    python name_dedupe.py 取引先.csv --csv 重複.csv   # Excelで開けるCSVで保存

標準ライブラリだけで動きます（Python 3.8 以上）。ファイルは外に送りません。
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAME_HINTS = ["取引先", "会社", "社名", "氏名", "名前", "名称", "顧客", "name"]


def load_rules(path: Path = HERE / "rules.json") -> dict:
    r = json.loads(path.read_text(encoding="utf-8"))
    norm = lambda w: unicodedata.normalize("NFKC", w).lower()
    r["corp_n"] = sorted({norm(w) for w in r["corp_words"]}, key=len, reverse=True)
    r["hon_n"] = sorted({norm(w) for w in r["honorifics"]}, key=len, reverse=True)
    r["strip_n"] = set(unicodedata.normalize("NFKC", r["strip_chars"]))
    return r


def to_katakana(s: str) -> str:
    return "".join(chr(ord(c) + 0x60) if "ぁ" <= c <= "ゖ" else c for c in s)


def key_of(name: str, rules: dict) -> str:
    s = unicodedata.normalize("NFKC", name).lower().strip()
    for w in rules["hon_n"]:
        if s.endswith(w):
            s = s[: -len(w)].strip()
    for w in rules["corp_n"]:
        s = s.replace(w, "")
    s = to_katakana(s)
    s = "".join(c for c in s if c not in rules["strip_n"] and not c.isspace())
    return s


def read_rows(text: str) -> list[list[str]]:
    sample = text[:2000]
    delim = "\t" if sample.count("\t") >= sample.count(",") and "\t" in sample else ","
    return [r for r in csv.reader(io.StringIO(text), delimiter=delim) if any(c.strip() for c in r)]


def pick_column(header: list[str], col: str | None) -> int:
    if col is not None:
        if col.isdigit():
            return int(col) - 1
        if col in header:
            return header.index(col)
        raise ValueError(f"列が見つかりません: {col}（見出し: {', '.join(header)}）")
    for i, h in enumerate(header):
        if any(k in h.lower() for k in NAME_HINTS):
            return i
    return 0


def find_dupes(rows: list[list[str]], idx: int, rules: dict, start_line: int = 2):
    groups: dict[str, list[tuple[int, str]]] = {}
    for n, r in enumerate(rows, start=start_line):
        name = r[idx].strip() if idx < len(r) else ""
        k = key_of(name, rules)
        if k:
            groups.setdefault(k, []).append((n, name))
    return [g for g in groups.values() if len(g) > 1]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="名簿・取引先の重複チェッカー")
    ap.add_argument("path", help="CSV / タブ区切りのファイル（- で標準入力）")
    ap.add_argument("--col", help="名前の列（見出し名か、1から数えた列番号）")
    ap.add_argument("--no-header", action="store_true", help="1行目も データとして扱う")
    ap.add_argument("--csv", help="結果をCSVで保存する先（UTF-8 BOM 付き）")
    a = ap.parse_args(argv)
    if a.path == "-":
        text = sys.stdin.read()
    else:
        raw = Path(a.path).read_bytes()
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = raw.decode("cp932", errors="replace")
    rules = load_rules()
    rows = read_rows(text)
    if not rows:
        print("データがありません。", file=sys.stderr)
        return 1
    header = [] if a.no_header else rows[0]
    body = rows if a.no_header else rows[1:]
    try:
        idx = pick_column(header, a.col) if header else (int(a.col) - 1 if a.col else 0)
    except ValueError as e:
        print(e, file=sys.stderr)
        return 1
    dupes = find_dupes(body, idx, rules, start_line=1 if a.no_header else 2)
    if a.csv:
        with open(a.csv, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["グループ", "行", "名前"])
            for g, items in enumerate(dupes, start=1):
                for line, name in items:
                    w.writerow([g, line, name])
        print(f"保存しました: {a.csv}")
    else:
        for g, items in enumerate(dupes, start=1):
            print(f"[{g}] " + " ／ ".join(f"{line}行目 {name}" for line, name in items))
    col_name = header[idx] if header and idx < len(header) else f"{idx + 1}列目"
    print(f"「{col_name}」の {len(body)} 行を調べ、同じ相手らしい組が {len(dupes)} 組ありました。", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
