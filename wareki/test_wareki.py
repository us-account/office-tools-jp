import json, shutil, subprocess, sys, unittest
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import wareki_convert as m

CASES = json.loads((HERE.parent / "docs/wareki/cases.json").read_text("utf-8"))


class T(unittest.TestCase):
    def test_cases(self):
        for raw, se, wa, ab, note in CASES:
            r = m.convert(raw)
            self.assertEqual((r["seireki"], r["wareki"], r["abbr"], r["note"]), (se, wa, ab, note), raw)

    @unittest.skipUnless(shutil.which("node"), "node が無い")
    def test_web_same_cases(self):
        js = HERE.parent / "docs/wareki/wareki.js"
        code = js.read_text("utf-8") + "\nconst C=" + json.dumps(CASES, ensure_ascii=False) + \
            ";const bad=C.filter(c=>{const r=convert(c[0]);return JSON.stringify([r.seireki,r.wareki,r.abbr,r.note])!==JSON.stringify(c.slice(1))});console.log(JSON.stringify(bad.map(c=>[c[0],convert(c[0])])));"
        out = subprocess.run(["node", "-e", code], capture_output=True, text=True)
        self.assertEqual(out.stdout.strip(), "[]", out.stdout + out.stderr)
