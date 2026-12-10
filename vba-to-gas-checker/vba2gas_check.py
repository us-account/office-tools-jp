#!/usr/bin/env python3
"""VBA→GAS 移行チェッカー

Excelマクロ（VBAのエクスポートファイル .bas / .cls / .frm）を読み、
Googleスプレッドシート（GAS）に移すときに
「移せない」「手間がかかる」「そのまま書き換えやすい」箇所を行番号つきで一覧にします。

使い方:
    python vba2gas_check.py Module1.bas Sheet1.cls
    python vba2gas_check.py ./exported_modules/      # フォルダーごと
    python vba2gas_check.py ./exported_modules/ --md report.md

標準ライブラリだけで動きます（Python 3.8 以上）。コードは外に送られません。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXTS = {".bas", ".cls", ".frm", ".vba", ".txt"}
LEVEL_ORDER = ["ng", "hard", "easy"]
LEVEL_MARK = {"ng": "✕", "hard": "△", "easy": "○"}


def load_rules(path: Path = HERE / "rules.json"):
    data = json.loads(path.read_text(encoding="utf-8"))
    for r in data["rules"]:
        r["re"] = re.compile(r["pattern"], re.IGNORECASE | re.MULTILINE)
    return data


def read_text(path: Path) -> str:
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "cp932"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def strip_comment(line: str) -> str:
    """' 以降（文字列の外）と Rem 行を消す。"""
    if re.match(r"^\s*Rem\b", line, re.IGNORECASE):
        return ""
    in_str = False
    for i, ch in enumerate(line):
        if ch == '"':
            in_str = not in_str
        elif ch == "'" and not in_str:
            return line[:i]
    return line


def check_text(text: str, rules: dict):
    """1ファイル分の検出結果 {rule_id: [行番号, ...]} を返す。"""
    hits: dict[str, list[int]] = {}
    for no, line in enumerate(text.splitlines(), start=1):
        code = strip_comment(line)
        if not code.strip():
            continue
        for r in rules["rules"]:
            if r["re"].search(code):
                hits.setdefault(r["id"], []).append(no)
    # 少数なら問題にならない物（min_count）を落とす
    for r in rules["rules"]:
        if r["id"] in hits and len(hits[r["id"]]) < r.get("min_count", 1):
            del hits[r["id"]]
    return hits


def collect_files(paths: list[str]) -> list[Path]:
    files: list[Path] = []
    for p in map(Path, paths):
        if p.is_dir():
            files += sorted(f for f in p.rglob("*") if f.suffix.lower() in EXTS)
        elif p.exists():
            files.append(p)
        else:
            print(f"見つかりません: {p}", file=sys.stderr)
    return files


def verdict(counts: dict[str, int]) -> str:
    if counts["ng"]:
        return "移せない箇所があります。移す前に、その部分の業務のやり方を見直すかを先に決めてください。"
    if counts["hard"] >= 3:
        return "移せますが手間のかかる箇所が多めです。書き換えの時間を多めに見てください。"
    if counts["hard"]:
        return "移せます。手間のかかる箇所だけ先に書き換え方を決めておくと進めやすいです。"
    return "そのまま書き換えやすいマクロです。"


def build_report(results: dict[str, dict], rules: dict) -> str:
    by_id = {r["id"]: r for r in rules["rules"]}
    book = rules["book"]
    out = ["# VBA→GAS 移行チェックの結果", ""]
    total = {k: 0 for k in LEVEL_ORDER}
    for hits in results.values():
        for rid in hits:
            total[by_id[rid]["level"]] += 1
    out += [
        f"- 調べたファイル: {len(results)} 本",
        f"- ✕ {rules['levels']['ng']}: {total['ng']} 種類",
        f"- △ {rules['levels']['hard']}: {total['hard']} 種類",
        f"- ○ {rules['levels']['easy']}: {total['easy']} 種類",
        "",
        f"**判定**: {verdict(total)}",
        "",
    ]
    for name, hits in results.items():
        out.append(f"## {name}")
        if not hits:
            out += ["", "気になる書き方は見つかりませんでした。", ""]
            continue
        out.append("")
        out.append("| 判定 | 内容 | 行 | GASでの書き換え方 |")
        out.append("|---|---|---|---|")
        for level in LEVEL_ORDER:
            for rid, lines in hits.items():
                r = by_id[rid]
                if r["level"] != level:
                    continue
                shown = ", ".join(map(str, lines[:8])) + (" …" if len(lines) > 8 else "")
                out.append(f"| {LEVEL_MARK[level]} | {r['title']} | {shown} | {r['hint']} |")
        out.append("")
    out += [
        "---",
        "この結果は書き方の目安です。実際に動くかは、書き換えたあとに試して確かめてください。",
        f"書き換えの対応表・6分の壁の分け方・つまずき20例は本にまとめています: {book}",
        "",
    ]
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="VBA→GAS 移行チェッカー")
    ap.add_argument("paths", nargs="+", help=".bas / .cls / .frm ファイル、またはフォルダー")
    ap.add_argument("--md", help="結果をMarkdownで保存する先")
    ap.add_argument("--json", action="store_true", help="結果をJSONで出す")
    args = ap.parse_args(argv)

    rules = load_rules()
    files = collect_files(args.paths)
    if not files:
        print("調べるファイルがありません。VBAエディターで「ファイルのエクスポート」をしたファイルを指定してください。", file=sys.stderr)
        return 1
    results = {str(f): check_text(read_text(f), rules) for f in files}

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
        return 0
    report = build_report(results, rules)
    if args.md:
        Path(args.md).write_text(report, encoding="utf-8")
        print(f"保存しました: {args.md}")
    else:
        print(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
