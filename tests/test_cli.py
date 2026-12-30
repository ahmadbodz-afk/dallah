import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from dallah.cli import main


def run(argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = main(argv)
    return code, out.getvalue()


class CliTests(unittest.TestCase):
    def test_scale_json(self):
        code, output = run(["scale", "--method", "v60", "--coffee", "20", "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(output)["water_g"], 300.0)

    def test_qahwa_text(self):
        code, output = run(["qahwa", "--guests", "6"])
        self.assertEqual(code, 0)
        self.assertIn("900 ml", output)

    def test_matcha_and_turkish(self):
        code, output = run(["matcha", "--style", "latte", "--servings", "2", "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(output)["milk_ml"], 320.0)
        code, output = run(["turkish", "--cups", "4"])
        self.assertEqual(code, 0)
        self.assertIn("240 ml", output)

    def test_log_add_list_stats_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            log_file = str(Path(tmp) / "brews.jsonl")
            code, output = run(["log", "add", "--method", "v60", "--dose", "20",
                                "--water", "320", "--rating", "5",
                                "--notes", "sweet", "--file", log_file])
            self.assertEqual(code, 0)
            self.assertIn("1:16", output)
            code, output = run(["log", "list", "--file", log_file])
            self.assertEqual(code, 0)
            self.assertIn("v60", output)
            code, output = run(["log", "stats", "--file", log_file, "--json"])
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(output)["count"], 1)
            csv_file = str(Path(tmp) / "brews.csv")
            code, output = run(["log", "export", "--csv", csv_file, "--file", log_file])
            self.assertEqual(code, 0)
            self.assertIn("v60", Path(csv_file).read_text(encoding="utf-8"))

    def test_log_invalid_rating_returns_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            log_file = str(Path(tmp) / "brews.jsonl")
            code, _ = run(["log", "add", "--method", "v60", "--rating", "9",
                           "--file", log_file])
            self.assertEqual(code, 2)

    def test_recipe_save_list_scale_delete(self):
        with tempfile.TemporaryDirectory() as tmp:
            recipes_file = str(Path(tmp) / "recipes.json")
            code, output = run(["recipe", "save", "--name", "my-v60", "--method", "v60",
                                "--dose", "20", "--water", "320", "--temp", "93",
                                "--grind", "medium", "--file", recipes_file])
            self.assertEqual(code, 0)
            self.assertIn("my-v60", output)
            self.assertIn("1:16", output)
            code, output = run(["recipe", "list", "--file", recipes_file])
            self.assertEqual(code, 0)
            self.assertIn("my-v60", output)
            code, output = run(["recipe", "scale", "my-v60", "--water", "500",
                                "--file", recipes_file, "--json"])
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(output)["dose_g"], 31.25)
            code, output = run(["recipe", "delete", "my-v60", "--file", recipes_file])
            self.assertEqual(code, 0)
            self.assertIn("Deleted: my-v60", output)

    def test_recipe_duplicate_and_missing_return_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            recipes_file = str(Path(tmp) / "recipes.json")
            args = ["recipe", "save", "--name", "my-v60", "--method", "v60",
                    "--dose", "20", "--water", "320", "--file", recipes_file]
            self.assertEqual(run(args)[0], 0)
            self.assertEqual(run(args)[0], 2)
            code, _ = run(["recipe", "show", "nope", "--file", recipes_file])
            self.assertEqual(code, 2)

    def test_invalid_input_returns_2(self):
        code, _ = run(["espresso", "--dose", "0"])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
