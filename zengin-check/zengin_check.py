#!/usr/bin/env python3
"""全銀形式 振込データ チェッカー（総合振込・給与・賞与）

銀行に出す前の全銀形式ファイル（120バイト固定長、Shift_JIS）を調べ、
レコードの長さ・並び・数字の欄・使えない文字（小さいカナ・小文字・全角・中黒など）・
トレーラの合計件数と合計金額のずれを一覧にします。ファイルはどこにも送りません。

使い方:
    python zengin_check.py furikomi.txt
    python zengin_check.py furikomi.txt --csv > result.csv

標準ライブラリだけで動きます（Python 3.8 以上）。ブラウザ版（docs/zengin-check/check.js）と同じ判定です。
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SYM = {0x20, 0x28, 0x29, 0x2C, 0x2D, 0x2E, 0x2F, 0x5C, 0xA2, 0xA3}
LABEL = {"ng": "直す", "check": "確かめる"}


def load_spec(path: Path = HERE / "spec.json") -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def is_lead(b: int) -> bool:
    return 0x81 <= b <= 0x9F or 0xE0 <= b <= 0xFC


def is_digit(b: int) -> bool:
    return 0x30 <= b <= 0x39


def records(data: bytes) -> list:
    b = data.rstrip(b"\x1a")
    if b"\n" in b or b"\r" in b:
        out = [list(x) for x in re.split(rb"\r\n|\n|\r", b)]
        while out and not out[-1]:
            out.pop()
        return out
    return [list(b[i:i + 120]) for i in range(0, len(b), 120)]


def chars(a: list, S: dict) -> list:
    """同じ欄の同じ種類の問題は1つにまとめる。"""
    res, i, seen = [], 0, set()
    while i < len(a):
        c = a[i]
        if is_lead(c):
            res.append(("char_zenkaku", i, "全角文字（漢字・全角カナ・全角英数）は使えない。半角カナ・半角英数に"))
            i += 2
            continue
        if is_digit(c) or 0x41 <= c <= 0x5A or c in SYM or c == 0xA6 or 0xB1 <= c <= 0xDF:
            pass
        elif 0x61 <= c <= 0x7A:
            res.append(("char_lower", i, "英小文字は使えない。大文字に"))
        elif 0xA7 <= c <= 0xAF:
            k = chr(0xFF61 + c - 0xA1)
            res.append(("char_small", i, f"小さいカナ「{k}」は使えない。「{S['small_kana'][k]}」に"))
        elif c == 0xB0:
            res.append(("char_long", i, "長音「ｰ」は金融機関によって使えない。「-」にするか確かめる"))
        elif c == 0xA5:
            res.append(("char_dot", i, "中黒「･」は使えない。「.」に"))
        else:
            res.append(("char_bad", i, f"使えない記号（0x{c:X}）。使えるのは ( ) . - / , ¥ ｢ ｣ とスペース"))
        i += 1
    out = []
    for x in res:
        if x[0] not in seen:
            seen.add(x[0])
            out.append(x)
    return out


def check(data: bytes, S: dict | None = None) -> dict:
    S = S or load_spec()
    recs, issues = records(data), []

    def add(rec, level, field, code, msg):
        issues.append({"rec": rec, "level": level, "field": field, "code": code, "msg": msg})

    state, cnt, total_sum = "start", 0, 0
    total = {"count": 0, "amount": 0, "groups": 0}
    nexts = {"start": "1", "1": "28", "2": "28", "8": "19", "9": ""}
    for idx, r in enumerate(recs):
        n = idx + 1
        t = chr(r[0]) if r else " "
        if len(r) != 120:
            add(n, "ng", "レコード", "len", f"長さが {len(r)} バイト（120 バイトでないといけない。全角や余分な空白が混ざっていないか）")
        if t not in S["records"]:
            add(n, "ng", "データ区分", "order", "先頭が 1・2・8・9 のどれでもない")
            continue
        if t not in nexts[state]:
            add(n, "ng", "データ区分", "order", "並びが違う（ヘッダー1→データ2…→トレーラ8→エンド9 の順）")
        state = t
        if t == "1":
            cnt, total_sum = 0, 0
            total["groups"] += 1
        if t == "2":
            cnt += 1
            total["count"] += 1
        edi = t == "2" and len(r) > 112 and r[112] == 0x59
        for f in S["records"][t]:
            a = r[f["start"]:f["start"] + f["len"]]
            if len(a) < f["len"]:
                continue
            s = "".join(chr(x) for x in a)
            digits, sp = all(is_digit(x) for x in a), all(x == 0x20 for x in a)
            ty, name = f["type"], f["name"]
            if ty == "KIND":
                if s not in S["kinds"]:
                    add(n, "ng", name, "kind", f"「{s}」は 21（総合）・11（給与）・12（賞与）のどれでもない")
            elif ty == "N":
                if not digits:
                    add(n, "ng", name, "digit", "半角数字だけで、桁を0で埋める")
            elif ty == "N?":
                if not digits and not sp:
                    add(n, "ng", name, "digit", "半角数字か、全部スペースに")
            elif ty == "MMDD":
                m, d = (int(s[:2]), int(s[2:])) if digits else (0, 0)
                if not digits or not (1 <= m <= 12) or not (1 <= d <= 31):
                    add(n, "ng", name, "date", "月日4桁（MMDD）になっていない")
            elif ty == "SHUMOKU":
                if s not in S["shumoku"]:
                    add(n, "ng", name, "shumoku", "1（普通）・2（当座）・4（貯蓄）・9（その他）のどれか")
            elif ty == "SHUMOKU?":
                if s not in S["shumoku"] and not sp:
                    add(n, "ng", name, "shumoku", "1（普通）・2（当座）・4（貯蓄）・9（その他）か、スペース")
            elif ty == "AMOUNT":
                if not digits:
                    add(n, "ng", name, "digit", "半角数字10桁（右詰め・0埋め）")
                elif int(s) == 0:
                    add(n, "ng", name, "amount", "金額が0円")
                else:
                    total_sum += int(s)
                    total["amount"] += int(s)
            elif ty == "CUST":
                if edi:
                    for code, _, msg in chars(a, S):
                        add(n, "check" if code == "char_long" else "ng", name, code, msg)
                elif not digits and not sp:
                    add(n, "ng", name, "digit", "半角数字か、全部スペースに（文字を入れるなら識別表示を Y に）")
            elif ty == "EDI":
                if s not in ("Y", " "):
                    add(n, "ng", name, "edi", "Y かスペース")
            elif ty == "X?":
                if not sp and not re.fullmatch(r"[0-9A-Z]", s):
                    add(n, "ng", name, "digit", "半角英数字1字かスペース")
            elif ty in ("K", "K?"):
                if ty == "K" and sp:
                    add(n, "ng", name, "empty", "空になっている")
                for code, _, msg in chars(a, S):
                    add(n, "check" if code == "char_long" else "ng", name, code, msg)
            elif ty == "S":
                if not sp:
                    add(n, "check", name, "space", "空き欄にスペース以外が入っている（ずれていないか）")
        if t == "8" and len(r) >= 19:
            c = int("".join(chr(x) for x in r[1:7])) if all(is_digit(x) for x in r[1:7]) else -1
            m = int("".join(chr(x) for x in r[7:19])) if all(is_digit(x) for x in r[7:19]) else -1
            if c != cnt:
                add(n, "ng", "合計件数", "total_count", f"合計件数 {c} と、データの件数 {cnt} が合わない")
            if m != total_sum:
                add(n, "ng", "合計金額", "total_amount", f"合計金額 {m} と、データの合計 {total_sum} が合わない")
    if recs and state != "9":
        add(len(recs), "ng", "エンド", "no_end", "最後がエンドレコード（9）で終わっていない")
    return {"records": len(recs), "issues": issues, "total": total}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="全銀形式 振込データ チェッカー")
    ap.add_argument("file", help="全銀形式のファイル（Shift_JIS、120バイト固定長）")
    ap.add_argument("--csv", action="store_true", help="CSVで出す")
    a = ap.parse_args(argv)
    res = check(Path(a.file).read_bytes())
    if a.csv:
        w = csv.writer(sys.stdout)
        w.writerow(["レコード", "判定", "欄", "説明"])
        for x in res["issues"]:
            w.writerow([x["rec"], LABEL[x["level"]], x["field"], x["msg"]])
        return 0
    for x in res["issues"]:
        print(f"{x['rec']}件目 [{LABEL[x['level']]}] {x['field']}: {x['msg']}")
    t = res["total"]
    ng = sum(1 for x in res["issues"] if x["level"] == "ng")
    print(f"\nレコード {res['records']} 件（振込 {t['count']} 件・合計 {t['amount']:,} 円）。直す所 {ng} 個、確かめる所 {len(res['issues']) - ng} 個")
    return 1 if ng else 0


if __name__ == "__main__":
    sys.exit(main())
