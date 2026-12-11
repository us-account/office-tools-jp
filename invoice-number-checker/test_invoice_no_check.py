import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import invoice_no_check as m


class T(unittest.TestCase):
    def test_nta_example(self):
        # 国税庁の例: 基礎番号 700110005901 → 検査用数字 8
        self.assertEqual(m.check_digit("700110005901"), 8)
        self.assertEqual(m.judge("T8700110005901")["status"], "OK")

    def test_fix_format(self):
        r = m.judge("ｔ８７００-１１００-０５９０１")
        self.assertEqual((r["status"], r["number"]), ("直せば OK", "T8700110005901"))
        r = m.judge("8700110005901")
        self.assertEqual((r["status"], r["number"]), ("直せば OK", "T8700110005901"))

    def test_typo(self):
        self.assertEqual(m.judge("T8700110005902")["status"], "要確認")

    def test_short_with_t_is_found(self):
        rows = m.run("C社,T870011000590\n電話,0312345678\n")
        self.assertEqual([r["status"] for r in rows], ["NG"])

    def test_length(self):
        self.assertEqual(m.judge("T870011000590")["status"], "NG")

    def test_csv_and_duplicates(self):
        rows = m.run("A社,T8700110005901\nB社,T8700110005902\nC社,T8700110005901\n")
        self.assertEqual([r["status"] for r in rows], ["OK", "要確認", "OK"])
        self.assertIn("1件目と同じ", rows[2]["note"])


if __name__ == "__main__":
    unittest.main()
