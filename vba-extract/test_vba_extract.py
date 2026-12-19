import json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
HERE = Path(__file__).resolve().parent
DOCS = HERE.parent / "docs/vba-extract"
sys.path.insert(0, str(HERE))
import vba_extract as v
import make_fixture as f

WANT = [{"name": n, "type": t, "code": c.replace("\r\n", "\n")} for n, t, c in f.MODULES]


class T(unittest.TestCase):
    def test_decompress_roundtrip(self):
        for text in [b"", b"a", b"Sub a()\r\nEnd Sub\r\n" * 500, bytes(range(256)) * 16 + b"abcabcabc" * 100]:
            with self.subTest(n=len(text)):
                self.assertEqual(v.decompress(f.compress(text)), text)

    def test_xlsm(self):
        self.assertEqual(v.extract(f.xlsm()), WANT)

    def test_bin(self):
        self.assertEqual(v.extract(f.vba_project_bin()), WANT)

    def test_big_module_uses_regular_sectors(self):
        c = v.Cfb(f.vba_project_bin())
        self.assertTrue(any(e["size"] >= 4096 for e in c.entries))

    def test_sample_in_sync(self):
        self.assertEqual(v.extract((DOCS / "sample.xlsm").read_bytes()), WANT)

    def test_no_macro(self):
        import io, zipfile
        b = io.BytesIO()
        with zipfile.ZipFile(b, "w") as z:
            z.writestr("xl/workbook.xml", "<x/>")
        with self.assertRaises(v.VbaError):
            v.extract(b.getvalue())

    def test_cli_out(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "a.xlsm"
            src.write_bytes(f.xlsm())
            self.assertEqual(v.main([str(src), "-o", str(Path(d) / "m")]), 0)
            self.assertEqual(sorted(p.name for p in (Path(d) / "m").iterdir()), sorted(f"{n}.{t}" for n, t, _ in f.MODULES))

    @unittest.skipUnless(shutil.which("node"), "node が無い")
    def test_web_same_as_python(self):
        with tempfile.TemporaryDirectory() as d:
            for name, data in [("a.xlsm", f.xlsm()), ("b.bin", f.vba_project_bin())]:
                p = Path(d) / name
                p.write_bytes(data)
                r = subprocess.run(["node", str(HERE / "web_parity.js"), str(DOCS), str(p)], capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertEqual(json.loads(r.stdout), WANT)


if __name__ == "__main__":
    unittest.main()
