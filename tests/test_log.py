import io
import tempfile
import unittest
from pathlib import Path

from dallah.log import add_entry, export_csv, list_entries, stats


class BrewLogTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "brews.jsonl"

    def tearDown(self):
        self.tmp.cleanup()

    def test_add_and_list_round_trip(self):
        entry = add_entry("v60", dose_g=20, water_ml=320, rating=5,
                          notes="sweet", path=self.path)
        self.assertEqual(entry.ratio, 16.0)
        self.assertTrue(entry.timestamp)
        entries = list_entries(path=self.path)
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].method, "v60")
        self.assertEqual(entries[0].notes, "sweet")

    def test_missing_file_reads_empty(self):
        self.assertEqual(list_entries(path=self.path), [])
        self.assertEqual(stats(path=self.path)["count"], 0)

    def test_filter_and_limit(self):
        add_entry("v60", rating=4, path=self.path)
        add_entry("espresso", rating=3, path=self.path)
        add_entry("V60", rating=5, path=self.path)
        self.assertEqual(len(list_entries(method="v60", path=self.path)), 2)
        recent = list_entries(limit=1, path=self.path)
        self.assertEqual(recent[0].rating, 5.0)
        self.assertEqual(list_entries(limit=0, path=self.path), [])

    def test_stats(self):
        add_entry("v60", rating=4, path=self.path)
        add_entry("v60", rating=5, notes="best yet", path=self.path)
        add_entry("qahwa", path=self.path)
        summary = stats(path=self.path)
        self.assertEqual(summary["count"], 3)
        self.assertEqual(summary["average_rating"], 4.5)
        self.assertEqual(summary["by_method"], {"v60": 2, "qahwa": 1})
        self.assertEqual(summary["best"]["notes"], "best yet")

    def test_export_csv_to_stream_and_path(self):
        add_entry("v60", dose_g=20, water_ml=320, rating=5, path=self.path)
        out = io.StringIO()
        self.assertEqual(export_csv(out, path=self.path), 1)
        lines = out.getvalue().strip().splitlines()
        self.assertEqual(lines[0], "timestamp,method,dose_g,water_ml,ratio,rating,notes")
        self.assertIn("v60,20.0,320.0,16.0,5.0", lines[1])
        csv_path = Path(self.tmp.name) / "brews.csv"
        self.assertEqual(export_csv(csv_path, path=self.path), 1)
        self.assertIn("v60", csv_path.read_text(encoding="utf-8"))

    def test_validation(self):
        with self.assertRaises(ValueError):
            add_entry("  ", path=self.path)
        with self.assertRaises(ValueError):
            add_entry("v60", dose_g=0, path=self.path)
        with self.assertRaises(ValueError):
            add_entry("v60", water_ml=-10, path=self.path)
        with self.assertRaises(ValueError):
            add_entry("v60", rating=6, path=self.path)
        with self.assertRaises(ValueError):
            list_entries(limit=-1, path=self.path)

    def test_corrupt_lines_are_skipped(self):
        add_entry("v60", rating=4, path=self.path)
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write("not json\n")
            handle.write('{"no_method": true}\n')
            handle.write("\n")
        add_entry("espresso", rating=5, path=self.path)
        entries = list_entries(path=self.path)
        self.assertEqual([entry.method for entry in entries], ["v60", "espresso"])


if __name__ == "__main__":
    unittest.main()
