import json, shutil, subprocess, sys, unittest
from pathlib import Path
HERE = Path(__file__).resolve().parent
DOCS = HERE.parent / "docs/excel-func-checker"
sys.path.insert(0, str(HERE))
import excel_func_check as m

R = m.load_rules()
CASES = json.loads((DOCS / "cases.json").read_text("utf-8"))


class T(unittest.TestCase):
    def test_cases(self):
        for c in CASES:
            with self.subTest(f=c["f"]):
                got = [h["level"] + ":" + h["name"] for h in m.check_formula(c["f"], R)]
                self.assertEqual(got, c["want"])

    def test_rules_in_sync(self):
        self.assertEqual((HERE / "rules.json").read_text("utf-8"), (DOCS / "rules.json").read_text("utf-8"))

    def test_sheet_list(self):
        self.assertEqual(len(R["sheets"]), 515)
        for n in ["XLOOKUP", "LET", "LAMBDA", "FILTER", "QUERY"]:
            self.assertIn(n, R["sheets"])
        for n in R["notes"]:
            if R["notes"][n]["level"] == "ng":
                self.assertNotIn(n, R["sheets"], n)

    def test_tab_paste(self):
        rows = m.check("A1\t=SUM(B1:B3)\t=TEXTSPLIT(C1,\",\")\nメモ\n")
        self.assertEqual([r["formula"] for r in rows], ["=SUM(B1:B3)", "=TEXTSPLIT(C1,\",\")"])

    @unittest.skipUnless(shutil.which("node"), "node が無い")
    def test_web_same_as_python(self):
        r = subprocess.run(["node", str(HERE / "web_parity.js"), str(DOCS)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout), [c["want"] for c in CASES])


if __name__ == "__main__":
    unittest.main()
