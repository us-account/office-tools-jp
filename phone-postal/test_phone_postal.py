import json, shutil, subprocess, sys, unittest
from pathlib import Path
HERE = Path(__file__).resolve().parent
DOCS = HERE.parent / "docs/phone-postal"
sys.path.insert(0, str(HERE))
import phone_postal as m

R = m.load_rules()
CASES = json.loads((DOCS / "cases.json").read_text("utf-8"))


class T(unittest.TestCase):
    def test_cases(self):
        for c in CASES:
            with self.subTest(v=c["v"], mode=c["mode"]):
                r = m.fix_one(c["v"], c["mode"], R, c.get("sep", "-"))
                self.assertEqual([r["status"], r["out"]], c["want"])

    def test_rules_in_sync(self):
        self.assertEqual((HERE / "rules.json").read_text("utf-8"), (DOCS / "rules.json").read_text("utf-8"))

    def test_known_area_codes(self):
        for raw, want in [("0312345678", "03-1234-5678"), ("0662345678", "06-6234-5678"), ("0111234567", "011-123-4567"),
                          ("0465123456", "0465-12-3456"), ("0499212345", "04992-1-2345"), ("09012345678", "090-1234-5678"),
                          ("0120123456", "0120-123-456"), ("08001234567", "0800-123-4567")]:
            self.assertEqual(m.fix_one(raw, "phone", R)["out"], want)

    def test_lines_kept(self):
        rows = m.fix_all("0312345678\n\n1000001\r\n", "auto", R)
        self.assertEqual([r["out"] for r in rows], ["03-1234-5678", "", "100-0001"])

    @unittest.skipUnless(shutil.which("node"), "node が無い")
    def test_web_same_as_python(self):
        r = subprocess.run(["node", str(HERE / "web_parity.js"), str(DOCS)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout), [c["want"] for c in CASES])


if __name__ == "__main__":
    unittest.main()
