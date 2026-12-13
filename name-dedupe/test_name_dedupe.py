import json, sys, unittest
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import name_dedupe as m


class T(unittest.TestCase):
    def setUp(self):
        self.r = m.load_rules()

    def test_keys(self):
        same = ["株式会社 山田商事", "(株)山田商事", "山田商事㈱", "ﾔﾏﾀﾞ商事 御中".replace("ﾔﾏﾀﾞ", "山田"), "山田商事株式会社 様"]
        self.assertEqual(len({m.key_of(x, self.r) for x in same}), 1)
        self.assertEqual(m.key_of("さくら工業", self.r), m.key_of("サクラ工業", self.r))
        self.assertEqual(m.key_of("ＡＢＣ　Ｃｏ.,Ｌｔｄ.", self.r), m.key_of("abc", self.r))
        self.assertNotEqual(m.key_of("山田商事", self.r), m.key_of("山田商会", self.r))

    def test_csv(self):
        rows = m.read_rows("No,取引先名,電話\n1,株式会社 山田商事,03\n2,さくら工業,04\n3,(株)山田商事,05\n4,サクラ工業㈲,06\n5,田中\n")
        idx = m.pick_column(rows[0], None)
        self.assertEqual(idx, 1)
        d = m.find_dupes(rows[1:], idx, self.r)
        self.assertEqual([[n for n, _ in g] for g in d], [[2, 4], [3, 5]])

    def test_tab(self):
        rows = m.read_rows("氏名\t住所\n山田 太郎\t東京\n山田　太郎\t大阪\n")
        self.assertEqual(len(m.find_dupes(rows[1:], 0, self.r)), 1)

    def test_web_rules_in_sync(self):
        a = json.loads((HERE / "rules.json").read_text("utf-8"))
        b = json.loads((HERE.parent / "docs/name-dedupe/rules.json").read_text("utf-8"))
        self.assertEqual(a, b)
