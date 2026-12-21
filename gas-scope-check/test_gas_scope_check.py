import json, shutil, subprocess, sys, unittest
from pathlib import Path
HERE = Path(__file__).resolve().parent
DOCS = HERE.parent / "docs/gas-scope-check"
sys.path.insert(0, str(HERE))
import gas_scope_check as m

R = m.load_rules()
CASES = json.loads((DOCS / "cases.json").read_text("utf-8"))


class T(unittest.TestCase):
    def test_cases(self):
        for c in CASES:
            with self.subTest(c["name"]):
                self.assertEqual(m.brief(m.check(c["code"], c.get("manifest", ""), R)), c["want"])

    def test_rules_in_sync(self):
        self.assertEqual((HERE / "rules.json").read_text("utf-8"), (DOCS / "rules.json").read_text("utf-8"))

    def test_mask_keeps_positions(self):
        src = "a('x//y'); // GmailApp\n/* DriveApp\n */ b(\"q\\\"r\")"
        k = m.mask(src)
        self.assertEqual(len(k), len(src))
        self.assertEqual(k.count("\n"), src.count("\n"))
        self.assertNotIn("GmailApp", k)
        self.assertNotIn("DriveApp", k)

    def test_sample(self):
        r = m.check((HERE / "samples/sample.gs").read_text("utf-8"), "", R)
        b = m.brief(r)
        self.assertIn("simple:onEdit:onEdit:auth:gmail", b["triggers"])
        self.assertIn("install:dailyReprot:time:minutes:nohandler", b["triggers"])
        self.assertEqual(m.main([str(HERE / "samples/sample.gs")]), 1)

    @unittest.skipUnless(shutil.which("node"), "node が無い")
    def test_web_same_as_python(self):
        r = subprocess.run(["node", str(HERE / "web_parity.js"), str(DOCS)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout), [c["want"] for c in CASES])


if __name__ == "__main__":
    unittest.main()
