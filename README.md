# Dallah

Small, dependency-free coffee brewing calculations for Python and the
command line: filter ratios, pour schedules, espresso yield, extraction
yield from a refractometer reading, scaling Saudi qahwa (Arabic
coffee with cardamom) by guest count, and a brew log for dialling in
a bag of beans.

[العربية](README.ar.md) · [Web calculator](https://ahmadbodz-afk.github.io/dallah/)

## Why

Brew maths is simple, but it is scattered across blog posts, notes apps,
and calculator websites full of ads. Dallah puts the handful of formulas
home brewers actually use into one tested library you can import, script,
or run offline.

## Install

```bash
pip install dallah
```

Or from source:

```bash
git clone https://github.com/ahmadbodz-afk/dallah.git
cd dallah
pip install .
```

Requires Python 3.10+. No runtime dependencies.

## Command line

```bash
dallah scale --method v60 --coffee 20
# V60: 20 g coffee, 300 g water (1:15)

dallah scale --method french-press --water 600
dallah espresso --dose 18 --ratio 2
dallah yield --tds 1.35 --beverage 300 --dose 20
dallah pours --coffee 20 --water 300 --count 3
dallah qahwa --guests 6
dallah matcha --style latte --servings 2
dallah turkish --cups 4 --sweetness medium
```

Every command accepts `--json` for scripting.

## Brew log

Record each brew and see what actually tasted good. Entries are stored
as JSON Lines in `~/.dallah/brews.jsonl` (override with `--file`), so
the log stays a plain-text file you own.

```bash
dallah log add --method v60 --dose 20 --water 320 --rating 5 --notes "sweet, floral"
dallah log add --method espresso --dose 18 --water 36 --rating 4
dallah log list --limit 5
dallah log list --method v60
dallah log stats
dallah log export --csv brews.csv
```

The ratio is computed from dose and water; rating is 1-5 and optional.

## Saved recipes

Keep your house recipes by name and scale them to any batch size.
Recipes are stored as JSON in `~/.dallah/recipes.json` (override with
`--file`), so the file is easy to read, back up, or share with a cafe.

```bash
dallah recipe save --name my-v60 --method v60 --dose 20 --water 320 --temp 93 --grind medium
dallah recipe list
dallah recipe show my-v60
dallah recipe scale my-v60 --water 500   # 31.25 g / 500 ml (1:16)
dallah recipe scale my-v60 --dose 30     # 30 g / 480 ml (1:16)
dallah recipe delete my-v60
```

Saving over an existing name needs `--overwrite`; scaling keeps the
recipe's ratio and takes exactly one of `--water` or `--dose`.

## Python

```python
from dallah import add_entry, brew_log_stats, scale_recipe, pour_schedule, qahwa_for_guests

plan = scale_recipe("v60", coffee_g=20)
print(plan.water_g)          # 300.0

for stage in pour_schedule(300, coffee_g=20):
    print(stage["stage"], stage["target_g"])

print(qahwa_for_guests(6))   # water, coffee, cardamom, saffron for 6 guests

add_entry("v60", dose_g=20, water_ml=320, rating=5, notes="sweet, floral")
print(brew_log_stats())      # count, average rating, by method, best brew
```

## Methods

Built-in starting points: V60, Chemex, French press, AeroPress, cold
brew, and moka pot. Ratios, temperatures, and grind suggestions are
starting points, not rules — adjust to taste and override any ratio.

## Roadmap

- Import/export for sharing recipe files between cafes

## Contributing

Issues and pull requests are welcome. Please add a test for any new
formula and cite a source for recipe defaults. See
[CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT — see [LICENSE](LICENSE).
