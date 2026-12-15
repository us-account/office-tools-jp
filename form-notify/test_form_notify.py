import shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import form_notify as m


class T(unittest.TestCase):
    def test_fill(self):
        c = m.build("a@example.com, b@example.com", "【問い合わせ】{お名前}様", "種類", "至急", "メールアドレス")
        self.assertNotIn("{{", c)
        self.assertIn("to: 'a@example.com,b@example.com'", c)
        self.assertIn('{ field: "種類", includes: "至急" }', c)

    def test_quote(self):
        self.assertIn("subject: 'it\\'s'", m.build("a@example.com", "it's"))

    def test_rejects(self):
        for kw in [dict(to=""), dict(to="abc"), dict(to="a@example.com", only_field="種類")]:
            with self.assertRaises(ValueError):
                m.build(**kw)

    @unittest.skipUnless(shutil.which("node"), "node が無い")
    def test_js_syntax(self):
        for only in [("", ""), ("種類", "至急")]:
            with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
                f.write(m.build("a@example.com", "x", *only))
            r = subprocess.run(["node", "--check", f.name], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)

    def test_web_template_in_sync(self):
        self.assertEqual((HERE / "template.gs.txt").read_text("utf-8"),
                         (HERE.parent / "docs/form-notify/template.gs.txt").read_text("utf-8"))

    @unittest.skipUnless(shutil.which("node"), "node が無い")
    def test_web_same_as_python(self):
        args = ["a@example.com, b@example.com", "【問い合わせ】{お名前}様 It's $&", "種類", "至急", "メール"]
        r = subprocess.run(["node", str(HERE / "web_parity.js"), str(HERE.parent / "docs/form-notify/index.html"),
                            str(HERE / "template.gs.txt"), __import__("json").dumps(args)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout.rstrip("\n"), m.build(*args).rstrip("\n"))


if __name__ == "__main__":
    unittest.main()
