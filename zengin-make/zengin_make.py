#!/usr/bin/env python3
"""Excelの一覧 → 全銀形式 振込ファイル 作成（総合振込・給与・賞与）

Excelの一覧（タブ区切りかCSV）から、銀行に出す全銀形式（120バイト固定長・Shift_JIS）の
ファイルを作ります。受取人名のひらがな・全角カナ・小さいカナ・小文字は、全銀で使える半角に直します。

一覧の列: 銀行番号, 支店番号, 預金種目（普通/当座/貯蓄 か 1/2/4）, 口座番号, 受取人名（カナ）, 金額, [銀行名], [支店名]

使い方:
    python zengin_make.py list.csv --code 0000012345 --name "ユーエス．ツール" --date 1225 -o furikomi.txt

標準ライブラリだけで動きます（Python 3.8 以上）。ブラウザ版（docs/zengin-make/make.js）と同じ結果です。
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import sys
from pathlib import Path

F = "アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲンァィゥェォャュョッヮヰヱ"
H = "ｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉﾊﾋﾌﾍﾎﾏﾐﾑﾒﾓﾔﾕﾖﾗﾘﾙﾚﾛﾜｦﾝｱｲｳｴｵﾔﾕﾖﾂﾜｲｴ"
DK, DKB = "ガギグゲゴザジズゼゾダヂヅデドバビブベボ", "カキクケコサシスセソタチツテトハヒフヘホ"
HK, HKB = "パピプペポ", "ハヒフヘホ"
HSMALL, HBIG = "ｧｨｩｪｫｬｭｮｯ", "ｱｲｳｴｵﾔﾕﾖﾂ"
SYM = {"（": "(", "）": ")", "(": "(", ")": ")", "．": ".", ".": ".", "・": ".", "･": ".", "，": ",", ",": ",", "、": ",",
       "－": "-", "-": "-", "ー": "-", "ｰ": "-", "‐": "-", "―": "-", "／": "/", "/": "/", "「": "｢", "」": "｣", "｢": "｢",
       "｣": "｣", "￥": "\\", "¥": "\\", "　": " ", " ": " "}
SHU = {"1": "1", "普通": "1", "2": "2", "当座": "2", "4": "4", "貯蓄": "4", "9": "9", "その他": "9"}


def kana(s: str) -> dict:
    out, bad = "", []
    for ch in str(s):
        c = ord(ch)
        if 0x3041 <= c <= 0x3096:
            c += 0x60
            ch = chr(c)
        if 0xFF01 <= c <= 0xFF5E and ch not in SYM:
            c -= 0xFEE0
            ch = chr(c)
        if re.fullmatch(r"[0-9A-Z]", ch):
            out += ch
        elif re.fullmatch(r"[a-z]", ch):
            out += ch.upper()
        elif ch in SYM:
            out += SYM[ch]
        elif ch in F:
            out += H[F.index(ch)]
        elif ch in DK:
            out += H[F.index(DKB[DK.index(ch)])] + "ﾞ"
        elif ch in HK:
            out += H[F.index(HKB[HK.index(ch)])] + "ﾟ"
        elif ch == "ヴ":
            out += "ｳﾞ"
        elif ch in HSMALL:
            out += HBIG[HSMALL.index(ch)]
        elif 0xFF66 <= c <= 0xFF9F:
            out += ch
        else:
            bad.append(ch)
    return {"text": out, "bad": bad}


def digits(s) -> str:
    s = re.sub(r"[０-９]", lambda m: chr(ord(m.group()) - 0xFEE0), str(s))
    return re.sub(r"[,，¥￥円\s]", "", s)


def pad_r(s: str, n: int) -> str:
    return (s + " " * n)[:n]


def make(conf: dict, table: str) -> dict:
    errs, recs = [], []

    def err(row, msg):
        errs.append({"row": row, "msg": msg})

    kind = conf.get("kind") or "21"
    nm = kana(conf.get("name") or "")
    code = digits(conf.get("code") or "")
    if not re.fullmatch(r"\d{1,10}", code):
        err(0, "依頼人コードは数字10桁まで（銀行から指定された番号）")
    if not nm["text"].strip():
        err(0, "依頼人名（カナ）を入れてください")
    if nm["bad"]:
        err(0, "依頼人名に使えない文字: " + "".join(nm["bad"]))
    if len(nm["text"]) > 40:
        err(0, "依頼人名が40文字を超えています")
    md = digits(conf.get("date") or "")
    if not re.fullmatch(r"(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])", md):
        err(0, "振込指定日は月日4桁（例: 1225）")
    fb, fs, fa = digits(conf.get("bank") or ""), digits(conf.get("branch") or ""), digits(conf.get("account") or "")
    ft = SHU.get(str(conf.get("shumoku") or "").strip(), " ")
    if fb and not re.fullmatch(r"\d{1,4}", fb):
        err(0, "仕向の銀行番号は数字4桁")
    if fs and not re.fullmatch(r"\d{1,3}", fs):
        err(0, "仕向の支店番号は数字3桁")
    if fa and not re.fullmatch(r"\d{1,7}", fa):
        err(0, "依頼人の口座番号は数字7桁まで")
    recs.append("1" + kind + "0" + code.zfill(10) + pad_r(nm["text"], 40) + md + (fb.zfill(4) if fb else "    ") + pad_r("", 15)
                + (fs.zfill(3) if fs else "   ") + pad_r("", 15) + ft + (fa.zfill(7) if fa else "       ") + pad_r("", 17))
    cnt = total = 0
    for i, line in enumerate(re.split(r"\r?\n", str(table or ""))):
        if not line.strip():
            continue
        c = [x.strip() for x in line.split("\t")] + [""] * 8
        row = i + 1
        amt = digits(c[5])
        if i == 0 and not re.fullmatch(r"\d+", amt):
            continue
        b, br, sh, ac, n = digits(c[0]), digits(c[1]), SHU.get(c[2]), digits(c[3]), kana(c[4])
        bn, brn = kana(c[6]), kana(c[7])
        before = len(errs)
        if not re.fullmatch(r"\d{1,4}", b):
            err(row, "銀行番号は数字4桁")
        if not re.fullmatch(r"\d{1,3}", br):
            err(row, "支店番号は数字3桁")
        if not sh:
            err(row, "預金種目は 普通・当座・貯蓄 か 1・2・4")
        if not re.fullmatch(r"\d{1,7}", ac):
            err(row, "口座番号は数字7桁まで")
        if not n["text"].strip():
            err(row, "受取人名（カナ）が空です")
        if n["bad"]:
            err(row, "受取人名に使えない文字: " + "".join(n["bad"]) + "（漢字はカナで。株式会社は ｶ) のように）")
        if len(n["text"]) > 30:
            err(row, f"受取人名が30文字を超えています（{len(n['text'])}文字）")
        if bn["bad"] or brn["bad"]:
            err(row, "銀行名・支店名に使えない文字: " + "".join(bn["bad"] + brn["bad"]))
        if not re.fullmatch(r"\d{1,10}", amt) or int(amt) == 0:
            err(row, "金額は1円以上の数字（10桁まで）")
        if len(errs) > before:
            continue
        cnt += 1
        total += int(amt)
        recs.append("2" + b.zfill(4) + pad_r(bn["text"], 15) + br.zfill(3) + pad_r(brn["text"], 15) + "    " + sh + ac.zfill(7)
                    + pad_r(n["text"], 30) + amt.zfill(10) + " " + pad_r("", 10) + pad_r("", 10) + " " + " " + pad_r("", 7))
    if not cnt:
        err(0, "振込の行がありません")
    recs.append("8" + str(cnt).zfill(6) + str(total).zfill(12) + pad_r("", 101))
    recs.append("9" + pad_r("", 119))
    return {"records": recs, "errors": errs, "count": cnt, "amount": total}


def to_bytes(recs: list, nl: bool = True) -> bytes:
    return b"".join(r.encode("cp932") + (b"\r\n" if nl else b"") for r in recs)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Excelの一覧 → 全銀形式 振込ファイル")
    ap.add_argument("file", help="一覧（タブ区切りのテキストかCSV、UTF-8かShift_JIS）")
    ap.add_argument("--kind", default="21", choices=["21", "11", "12"], help="21=総合振込 11=給与 12=賞与")
    ap.add_argument("--code", required=True, help="依頼人コード（銀行から指定された10桁）")
    ap.add_argument("--name", required=True, help="依頼人名（カナ）")
    ap.add_argument("--date", required=True, help="振込指定日 MMDD")
    ap.add_argument("--bank", default="", help="仕向の銀行番号（任意）")
    ap.add_argument("--branch", default="", help="仕向の支店番号（任意）")
    ap.add_argument("--shumoku", default="", help="依頼人の預金種目（任意）")
    ap.add_argument("--account", default="", help="依頼人の口座番号（任意）")
    ap.add_argument("--no-newline", action="store_true", help="改行を入れない（120バイトを続けて書く）")
    ap.add_argument("-o", "--out", required=True)
    a = ap.parse_args(argv)
    raw = Path(a.file).read_bytes()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("cp932")
    if "\t" not in text:
        text = "\n".join("\t".join(r) for r in csv.reader(io.StringIO(text)))
    res = make(vars(a), text)
    for e in res["errors"]:
        print(("設定" if e["row"] == 0 else f"{e['row']}行目") + ": " + e["msg"], file=sys.stderr)
    if res["errors"]:
        print("直す所があるため、ファイルは作りませんでした。", file=sys.stderr)
        return 1
    Path(a.out).write_bytes(to_bytes(res["records"], not a.no_newline))
    print(f"保存しました: {a.out}（振込 {res['count']} 件・合計 {res['amount']:,} 円）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
