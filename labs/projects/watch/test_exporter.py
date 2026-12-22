"""python3 -m unittest"""
import pathlib
import tempfile
import unittest

import exporter


class Exporter(unittest.TestCase):
    def test_format(self):
        text = exporter.metric("a_b", "gauge", "About it.", [({"folder": 'x"\\y\n'}, 3), ({}, 1.5)])
        self.assertEqual(text, '# HELP a_b About it.\n# TYPE a_b gauge\na_b{folder="x\\"\\\\y\\n"} 3\na_b 1.5\n')

    def test_folder_and_stamp(self):
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            (d / "sub").mkdir()
            (d / "sub" / "a").write_bytes(b"12345")
            (d / "link").symlink_to(d / "nowhere")
            self.assertEqual(exporter.size(d)[0], 2)
            (d / "stamp").write_text("1700000000\n")
            text = exporter.collect(d / "stamp", [str(d)])
            self.assertIn("home_backup_last_success_timestamp_seconds 1700000000\n", text)
            self.assertIn(f'home_folder_files{{folder="{d}"}} 3\n', text)
        self.assertEqual((exporter.backup("/no/such/file"), exporter.size("/no/such/folder")), (0, (0, 0)))


if __name__ == "__main__":
    unittest.main()
