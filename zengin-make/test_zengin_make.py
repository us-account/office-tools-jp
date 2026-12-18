import json, shutil, subprocess, sys, unittest
from pathlib import Path
HERE = Path(__file__).resolve().parent
DOCS = HERE.parent / "docs/zengin-make"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "zengin-check"))
import zengin_make as m
import zengin_check as z

C = json.loads((DOCS / "cases.json").read_text("utf-8"))


class T(unittest.TestCase):
    def test_kana(self):
        for src, want, bad in C["kana"]:
            with self.subTest(src):
                r = m.kana(src)
                self.assertEqual((r["text"], "".join(r["bad"])), (want, bad))

    def test_make(self):
        for c in C["make"]:
            with self.subTest(c["table"][:20]):
                r = m.make(c["conf"], c["table"])
                self.assertEqual([e["row"] for e in r["errors"]], c["errors"])
                self.assertEqual((r["count"], r["amount"]), (c["count"], c["amount"]))
                if not r["errors"]:
                    self.assertTrue(all(len(x.encode("cp932")) == 120 for x in r["records"]))
                    res = z.check(m.to_bytes(r["records"]))
                    self.assertEqual(res["issues"], [])
                    self.assertEqual((res["total"]["count"], res["total"]["amount"]), (c["count"], c["amount"]))

    @unittest.skipUnless(shutil.which("node"), "node が無い")
    def test_web_same_as_python(self):
        r = subprocess.run(["node", str(HERE / "web_parity.js"), str(DOCS)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        js = json.loads(r.stdout)
        self.assertEqual(js["kana"], [[m.kana(k[0])["text"], "".join(m.kana(k[0])["bad"])] for k in C["kana"]])
        for got, c in zip(js["make"], C["make"]):
            r2 = m.make(c["conf"], c["table"])
            self.assertEqual(got["hex"], m.to_bytes(r2["records"]).hex())
            self.assertEqual(got["errors"], [e["row"] for e in r2["errors"]])


if __name__ == "__main__":
    unittest.main()
