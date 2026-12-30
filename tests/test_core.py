import unittest

from dallah import (
    espresso_yield,
    extraction_yield,
    matcha_plan,
    pour_schedule,
    qahwa_for_guests,
    scale_recipe,
    tds_from_extraction,
    turkish_coffee,
)


class ScaleRecipeTests(unittest.TestCase):
    def test_v60_from_coffee(self):
        plan = scale_recipe("v60", coffee_g=20)
        self.assertEqual(plan.water_g, 300.0)
        self.assertEqual(plan.coffee_g, 20.0)

    def test_from_water(self):
        plan = scale_recipe("french-press", water_g=600)
        self.assertEqual(plan.coffee_g, 50.0)

    def test_ratio_override(self):
        plan = scale_recipe("v60", coffee_g=15, ratio=16)
        self.assertEqual(plan.water_g, 240.0)

    def test_method_name_normalised(self):
        self.assertEqual(scale_recipe("French Press", coffee_g=30).method, "French press")

    def test_requires_exactly_one_input(self):
        with self.assertRaises(ValueError):
            scale_recipe("v60")
        with self.assertRaises(ValueError):
            scale_recipe("v60", coffee_g=20, water_g=300)

    def test_unknown_method(self):
        with self.assertRaises(ValueError):
            scale_recipe("siphon", coffee_g=20)

    def test_rejects_non_positive(self):
        with self.assertRaises(ValueError):
            scale_recipe("v60", coffee_g=0)


class EspressoAndYieldTests(unittest.TestCase):
    def test_espresso_yield(self):
        self.assertEqual(espresso_yield(18), 36.0)
        self.assertEqual(espresso_yield(18, 2.5), 45.0)

    def test_extraction_yield(self):
        # 1.35% TDS, 300 g beverage, 20 g dose -> 20.25%
        self.assertEqual(extraction_yield(tds_percent=1.35, beverage_g=300, dose_g=20), 20.25)

    def test_tds_round_trip(self):
        tds = tds_from_extraction(extraction_percent=20.25, beverage_g=300, dose_g=20)
        self.assertEqual(tds, 1.35)


class PourScheduleTests(unittest.TestCase):
    def test_schedule_reaches_total(self):
        schedule = pour_schedule(300, coffee_g=20, pours=3)
        self.assertEqual(schedule[0]["stage"], "bloom")
        self.assertEqual(schedule[0]["target_g"], 40.0)
        self.assertEqual(schedule[-1]["target_g"], 300.0)
        self.assertEqual(len(schedule), 4)

    def test_bloom_must_be_smaller_than_total(self):
        with self.assertRaises(ValueError):
            pour_schedule(30, coffee_g=20)


class QahwaTests(unittest.TestCase):
    def test_scales_with_guests(self):
        small = qahwa_for_guests(2)
        large = qahwa_for_guests(10)
        self.assertEqual(small.water_ml, 300.0)
        self.assertEqual(large.water_ml, 1500.0)
        self.assertGreater(large.coffee_g, small.coffee_g)
        self.assertGreater(large.cardamom_g, small.cardamom_g)

    def test_rejects_zero_guests(self):
        with self.assertRaises(ValueError):
            qahwa_for_guests(0)


class MatchaTests(unittest.TestCase):
    def test_latte_scales(self):
        plan = matcha_plan("latte", servings=2)
        self.assertEqual(plan.matcha_g, 8.0)
        self.assertEqual(plan.water_ml, 80.0)
        self.assertEqual(plan.milk_ml, 320.0)

    def test_usucha_has_no_milk(self):
        self.assertEqual(matcha_plan("usucha").milk_ml, 0.0)

    def test_unknown_style(self):
        with self.assertRaises(ValueError):
            matcha_plan("frappuccino")


class TurkishTests(unittest.TestCase):
    def test_scales_with_cups(self):
        plan = turkish_coffee(4, sweetness="medium")
        self.assertEqual(plan.water_ml, 240.0)
        self.assertEqual(plan.coffee_g, 28.0)
        self.assertEqual(plan.sugar_g, 16.0)

    def test_sade_has_no_sugar(self):
        self.assertEqual(turkish_coffee(2, sweetness="none").sugar_g, 0.0)

    def test_unknown_sweetness(self):
        with self.assertRaises(ValueError):
            turkish_coffee(1, sweetness="extra")


if __name__ == "__main__":
    unittest.main()
