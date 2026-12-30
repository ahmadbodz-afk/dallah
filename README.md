# Dallah

Small, dependency-free coffee brewing calculations for Python and the
command line: filter ratios, pour schedules, espresso yield, extraction
yield from a refractometer reading, and scaling Saudi qahwa (Arabic
coffee with cardamom) by guest count.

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

## Python

```python
from dallah import scale_recipe, pour_schedule, qahwa_for_guests

plan = scale_recipe("v60", coffee_g=20)
print(plan.water_g)          # 300.0

for stage in pour_schedule(300, coffee_g=20):
    print(stage["stage"], stage["target_g"])

print(qahwa_for_guests(6))   # water, coffee, cardamom, saffron for 6 guests
```

## Methods

Built-in starting points: V60, Chemex, French press, AeroPress, cold
brew, and moka pot. Ratios, temperatures, and grind suggestions are
starting points, not rules — adjust to taste and override any ratio.

## Roadmap

- Brew log export (CSV/JSON) for dialling in a bag of beans
- Recipe files so cafes can share house recipes

## Contributing

Issues and pull requests are welcome. Please add a test for any new
formula and cite a source for recipe defaults. See
[CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT — see [LICENSE](LICENSE).
