"""Command-line interface: ``dallah scale --coffee 20`` and friends."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import (
    METHODS,
    espresso_yield,
    extraction_yield,
    matcha_plan,
    pour_schedule,
    qahwa_for_guests,
    scale_recipe,
    turkish_coffee,
)


def _emit(payload: dict, as_json: bool, lines: list[str]) -> None:
    if as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print("\n".join(lines))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="dallah", description="Coffee brewing calculations.")
    parser.add_argument("--version", action="version", version=f"dallah {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    scale = sub.add_parser("scale", help="Scale a filter recipe")
    scale.add_argument("--method", default="v60", choices=sorted(METHODS))
    group = scale.add_mutually_exclusive_group(required=True)
    group.add_argument("--coffee", type=float, help="Coffee dose in grams")
    group.add_argument("--water", type=float, help="Water weight in grams")
    scale.add_argument("--ratio", type=float, help="Override the water:coffee ratio")
    scale.add_argument("--json", action="store_true")

    espresso = sub.add_parser("espresso", help="Target espresso yield")
    espresso.add_argument("--dose", type=float, required=True)
    espresso.add_argument("--ratio", type=float, default=2.0)
    espresso.add_argument("--json", action="store_true")

    ey = sub.add_parser("yield", help="Extraction yield from a TDS reading")
    ey.add_argument("--tds", type=float, required=True, help="TDS in percent, e.g. 1.35")
    ey.add_argument("--beverage", type=float, required=True, help="Beverage weight in grams")
    ey.add_argument("--dose", type=float, required=True, help="Coffee dose in grams")
    ey.add_argument("--json", action="store_true")

    pours = sub.add_parser("pours", help="Bloom + pour scale targets")
    pours.add_argument("--coffee", type=float, required=True)
    pours.add_argument("--water", type=float, required=True)
    pours.add_argument("--count", type=int, default=3)
    pours.add_argument("--json", action="store_true")

    qahwa = sub.add_parser("qahwa", help="Scale Saudi qahwa by guest count")
    qahwa.add_argument("--guests", type=int, required=True)
    qahwa.add_argument("--json", action="store_true")

    matcha = sub.add_parser("matcha", help="Scale a matcha recipe")
    matcha.add_argument("--style", default="latte", choices=["usucha", "koicha", "latte"])
    matcha.add_argument("--servings", type=int, default=1)
    matcha.add_argument("--json", action="store_true")

    turkish = sub.add_parser("turkish", help="Scale Turkish coffee by cup count")
    turkish.add_argument("--cups", type=int, required=True)
    turkish.add_argument("--sweetness", default="medium",
                         choices=["none", "light", "medium", "sweet"])
    turkish.add_argument("--json", action="store_true")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "scale":
            plan = scale_recipe(args.method, coffee_g=args.coffee, water_g=args.water, ratio=args.ratio)
            _emit(plan.to_dict(), args.json, [
                f"{plan.method}: {plan.coffee_g:g} g coffee, {plan.water_g:g} g water (1:{plan.ratio:g})",
                f"Water {plan.water_temp_c[0]:g}-{plan.water_temp_c[1]:g} C, grind: {plan.grind}",
                plan.notes,
            ])
        elif args.command == "espresso":
            target = espresso_yield(args.dose, args.ratio)
            _emit({"dose_g": args.dose, "ratio": args.ratio, "yield_g": target}, args.json,
                  [f"{args.dose:g} g in -> {target:g} g out (1:{args.ratio:g})"])
        elif args.command == "yield":
            value = extraction_yield(tds_percent=args.tds, beverage_g=args.beverage, dose_g=args.dose)
            _emit({"extraction_yield_percent": value}, args.json,
                  [f"Extraction yield: {value:g}%"])
        elif args.command == "pours":
            schedule = pour_schedule(args.water, coffee_g=args.coffee, pours=args.count)
            _emit({"schedule": schedule}, args.json,
                  [f"{s['stage']}: +{s['add_g']:g} g (scale reads {s['target_g']:g} g)" for s in schedule])
        elif args.command == "qahwa":
            plan = qahwa_for_guests(args.guests)
            _emit(plan.to_dict(), args.json, [
                f"Qahwa for {plan.guests} guest(s):",
                f"  water    {plan.water_ml:g} ml",
                f"  coffee   {plan.coffee_g:g} g (light roast, ground)",
                f"  cardamom {plan.cardamom_g:g} g (ground)",
                f"  saffron  about {plan.saffron_strands} strands",
            ])
        elif args.command == "matcha":
            plan = matcha_plan(args.style, servings=args.servings)
            lines = [
                f"Matcha {plan.style} x{plan.servings}:",
                f"  matcha {plan.matcha_g:g} g",
                f"  water  {plan.water_ml:g} ml at {plan.water_temp_c:g} C",
            ]
            if plan.milk_ml:
                lines.append(f"  milk   {plan.milk_ml:g} ml")
            _emit(plan.to_dict(), args.json, lines)
        elif args.command == "turkish":
            plan = turkish_coffee(args.cups, sweetness=args.sweetness)
            _emit(plan.to_dict(), args.json, [
                f"Turkish coffee, {plan.cups} cup(s), {plan.sweetness}:",
                f"  water  {plan.water_ml:g} ml",
                f"  coffee {plan.coffee_g:g} g (extra fine)",
                f"  sugar  {plan.sugar_g:g} g",
            ])
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
