import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from extract_prices import Item, flag_outliers, parse_brl, parse_grade_table


class TestExtractPrices(unittest.TestCase):
    def test_parse_brl(self):
        self.assertEqual(parse_brl("12.950,00"), 12950.0)
        self.assertEqual(parse_brl("2.350"), 2350.0)
        self.assertIsNone(parse_brl("—"))
        self.assertIsNone(parse_brl("sob consulta"))

    def test_grade_table_and_inherited_product(self):
        pages = ["Grade 1 Grade 2 Grade 3 Grade 4 Couro\n"
                 "JAT-01 Sofá Jatobá 2 lugares 180 × 95 × 80 9.870,00 10.540,00 11.620,00 12.380,00 15.900,00\n"
                 "JAT-02 3 lugares 220 × 95 × 80 12.950,00 1.389,00 15.210,00 16.240,00 20.850,00\n"]
        items = parse_grade_table(pages, {})
        self.assertEqual(len(items), 10)
        self.assertTrue(all(i.product == "Sofá Jatobá" for i in items))
        flag_outliers(items)
        outlier = [i for i in items if i.code == "JAT-02" and "Grade 2" in i.variation][0]
        self.assertEqual(outlier.status, "review")
        self.assertEqual(outlier.price_brl, 1389.0)  # nunca corrige em silêncio


if __name__ == "__main__":
    unittest.main()
