from io import StringIO
from pathlib import Path
import unittest

from sku_check import check, Issue


class CheckTests(unittest.TestCase):
    def test_bundled_example(self):
        before = Path(__file__).with_name("example.csv").read_bytes()
        rows = check(StringIO(before.decode("utf-8-sig")))
        self.assertEqual(rows, [Issue(4, "整行重复", 2), Issue(5, "同号不同内容", 3), Issue(6, "缺少编号")])

    def test_preserve_codes(self):
        self.assertEqual(check(StringIO("货号\n0007\n7\nA\na\n"), "货号"), [])

    def test_trim_and_quoted_fields(self):
        self.assertEqual(check(StringIO('SKU,商品\n 01,"杯子, 蓝"\n01,"杯子, 蓝"\n')),
                         [Issue(3, "整行重复", 2)])

    def test_compare_against_first_record(self):
        self.assertEqual(check(StringIO("SKU,库存\nx,1\nx,2\nx,1\n")),
                         [Issue(3, "同号不同内容", 2), Issue(4, "整行重复", 2)])

    def test_record_numbers(self):
        self.assertEqual(check(StringIO('SKU,说明\nX,"上\n下"\n,空\n')), [Issue(3, "缺少编号")])

    def test_reject_ambiguous_input(self):
        for text in ("", "SKU, SKU\n", "SKU,\n", "名称\nx\n", "SKU,库存\nx\n"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                check(StringIO(text))


if __name__ == "__main__":
    unittest.main()
