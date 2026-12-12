#!/usr/bin/env python3
"""GAS 6分の壁 分割テンプレート

Googleスプレッドシートの行を1行ずつ処理するGASを、6分の上限で止まらないよう
「時間が来たら続きの行を覚えて止まり、数分後に自動で再開する」形で書き出します。
Excel VBA から移した長いループの置き換え用です。

使い方:
    python gas_6min_splitter.py --name updateAll --sheet 明細 --start 2 > code.gs
    python gas_6min_splitter.py --name updateAll --sheet 明細 --limit 4.5 --wait 1 -o code.gs
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def build(name: str, sheet: str, start: int = 2, limit: float = 5, wait: int = 1) -> str:
    if not re.fullmatch(r"[A-Za-z_$][A-Za-z0-9_$]*", name):
        raise ValueError("関数名は英字・数字・_ で、数字以外から始めてください")
    if not 0 < limit < 6:
        raise ValueError("--limit は 6 分未満にしてください（GASの上限は6分）")
    if wait < 1:
        raise ValueError("--wait は 1 分以上にしてください")
    if start < 1:
        raise ValueError("--start は 1 以上にしてください")
    sheet_js = sheet.replace("\\", "\\\\").replace("'", "\\'")
    text = (HERE / "template.gs.txt").read_text(encoding="utf-8")
    return (text.replace("{{NAME}}", name).replace("{{SHEET}}", sheet_js)
            .replace("{{START}}", str(start)).replace("{{LIMIT}}", f"{limit:g}")
            .replace("{{WAIT}}", str(wait)))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="GAS 6分の壁 分割テンプレート")
    ap.add_argument("--name", default="processAll", help="実行する関数名（英字）")
    ap.add_argument("--sheet", default="シート1", help="処理するシート名")
    ap.add_argument("--start", type=int, default=2, help="処理を始める行（見出しの次）")
    ap.add_argument("--limit", type=float, default=5, help="1回で止める分（6未満）")
    ap.add_argument("--wait", type=int, default=1, help="再開までの分（1以上）")
    ap.add_argument("-o", "--out", help="保存先（省略すると画面に出す）")
    a = ap.parse_args(argv)
    try:
        code = build(a.name, a.sheet, a.start, a.limit, a.wait)
    except ValueError as e:
        print(e, file=sys.stderr)
        return 1
    if a.out:
        Path(a.out).write_text(code, encoding="utf-8")
        print(f"保存しました: {a.out}")
    else:
        print(code)
    return 0


if __name__ == "__main__":
    sys.exit(main())
