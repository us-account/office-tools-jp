"""テスト用の .xlsm（VBA入り）を作る。[MS-CFB] の複合ファイルと [MS-OVBA] の圧縮を自前で書く。
作った物は oletools（olevba）でも同じコードが取り出せることを開発時に確かめた。"""
from __future__ import annotations

import io
import struct
import zipfile


def compress(data: bytes) -> bytes:
    out = bytearray(b"\x01")
    for cs in range(0, len(data), 4096):
        chunk = data[cs:cs + 4096]
        body = bytearray()
        i = 0
        while i < len(chunk):
            flag_pos = len(body)
            body.append(0)
            flags = 0
            for bit in range(8):
                if i >= len(chunk):
                    break
                bits = max((i - 1).bit_length(), 4) if i > 0 else 4
                max_len = (0xFFFF >> bits) + 3
                max_off = 1 << (16 - bits)
                best_len, best_off = 0, 0
                for off in range(1, min(i, max_off) + 1):
                    ln = 0
                    while ln < max_len and i + ln < len(chunk) and chunk[i + ln - off] == chunk[i + ln]:
                        ln += 1
                    if ln > best_len:
                        best_len, best_off = ln, off
                if best_len >= 3:
                    token = ((best_off - 1) << (16 - bits)) | (best_len - 3)
                    body += struct.pack("<H", token)
                    flags |= 1 << bit
                    i += best_len
                else:
                    body.append(chunk[i])
                    i += 1
            body[flag_pos] = flags
        if len(body) > 4096:  # 縮まない時は非圧縮のチャンク（4096バイトちょうど）
            assert len(chunk) == 4096, "最後のチャンクが縮まないデータは扱わない"
            out += struct.pack("<H", 0x3FFF) + chunk
        else:
            out += struct.pack("<H", 0xB000 | (len(body) + 2 - 3)) + body
    return bytes(out)


def rec(rid: int, data: bytes = b"") -> bytes:
    return struct.pack("<HI", rid, len(data)) + data


def dir_stream(mods: list, codepage: int = 932) -> bytes:
    enc = f"cp{codepage}"
    d = rec(1, struct.pack("<I", 1)) + rec(2, struct.pack("<I", 0x411)) + rec(0x14, struct.pack("<I", 0x411))
    d += rec(3, struct.pack("<H", codepage)) + rec(4, b"VBAProject") + rec(5) + rec(0x40) + rec(6) + rec(0x3D)
    d += rec(7, struct.pack("<I", 0)) + rec(8, struct.pack("<I", 0))
    d += struct.pack("<HIIH", 9, 4, 1, 0) + rec(0x0C) + rec(0x3C)
    d += rec(0x0F, struct.pack("<H", len(mods))) + rec(0x13, struct.pack("<H", 0xFFFF))
    for name, typ, _code, off in mods:
        d += rec(0x19, name.encode(enc)) + rec(0x47, name.encode("utf-16-le"))
        d += rec(0x1A, name.encode(enc)) + rec(0x32, name.encode("utf-16-le"))
        d += rec(0x1C) + rec(0x48) + rec(0x31, struct.pack("<I", off)) + rec(0x1E, struct.pack("<I", 0))
        d += rec(0x2C, struct.pack("<H", 0xFFFF)) + rec(0x21 if typ == "bas" else 0x22) + rec(0x2B)
    return d + rec(0x10)


