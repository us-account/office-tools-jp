import shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gas_6min_splitter as m


class T(unittest.TestCase):
    def test_fills_all(self):
        code = m.build("updateAll", "明細's", 3, 4.5, 2)
        self.assertNotIn("{{", code)
        self.assertIn("function updateAll()", code)
        self.assertIn("'明細\\'s'", code)
        self.assertIn("4.5 * 60 * 1000", code)

    def test_rejects(self):
        for kw in [dict(name="1abc"), dict(name="a b"), dict(limit=6), dict(wait=0), dict(start=0)]:
            args = dict(name="ok", sheet="s", start=2, limit=5, wait=1); args.update(kw)
            with self.assertRaises(ValueError):
                m.build(**args)

    @unittest.skipUnless(shutil.which("node"), "node が無い")
    def test_js_syntax(self):
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
            f.write(m.build("updateAll", "明細"))
        r = subprocess.run(["node", "--check", f.name], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    unittest.main()


class Sync(unittest.TestCase):
    def test_web_template_in_sync(self):
        a = (HERE / "template.gs.txt").read_text("utf-8")
        b = (HERE.parent / "docs/gas-6min-splitter/template.gs.txt").read_text("utf-8")
        self.assertEqual(a, b)
