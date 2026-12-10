import json, sys, unittest
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import vba2gas_check as m


class T(unittest.TestCase):
    def setUp(self):
        self.rules = m.load_rules()

    def test_sample(self):
        hits = m.check_text(m.read_text(HERE / "samples/Module1.bas"), self.rules)
        for rid in ["winapi", "outlook", "local-file", "pdf", "on-error-resume", "dictionary", "msgbox"]:
            self.assertIn(rid, hits)
        self.assertNotIn("cell-loop", hits)  # 3行だけなので出さない

    def test_comment_ignored(self):
        self.assertEqual(m.check_text("' MsgBox \"x\"\nRem Shell(\"a\")", self.rules), {})

    def test_quote_in_string(self):
        hits = m.check_text('s = "it\'s" : MsgBox s', self.rules)
        self.assertIn("msgbox", hits)

    def test_web_rules_in_sync(self):
        web = HERE.parent / "docs/vba-to-gas-checker/rules.json"
        self.assertEqual(json.loads(web.read_text("utf-8")), json.loads((HERE / "rules.json").read_text("utf-8")))


if __name__ == "__main__":
    unittest.main()