def cfb(streams: list) -> bytes:
    """streams: [(path, bytes)]、path は "PROJECT" か "VBA/xxx"。4096未満はミニストリーム、以上は普通のセクターに入れる。"""
    entries = [{"name": "Root Entry", "type": 5}, {"name": "VBA", "type": 1}]
    mini = bytearray()
    minifat = []
    big = []
    for path, data in streams:
        if len(data) >= 4096:
            big.append(len(entries))
            entries.append({"name": path.split("/")[-1], "type": 2, "data": data, "size": len(data), "parent": 1 if "/" in path else 0})
            continue
        start = len(mini) // 64
        n = max(1, (len(data) + 63) // 64)
        mini += data + b"\0" * (n * 64 - len(data))
        minifat += [start + k + 1 for k in range(n - 1)] + [0xFFFFFFFE]
        entries.append({"name": path.split("/")[-1], "type": 2, "start": start, "size": len(data), "parent": 1 if "/" in path else 0})
    # 木: Root の子は VBA、VBA の右にルート直下のストリーム、VBA の子はその中のストリームを右へ並べる
    for e in entries:
        e.setdefault("left", 0xFFFFFFFF); e.setdefault("right", 0xFFFFFFFF); e.setdefault("child", 0xFFFFFFFF)
    entries[0]["child"] = 1
    for parent in (0, 1):
        ids = [i for i, e in enumerate(entries) if e.get("parent") == parent]
        if parent == 1 and ids:
            entries[1]["child"] = ids[0]
            chain = ids
        else:
            chain = [1] + ids
        for a, b in zip(chain, chain[1:]):
            entries[a]["right"] = b
    ndir = (len(entries) * 128 + 511) // 512
    nmini_sec = (len(mini) + 511) // 512
    nmf_sec = (len(minifat) * 4 + 511) // 512
    # セクター: 0=FAT, 1..ndir=ディレクトリ, 次=ミニFAT, 次=ミニストリーム
    first_dir, first_mf = 1, 1 + ndir
    first_ms = first_mf + nmf_sec
    nxt = first_ms + nmini_sec
    runs = [(first_dir, ndir), (first_mf, nmf_sec), (first_ms, nmini_sec)]
    bigdata = bytearray()
    for i in big:
        n = (len(entries[i]["data"]) + 511) // 512
        entries[i]["start"] = nxt
        runs.append((nxt, n))
        bigdata += entries[i]["data"] + b"\0" * (n * 512 - len(entries[i]["data"]))
        nxt += n
    total = nxt
    fat = [0xFFFFFFFD]
    for start, n in runs:
        fat += [start + k + 1 for k in range(n - 1)] + [0xFFFFFFFE]
    assert len(fat) <= 128, "テスト用はFAT1セクターまで"
    fat += [0xFFFFFFFF] * (128 - len(fat))
    entries[0]["start"], entries[0]["size"] = first_ms, len(mini)
    d = bytearray()
    for e in entries:
        nm = e["name"].encode("utf-16-le") + b"\0\0"
        d += nm + b"\0" * (64 - len(nm)) + struct.pack("<HBB", len(nm), e["type"], 1)
        d += struct.pack("<III", e["left"], e["right"], e["child"]) + b"\0" * 16 + b"\0" * 4 + b"\0" * 16
        d += struct.pack("<IQ", e.get("start", 0xFFFFFFFE if e["type"] == 1 else 0), e.get("size", 0))
    d += b"\0" * (ndir * 512 - len(d))
    # 空きの項目は未使用の印にする
    for k in range(len(entries), ndir * 4):
        off = k * 128
        d[off + 0x44:off + 0x50] = b"\xff" * 12
    hdr = bytearray(512)
    hdr[0:8] = b"\xD0\xCF\x11\xE0\xA1\xB1\x1A\xE1"
    struct.pack_into("<HHHHH", hdr, 0x18, 0x3E, 3, 0xFFFE, 9, 6)
    struct.pack_into("<IIIIIIII", hdr, 0x2C, 1, first_dir, 0, 4096, first_mf, nmf_sec, 0xFFFFFFFE, 0)
    struct.pack_into("<109I", hdr, 0x4C, 0, *([0xFFFFFFFF] * 108))
    mf = struct.pack(f"<{len(minifat)}I", *minifat)
    body = struct.pack("<128I", *fat) + bytes(d) + mf + b"\xff" * (nmf_sec * 512 - len(mf)) + bytes(mini) + b"\0" * (nmini_sec * 512 - len(mini)) + bytes(bigdata)
    assert len(body) == total * 512
    return bytes(hdr) + body


MODULES = [
    ("Module1", "bas", 'Attribute VB_Name = "Module1"\r\nSub 集計()\r\n    Dim i As Long\r\n    For i = 2 To 100\r\n        Cells(i, 3).Value = Cells(i, 1).Value * Cells(i, 2).Value\r\n    Next i\r\n    MsgBox "終わりました"\r\nEnd Sub\r\n'),
    ("ThisWorkbook", "cls", 'Attribute VB_Name = "ThisWorkbook"\r\nAttribute VB_Base = "0{00020819-0000-0000-C000-000000000046}"\r\nPrivate Sub Workbook_Open()\r\n    Sheets("集計").Select\r\nEnd Sub\r\n'),
    ("大きい処理", "bas", 'Attribute VB_Name = "大きい処理"\r\n' + "".join(f'Sub 処理{i:03d}()\r\n    Range("A{i}").Value = WorksheetFunction.Sum(Range("B{i}:Z{i}")) * {i}\r\nEnd Sub\r\n' for i in range(400))),
    ("帳票出力", "bas", 'Attribute VB_Name = "帳票出力"\r\nSub PDF出力()\r\n    ActiveSheet.ExportAsFixedFormat Type:=xlTypePDF, Filename:="C:\\out\\report.pdf"\r\n    Dim fso As Object: Set fso = CreateObject("Scripting.FileSystemObject")\r\nEnd Sub\r\n' * 3),
]


def vba_project_bin(mods=MODULES) -> bytes:
    plan, streams = [], []
    for name, typ, code in mods:
        cache = b"\xAA" * 13  # 実ファイルのソースの前にある「Pコード」の代わり
        streams.append(("VBA/" + name, cache + compress(code.encode("cp932"))))
        plan.append((name, typ, code, len(cache)))
    project = ("ID=\"{00000000-0000-0000-0000-000000000000}\"\r\n" + "".join(
        (f"Document={n}/&H00000000\r\n" if t == "cls" else f"Module={n}\r\n") for n, t, _ in mods) + "Name=\"VBAProject\"\r\n").encode("cp932")
    streams = [("VBA/dir", compress(dir_stream(plan))), ("VBA/_VBA_PROJECT", b"\xCC\x61\xFF\xFF\x00\x00\x00")] + streams + [("PROJECT", project)]
    return cfb(streams)


def xlsm(mods=MODULES) -> bytes:
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="bin" ContentType="application/vnd.ms-office.vbaProject"/></Types>')
        z.writestr("xl/vbaProject.bin", vba_project_bin(mods))
    return b.getvalue()


if __name__ == "__main__":
    import sys
    sys.stdout.buffer.write(xlsm())
