"""見本の全銀ファイル（総合振込）を作る。テストとブラウザ版の「見本」に使う。"""
from __future__ import annotations


def pad(s: str, n: int, right: bool = False, fill: str = " ") -> bytes:
    b = s.encode("cp932")
    b = b.rjust(n, fill.encode()) if right else b.ljust(n, fill.encode())
    return b[:n] if len(b) > n and not right else b


def header(date="1225", name="ﾕ-ｴｽ.ﾂ-ﾙ", kind="21") -> bytes:
    return (b"1" + kind.encode() + b"0" + pad("0000012345", 10) + pad(name, 40) + date.encode()
            + pad("0001", 4) + pad("ﾐｽﾞﾎ", 15) + pad("001", 3) + pad("ﾎﾝﾃﾝ", 15) + b"1" + pad("1234567", 7) + pad("", 17))


def data(bank="0005", branch="123", acct="1234567", name="ﾔﾏﾀﾞ ﾀﾛｳ", amount=10000, shumoku="1", edi=" ", cust1="", cust2="") -> bytes:
    return (b"2" + bank.encode() + pad("ﾐﾂﾋﾞｼﾕ-ｴﾌｼﾞｴｲ", 15) + branch.encode() + pad("ｼﾌﾞﾔ", 15) + pad("", 4) + shumoku.encode()
            + acct.encode() + pad(name, 30) + str(amount).rjust(10, "0").encode() + b" " + pad(cust1, 10) + pad(cust2, 10) + b" " + edi.encode() + pad("", 7))


def trailer(count: int, amount: int) -> bytes:
    return b"8" + str(count).rjust(6, "0").encode() + str(amount).rjust(12, "0").encode() + pad("", 101)


def end() -> bytes:
    return b"9" + pad("", 119)


def sample(rows=None, nl=b"\r\n") -> bytes:
    rows = rows if rows is not None else [data(), data(bank="0009", branch="456", acct="7654321", name="ｶ)ﾔﾏﾀﾞｼﾖｳｼﾞ", amount=55000)]
    amt = sum(int(r[80:90]) for r in rows)
    return nl.join([header()] + rows + [trailer(len(rows), amt), end()]) + nl


if __name__ == "__main__":
    import sys
    sys.stdout.buffer.write(sample())
