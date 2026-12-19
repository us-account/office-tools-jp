#!/usr/bin/env python3
"""Excelマクロ（VBA）取り出し

.xlsm・.xlam・.xlsb・.xls・vbaProject.bin から、マクロを開かず（実行せず）に
VBAのモジュールのコードを全部取り出します。Excelの「VBAプロジェクトへのアクセスを信頼する」の
設定を変える必要がなく、Excelの無いPCやMacでも動きます。

使い方:
    python vba_extract.py Book1.xlsm              # 全モジュールを画面に出す
    python vba_extract.py Book1.xlsm -o modules/  # .bas / .cls に分けて保存
    python ../vba-to-gas-checker/vba2gas_check.py modules/   # 取り出した物をそのまま移行チェック

標準ライブラリだけで動きます（Python 3.8 以上）。形式は Microsoft の [MS-CFB]・[MS-OVBA] に従います。
"""
from __future__ import annotations

import argparse
import io
import struct
import sys
import zipfile
from pathlib import Path

ENDOFCHAIN, FREESECT, NOSTREAM = 0xFFFFFFFE, 0xFFFFFFFF, 0xFFFFFFFF


class VbaError(Exception):
    pass


# ---- [MS-OVBA] 2.4.1 圧縮の展開 ----
def decompress(data: bytes) -> bytes:
    if not data or data[0] != 1:
        raise VbaError("VBAの圧縮データの先頭が違います")
    out = bytearray()
    pos = 1
    while pos < len(data):
        if pos + 2 > len(data):
            break
        header = struct.unpack_from("<H", data, pos)[0]
        size = (header & 0x0FFF) + 3
        compressed = header & 0x8000
        end = min(pos + size, len(data))
        pos += 2
        start = len(out)
        if not compressed:
            out += data[pos:pos + 4096]
            pos = end
            continue
        while pos < end:
            flags = data[pos]
            pos += 1
            for bit in range(8):
                if pos >= end:
                    break
                if not (flags >> bit) & 1:
                    out.append(data[pos])
                    pos += 1
                else:
                    token = struct.unpack_from("<H", data, pos)[0]
                    pos += 2
                    d = len(out) - start
                    bits = max((d - 1).bit_length(), 4)
                    length = (token & (0xFFFF >> bits)) + 3
                    offset = (token >> (16 - bits)) + 1
                    src = len(out) - offset
                    if src < 0:
                        raise VbaError("VBAの圧縮データが壊れています")
                    for k in range(length):
                        out.append(out[src + k])
    return bytes(out)


