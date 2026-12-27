import unittest
from markdown_link_extractor import extract

class ExtractTests(unittest.TestCase):
    def test_inline_link(self):
        item = extract("[Docs](https://example.test/a)")[0]
        self.assertEqual((item["type"], item["label"], item["target"]), ("link", "Docs", "https://example.test/a"))
    def test_image_title(self):
        item = extract("![alt](img.png \"title\")")[0]
        self.assertEqual((item["type"], item["target"], item["title"]), ("image", "img.png", "title"))
    def test_line_number_and_multiple(self):
        result = extract("plain\n[a](one) then [b](two)")
        self.assertEqual([x["line"] for x in result], [2, 2])
    def test_angle_bracket_target(self):
        self.assertEqual(extract("[x](<a b>)")[0]["target"], "a b")

    def test_balanced_parentheses_in_target(self):
        item = extract('[x](https://example.test/a_(draft_(v2)))')[0]
        self.assertEqual(item["target"], "https://example.test/a_(draft_(v2))")
    def test_reference_style_is_out_of_scope(self):
        self.assertEqual(extract("[label][ref]\n[ref]: /url"), [])

if __name__ == "__main__":
    unittest.main()
