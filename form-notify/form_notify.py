#!/usr/bin/env python3
"""Googleフォーム回答 通知テンプレート

Googleフォームに回答が来たら、すぐに回答の中身つきでメールを送るGASを書き出します。
条件（例:「種類」に「至急」を含む時だけ）や、返信先を回答者のメールにする設定もできます。

使い方:
    python form_notify.py --to me@example.com --subject "【問い合わせ】{お名前}様" > code.gs
    python form_notify.py --to a@example.com,b@example.com --only-field 種類 --only-includes 至急 -o code.gs

標準ライブラリだけで動きます（Python 3.8 以上）。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EMAIL = re.compile(r"^[^\s@,]+@[^\s@,]+\.[^\s@,]+$")


def js_str(s: str) -> str:
    return s.replace("\\", "\\\\").replace("'", "\\'").replace("\n", " ")


def build(to: str, subject: str = "【フォーム】新しい回答がありました", only_field: str = "",
          only_includes: str = "", reply_to: str = "") -> str:
    addrs = [a.strip() for a in to.split(",") if a.strip()]
    if not addrs or not all(EMAIL.match(a) for a in addrs):
        raise ValueError("知らせる先のメールアドレスを正しく入れてください（複数はカンマ区切り）")
    if bool(only_field) != bool(only_includes):
        raise ValueError("条件は「項目名」と「含む言葉」を両方入れてください")
    only = "null"
    if only_field:
        only = "{ field: " + json.dumps(only_field, ensure_ascii=False) + ", includes: " + json.dumps(only_includes, ensure_ascii=False) + " }"
    text = (HERE / "template.gs.txt").read_text(encoding="utf-8")
    return (text.replace("{{TO}}", js_str(",".join(addrs))).replace("{{SUBJECT}}", js_str(subject or "【フォーム】新しい回答がありました"))
            .replace("{{ONLY_IF}}", only).replace("{{REPLY_TO}}", js_str(reply_to)))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Googleフォーム回答 通知テンプレート")
    ap.add_argument("--to", required=True, help="知らせる先（カンマ区切りで複数可）")
    ap.add_argument("--subject", default="【フォーム】新しい回答がありました", help="件名。{項目名} で回答を差し込める")
    ap.add_argument("--only-field", default="", help="条件にする項目名")
    ap.add_argument("--only-includes", default="", help="その項目に含まれていたら知らせる言葉")
    ap.add_argument("--reply-to", default="", help="返信先にするメールアドレスの項目名")
    ap.add_argument("-o", "--out", help="保存先（省略すると画面に出す）")
    a = ap.parse_args(argv)
    try:
        code = build(a.to, a.subject, a.only_field, a.only_includes, a.reply_to)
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