# ---- [MS-CFB] 複合ファイルの読み取り ----
class Cfb:
    def __init__(self, data: bytes):
        if data[:8] != b"\xD0\xCF\x11\xE0\xA1\xB1\x1A\xE1":
            raise VbaError("OLE（複合ファイル）ではありません")
        self.d = data
        self.ss = 1 << struct.unpack_from("<H", data, 0x1E)[0]
        self.mss = 1 << struct.unpack_from("<H", data, 0x20)[0]
        nfat, first_dir, _, self.cutoff, first_mf, nmf, first_difat, ndifat = struct.unpack_from("<IIIIIIII", data, 0x2C)
        difat = list(struct.unpack_from("<109I", data, 0x4C))
        s, guard = first_difat, 0
        while s not in (ENDOFCHAIN, FREESECT) and guard < 100000:
            vals = struct.unpack_from(f"<{self.ss // 4}I", self._sec(s))
            difat += vals[:-1]
            s = vals[-1]
            guard += 1
        self.fat = []
        for s in difat[:nfat]:
            if s != FREESECT:
                self.fat += struct.unpack_from(f"<{self.ss // 4}I", self._sec(s))
        dirdata = self._chain(first_dir)
        self.entries = []
        for i in range(len(dirdata) // 128):
            e = dirdata[i * 128:(i + 1) * 128]
            nlen = struct.unpack_from("<H", e, 0x40)[0]
            name = e[:max(nlen - 2, 0)].decode("utf-16-le", "replace")
            typ = e[0x42]
            left, right, child = struct.unpack_from("<III", e, 0x44)
            start = struct.unpack_from("<I", e, 0x74)[0]
            size = struct.unpack_from("<Q", e, 0x78)[0]
            if self.ss == 512:
                size &= 0xFFFFFFFF
            self.entries.append({"name": name, "type": typ, "left": left, "right": right, "child": child, "start": start, "size": size})
        root = self.entries[0]
        self.ministream = self._chain(root["start"]) if root["start"] not in (ENDOFCHAIN, FREESECT) else b""
        self.minifat = []
        if nmf and first_mf not in (ENDOFCHAIN, FREESECT):
            mf = self._chain(first_mf)
            self.minifat = list(struct.unpack_from(f"<{len(mf) // 4}I", mf))

    def _sec(self, s: int) -> bytes:
        off = (s + 1) * self.ss
        return self.d[off:off + self.ss]

    def _chain(self, s: int) -> bytes:
        out, seen = bytearray(), set()
        while s not in (ENDOFCHAIN, FREESECT) and s < len(self.fat) and s not in seen:
            seen.add(s)
            out += self._sec(s)
            s = self.fat[s]
        return bytes(out)

    def _mini(self, s: int) -> bytes:
        out, seen = bytearray(), set()
        while s not in (ENDOFCHAIN, FREESECT) and s < len(self.minifat) and s not in seen:
            seen.add(s)
            out += self.ministream[s * self.mss:(s + 1) * self.mss]
            s = self.minifat[s]
        return bytes(out)

    def children(self, i: int) -> list:
        out, stack, seen = [], [self.entries[i]["child"]], set()
        while stack:
            j = stack.pop()
            if j == NOSTREAM or j >= len(self.entries) or j in seen:
                continue
            seen.add(j)
            out.append(j)
            stack += [self.entries[j]["left"], self.entries[j]["right"]]
        return out

    def find(self, path: list) -> int:
        i = 0
        for part in path:
            hit = [j for j in self.children(i) if self.entries[j]["name"].upper() == part.upper()]
            if not hit:
                raise VbaError("「" + "/".join(path) + "」がありません")
            i = hit[0]
        return i

    def read(self, path: list) -> bytes:
        e = self.entries[self.find(path)]
        if e["size"] < self.cutoff:
            return self._mini(e["start"])[:e["size"]]
        return self._chain(e["start"])[:e["size"]]

    def vba_roots(self) -> list:
        """VBA ストレージを持つ場所（xls は _VBA_PROJECT_CUR、vbaProject.bin は直下）を返す。"""
        out = []
        for i, e in enumerate(self.entries):
            if e["type"] in (1, 5) and any(self.entries[j]["name"].upper() == "VBA" and self.entries[j]["type"] == 1 for j in self.children(i)):
                out.append(i)
        return out

    def path_of(self, target: int) -> list:
        def walk(i, path):
            for j in self.children(i):
                if j == target:
                    return path + [self.entries[j]["name"]]
                if self.entries[j]["type"] == 1:
                    r = walk(j, path + [self.entries[j]["name"]])
                    if r:
                        return r
            return None
        return [] if target == 0 else (walk(0, []) or [])


# ---- [MS-OVBA] 2.3.4.2 dir ストリームからモジュールの一覧 ----
def parse_dir(d: bytes) -> dict:
    pos, codepage, mods, cur = 0, 1252, [], None
    while pos + 6 <= len(d):
        rid, size = struct.unpack_from("<HI", d, pos)
        pos += 6
        if rid == 0x0009:  # PROJECTVERSION は Reserved(4) の後に 6 バイト（Size の値に従わない）
            pos += 6
            continue
        val = d[pos:pos + size]
        pos += size
        if rid == 0x0003:
            codepage = struct.unpack_from("<H", val)[0]
        elif rid == 0x0019:
            cur = {"name": val, "stream": None, "offset": 0, "type": "bas", "uname": None}
            mods.append(cur)
        elif rid == 0x0047 and cur is not None:
            cur["uname"] = val.decode("utf-16-le", "replace")
        elif rid == 0x001A and cur is not None:
            cur["stream"] = val
        elif rid == 0x0032 and cur is not None:
            cur["ustream"] = val.decode("utf-16-le", "replace")
        elif rid == 0x0031 and cur is not None:
            cur["offset"] = struct.unpack_from("<I", val)[0]
        elif rid == 0x0022 and cur is not None:
            cur["type"] = "cls"
        elif rid == 0x0010:
            break
    enc = f"cp{codepage}"
    try:
        "".encode(enc)
    except LookupError:
        enc = "cp1252"
    for m in mods:
        m["name"] = m["uname"] or m["name"].decode(enc, "replace")
        m["stream"] = m.get("ustream") or (m["stream"] or b"").decode(enc, "replace")
    return {"codepage": codepage, "encoding": enc, "modules": mods}


def extract_cfb(data: bytes) -> list:
    c = Cfb(data)
    roots = c.vba_roots()
    if not roots:
        raise VbaError("マクロ（VBA）が入っていません")
    out = []
    for r in roots:
        base = c.path_of(r)
        info = parse_dir(decompress(c.read(base + ["VBA", "dir"])))
        for m in info["modules"]:
            raw = c.read(base + ["VBA", m["stream"]])
            code = decompress(raw[m["offset"]:]).decode(info["encoding"], "replace")
            out.append({"name": m["name"], "type": m["type"], "code": code.replace("\r\n", "\n")})
    return out


def extract(data: bytes) -> list:
    """ファイルの中身（バイト列）から [{name, type(bas/cls), code}] を返す。"""
    if data[:2] == b"PK":
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            names = [n for n in z.namelist() if n.lower().endswith("vbaproject.bin")]
            if not names:
                raise VbaError("マクロ（VBA）が入っていません（.xlsx にはマクロを入れられません）")
            return extract_cfb(z.read(names[0]))
    return extract_cfb(data)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Excelマクロ（VBA）取り出し")
    ap.add_argument("file", help=".xlsm / .xlam / .xlsb / .xls / vbaProject.bin")
    ap.add_argument("-o", "--out", help="保存先のフォルダー（モジュールごとに .bas / .cls で保存）")
    a = ap.parse_args(argv)
    try:
        mods = extract(Path(a.file).read_bytes())
    except (VbaError, zipfile.BadZipFile, struct.error) as e:
        print(f"取り出せませんでした: {e}", file=sys.stderr)
        return 1
    if a.out:
        d = Path(a.out)
        d.mkdir(parents=True, exist_ok=True)
        for m in mods:
            safe = "".join(ch if ch not in '\\/:*?"<>|' else "_" for ch in m["name"])
            (d / f"{safe}.{m['type']}").write_text(m["code"], encoding="utf-8")
        print(f"{len(mods)} 個のモジュールを {d} に保存しました", file=sys.stderr)
        return 0
    for m in mods:
        print(f"' ===== {m['name']}.{m['type']} =====")
        print(m["code"].rstrip("\n"))
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
