#!/usr/bin/env python3
"""libphonenumber の PhoneNumberMetadata.xml から、日本の国内番号の区切り方だけを rules.json に書き出す。

    python make_rules.py PhoneNumberMetadata.xml 2026-12-25

元データ: https://github.com/google/libphonenumber （resources/PhoneNumberMetadata.xml、Apache License 2.0）
"""
import json, re, sys
from pathlib import Path

src, date = sys.argv[1], sys.argv[2]
s = Path(src).read_text(encoding="utf-8")
i = s.index('id="JP"'); t = s[i:s.index("</territory>", i)]
af = t[t.index("<availableFormats>"):t.index("</availableFormats>")]
fmts = []
for m in re.finditer(r"<numberFormat([^>]*)>(.*?)</numberFormat>", af, re.S):
    if "$NP$FG" not in m.group(1):
        continue  # 0037・0077 などの特殊な番号は扱わない
    pat = re.search(r'pattern="([^"]+)"', m.group(1)).group(1)
    lds = re.findall(r"<leadingDigits>(.*?)</leadingDigits>", m.group(2), re.S)
    fmt = re.search(r"<format>(.*?)</format>", m.group(2)).group(1)
    fmts.append({"pattern": pat, "leading": re.sub(r"\s+", "", lds[-1]), "format": fmt})
out = {
    "source": "libphonenumber PhoneNumberMetadata.xml（日本・国内の区切り方）" + date + " 取得",
    "license": "Apache License 2.0 / Copyright (C) 2009 The Libphonenumber Authors",
    "formats": fmts,
}
for p in [Path(__file__).with_name("rules.json"), Path(__file__).resolve().parent.parent / "docs/phone-postal/rules.json"]:
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(fmts), "formats")
