import unittest

from dallah import (
    espresso_yield,
    extraction_yield,
    pour_schedule,
    qahwa_for_guests,
    scale_recipe,
    tds_from_extraction,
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


if __name__ == "__main__":
    unittest.main()
