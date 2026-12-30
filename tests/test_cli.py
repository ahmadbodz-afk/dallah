import contextlib
import io
import json
import unittest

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

    def test_invalid_input_returns_2(self):
        code, _ = run(["espresso", "--dose", "0"])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
