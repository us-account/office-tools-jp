import json, shutil, subprocess, sys, unittest
from pathlib import Path
HERE = Path(__file__).resolve().parent
DOCS = HERE.parent / "docs/zengin-check"
sys.path.insert(0, str(HERE))
import zengin_check as z
import make_sample as s

S = z.load_spec()


def codes(b):
    return [f"{x['rec']}:{x['code']}" for x in z.check(b, S)["issues"]]


def cases():
    d = s.data
    return [
        ("ok", s.sample(), []),
        ("ok_no_newline", s.sample(nl=b""), []),
        ("small_kana", s.sample([d(name="ｷﾖｳｺ ｼｮｳｼﾞ")]), ["2:char_small"]),
        ("lower", s.sample([d(name="ﾔﾏﾀﾞ abc")]), ["2:char_lower"]),
        ("zenkaku", s.sample([d(name="山田ﾀﾛｳ")]), ["2:char_zenkaku"]),
        ("dot", s.sample([d(name="ﾔﾏﾀﾞ･ﾀﾛｳ")]), ["2:char_dot"]),
        ("long", s.sample([d(name="ｾﾝﾀｰ")]), ["2:char_long"]),
        ("amount0", s.sample([d(amount=0)]), ["2:amount"]),
        ("shumoku", s.sample([d(shumoku="3")]), ["2:shumoku"]),
        ("acct", s.sample([d(acct="12345 7")]), ["2:digit"]),
        ("empty_name", s.sample([d(name="")]), ["2:empty"]),
        ("edi_ok", s.sample([d(edi="Y", cust1="INV-001")]), []),
        ("cust_text_without_edi", s.sample([d(cust1="INV-001")]), ["2:digit"]),
        ("bad_total", s.header() + b"\r\n" + s.data() + b"\r\n" + s.trailer(2, 10000) + b"\r\n" + s.end() + b"\r\n", ["3:total_count"]),
        ("no_end", s.header() + b"\r\n" + s.data() + b"\r\n" + s.trailer(1, 10000) + b"\r\n", ["3:no_end"]),
        ("bad_date", s.header(date="1332") + b"\r\n" + s.data() + b"\r\n" + s.trailer(1, 10000) + b"\r\n" + s.end(), ["1:date"]),
        ("too_long", s.header() + b"\r\n" + s.data() + b" \r\n" + s.trailer(1, 10000) + b"\r\n" + s.end(), ["2:len"]),
        ("bad_kind", s.header(kind="99") + b"\r\n" + s.data() + b"\r\n" + s.trailer(1, 10000) + b"\r\n" + s.end(), ["1:kind"]),
    ]


class T(unittest.TestCase):
    def test_cases(self):
        for name, b, want in cases():
            with self.subTest(name):
                self.assertEqual(codes(b), want)

    def test_spec_in_sync(self):
        self.assertEqual((HERE / "spec.json").read_text("utf-8"), (DOCS / "spec.json").read_text("utf-8"))

    def test_sample_in_sync(self):
        self.assertEqual((DOCS / "sample.txt").read_bytes(), s.sample())

    def test_bad_sample(self):
        self.assertEqual(codes((DOCS / "sample_bad.txt").read_bytes()),
                         ["2:char_small", "3:char_lower", "4:char_long", "4:char_dot", "5:total_amount"])

    def test_totals(self):
        t = z.check(s.sample(), S)["total"]
        self.assertEqual((t["count"], t["amount"]), (2, 65000))

    @unittest.skipUnless(shutil.which("node"), "node が無い")
    def test_web_same_as_python(self):
        cs = cases()
        inp = json.dumps([b.hex() for _, b, _ in cs])
        r = subprocess.run(["node", str(HERE / "web_parity.js"), str(DOCS)], input=inp, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout), [codes(b) for _, b, _ in cs])


if __name__ == "__main__":
    unittest.main()
