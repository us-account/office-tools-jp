#!/usr/bin/env python3
"""インボイス登録番号 一括チェッカー

取引先一覧（CSV やテキスト）に書かれた適格請求書発行事業者の登録番号（T＋13桁）について、
- 形がそろっているか（T・13桁・全角や「-」の混じり）
- 法人番号の検査用数字（先頭1桁）と合っているか
- 同じ番号が2回以上出ていないか
を1行ずつ確かめ、書き直した番号を添えて一覧にします。

番号が実際に登録されているか（取り消し・失効を含む）は、国税庁の
「適格請求書発行事業者公表サイト」 https://www.invoice-kohyo.nta.go.jp/ で確かめてください。
このツールはネットに接続しません。

使い方:
    python invoice_no_check.py 取引先.csv          # 各行から T＋13桁らしき所を探す
    python invoice_no_check.py 取引先.csv --csv 結果.csv
    echo T8700110005901 | python invoice_no_check.py -
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
import unicodedata
from pathlib import Path

# T の付いた物は桁数違いも拾う（8〜15桁）。T の無い物は13桁ちょうどだけ（電話番号などを拾わないため）。
CANDIDATE = re.compile(r"[TtＴｔ][\s\-‐－ー―]*(?:[0-9０-９][\s\-‐－ー―]*){8,15}|(?<![0-9０-９])(?:[0-9０-９][\s\-‐－ー―]*){13}(?![0-9０-９])")


def check_digit(base12: str) -> int:
    """法人番号の検査用数字（国税庁「法人番号の構成」）。base12 は先頭を除いた12桁。"""
    digits = [int(c) for c in reversed(base12)]  # 右端から n=1,2,3…
    odd = sum(digits[0::2])
    even = sum(digits[1::2])
    return 9 - ((odd + even * 2) % 9)


def normalize(raw: str) -> str:
    s = unicodedata.normalize("NFKC", raw)
    s = re.sub(r"[\s\-‐－ー―]", "", s)
    return s.upper()


def judge(raw: str) -> dict:
    n = normalize(raw)
    res = {"input": raw.strip(), "number": n, "status": "", "note": ""}
    if not re.fullmatch(r"T?\d{13}", n):
        res["status"] = "NG"
        digits = re.sub(r"\D", "", n)
        res["note"] = f"数字が{len(digits)}桁です（Tの後ろは13桁）" if digits else "番号が見つかりません"
        return res
    fixed = n if n.startswith("T") else "T" + n
    res["number"] = fixed
    body = fixed[1:]
    notes = []
    if not n.startswith("T"):
        notes.append("先頭のTが抜けています")
    if raw.strip() != fixed and n.startswith("T"):
        notes.append("全角・空白・ハイフンをそろえました")
    if int(body[0]) != check_digit(body[1:]):
        res["status"] = "要確認"
        notes.append("法人番号の検査用数字と合いません（打ち間違い、または個人事業者の番号の可能性）。公表サイトで確かめてください")
    else:
        res["status"] = "OK" if not notes else "直せば OK"
    res["note"] = "。".join(notes)
    return res


def find_numbers(text: str) -> list[str]:
    out = []
    for line in text.splitlines():
        for m in CANDIDATE.finditer(line):
            out.append(m.group(0))
    return out


def run(text: str) -> list[dict]:
    found = find_numbers(text)
    rows = [judge(x) for x in found]
    seen: dict[str, int] = {}
    for i, r in enumerate(rows, start=1):
        if r["status"] != "NG":
            if r["number"] in seen:
                r["note"] = (r["note"] + "。" if r["note"] else "") + f"{seen[r['number']]}件目と同じ番号です"
            else:
                seen[r["number"]] = i
    return rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="インボイス登録番号 一括チェッカー")
    ap.add_argument("path", help="CSV・テキストファイル（- で標準入力）")
    ap.add_argument("--csv", help="結果をCSVで保存する先（Excelで開けるよう UTF-8 BOM 付き）")
    args = ap.parse_args(argv)
    if args.path == "-":
        text = sys.stdin.read()
    else:
        raw = Path(args.path).read_bytes()
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = raw.decode("cp932", errors="replace")
    rows = run(text)
    if not rows:
        print("T＋13桁の番号が見つかりませんでした。", file=sys.stderr)
        return 1
    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=["input", "number", "status", "note"])
            w.writeheader()
            w.writerows(rows)
        print(f"保存しました: {args.csv}")
    else:
        for i, r in enumerate(rows, start=1):
            print(f"{i}\t{r['status']}\t{r['number']}\t{r['note']}")
    counts = {k: sum(r["status"] == k for r in rows) for k in ["OK", "直せば OK", "要確認", "NG"]}
    print("合計 {} 件: ".format(len(rows)) + " / ".join(f"{k} {v}" for k, v in counts.items()), file=sys.stderr)
    print("登録が有効かは https://www.invoice-kohyo.nta.go.jp/ で確かめてください。", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
