import tempfile
import unittest
from pathlib import Path

from dallah.recipes import (
    delete_recipe,
    get_recipe,
    list_recipes,
    save_recipe,
    scale_recipe,
)


class SavedRecipeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "recipes.json"

    def tearDown(self):
        self.tmp.cleanup()

    def test_save_get_list_round_trip(self):
        recipe = save_recipe("My V60", "V60", dose_g=20, water_ml=320,
                             water_temp_c=93, grind="medium", notes="daily driver",
                             path=self.path)
        self.assertEqual(recipe.name, "my-v60")
        self.assertEqual(recipe.method, "v60")
        self.assertEqual(recipe.ratio, 16.0)
        self.assertTrue(recipe.created)
        fetched = get_recipe("my-v60", path=self.path)
        self.assertEqual(fetched, recipe)
        save_recipe("house-espresso", "espresso", dose_g=18, water_ml=36, path=self.path)
        self.assertEqual([r.name for r in list_recipes(path=self.path)],
                         ["house-espresso", "my-v60"])

    def test_missing_store_reads_empty_and_get_raises(self):
        self.assertEqual(list_recipes(path=self.path), [])
        with self.assertRaises(ValueError):
            get_recipe("nope", path=self.path)

    def test_duplicate_needs_overwrite(self):
        save_recipe("my-v60", "v60", dose_g=20, water_ml=320, path=self.path)
        with self.assertRaises(ValueError):
            save_recipe("my-v60", "v60", dose_g=15, water_ml=250, path=self.path)
        replaced = save_recipe("my-v60", "v60", dose_g=15, water_ml=250,
                               overwrite=True, path=self.path)
        self.assertEqual(replaced.dose_g, 15.0)
        self.assertEqual(len(list_recipes(path=self.path)), 1)

    def test_delete(self):
        save_recipe("my-v60", "v60", dose_g=20, water_ml=320, path=self.path)
        removed = delete_recipe("my-v60", path=self.path)
        self.assertEqual(removed.name, "my-v60")
        self.assertEqual(list_recipes(path=self.path), [])
        with self.assertRaises(ValueError):
            delete_recipe("my-v60", path=self.path)

    def test_scale_both_ways_keeps_ratio(self):
        save_recipe("my-v60", "v60", dose_g=20, water_ml=320, path=self.path)
        by_water = scale_recipe("my-v60", target_water_ml=500, path=self.path)
        self.assertEqual(by_water["dose_g"], 31.25)
        self.assertEqual(by_water["water_ml"], 500.0)
        by_dose = scale_recipe("my-v60", target_dose_g=30, path=self.path)
        self.assertEqual(by_dose["water_ml"], 480.0)
        self.assertEqual(by_dose["ratio"], 16.0)

    def test_scale_requires_exactly_one_target(self):
        save_recipe("my-v60", "v60", dose_g=20, water_ml=320, path=self.path)
        with self.assertRaises(ValueError):
            scale_recipe("my-v60", path=self.path)
        with self.assertRaises(ValueError):
            scale_recipe("my-v60", target_water_ml=500, target_dose_g=30, path=self.path)
        with self.assertRaises(ValueError):
            scale_recipe("my-v60", target_water_ml=0, path=self.path)

    def test_validation(self):
        with self.assertRaises(ValueError):
            save_recipe("bad name!", "v60", dose_g=20, water_ml=320, path=self.path)
        with self.assertRaises(ValueError):
            save_recipe("ok", " ", dose_g=20, water_ml=320, path=self.path)
        with self.assertRaises(ValueError):
            save_recipe("ok", "v60", dose_g=0, water_ml=320, path=self.path)
        with self.assertRaises(ValueError):
            save_recipe("ok", "v60", dose_g=20, water_ml=-1, path=self.path)
        with self.assertRaises(ValueError):
            save_recipe("ok", "v60", dose_g=20, water_ml=320,
                        water_temp_c=0, path=self.path)

    def test_corrupt_store_reads_empty_and_recovers(self):
        self.path.write_text("{not json", encoding="utf-8")
        self.assertEqual(list_recipes(path=self.path), [])
        save_recipe("my-v60", "v60", dose_g=20, water_ml=320, path=self.path)
        self.assertEqual(len(list_recipes(path=self.path)), 1)

    def test_corrupt_entries_are_skipped(self):
        self.path.write_text(
            '{"good": {"name": "good", "method": "v60", "dose_g": 20,'
            ' "water_ml": 320}, "bad": {"method": "v60"}, "worse": 42}',
            encoding="utf-8",
        )
        self.assertEqual([r.name for r in list_recipes(path=self.path)], ["good"])


if __name__ == "__main__":
    unittest.main()
