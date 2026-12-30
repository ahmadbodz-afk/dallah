"""Core brewing maths for Dallah.

All weights are in grams and all ratios are expressed as
``water : coffee`` for filter methods (for example, 15 means 1:15).
Espresso uses the opposite convention common in cafes:
``yield : dose`` (for example, 2 means 18 g in, 36 g out).
"""

from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Method:
    """A starting-point recipe for a brew method."""

    name: str
    ratio: float
    water_temp_c: tuple[float, float]
    grind: str
    notes: str


METHODS: dict[str, Method] = {
    "v60": Method("V60", 15.0, (92.0, 96.0), "medium-fine", "Pour in slow spirals."),
    "chemex": Method("Chemex", 15.0, (92.0, 96.0), "medium-coarse", "Thick filter; pour slowly."),
    "french-press": Method("French press", 12.0, (92.0, 96.0), "coarse", "Steep about 4 minutes."),
    "aeropress": Method("AeroPress", 13.0, (80.0, 90.0), "medium-fine", "Steep 1-2 minutes, then press gently."),
    "cold-brew": Method("Cold brew", 8.0, (4.0, 22.0), "coarse", "Concentrate; steep 12-18 hours, then dilute to taste."),
    "moka-pot": Method("Moka pot", 10.0, (90.0, 100.0), "fine", "Fill the basket level; do not tamp."),
}


@dataclass(frozen=True)
class BrewPlan:
    method: str
    coffee_g: float
    water_g: float
    ratio: float
    water_temp_c: tuple[float, float]
    grind: str
    notes: str

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class QahwaPlan:
    guests: int
    water_ml: float
    coffee_g: float
    cardamom_g: float
    saffron_strands: int

    def to_dict(self) -> dict:
        return asdict(self)


def _positive(name: str, value: float) -> float:
    if value <= 0:
        raise ValueError(f"{name} must be greater than zero")
    return float(value)


def scale_recipe(
    method: str = "v60",
    *,
    coffee_g: float | None = None,
    water_g: float | None = None,
    ratio: float | None = None,
) -> BrewPlan:
    """Scale a filter recipe from either the coffee dose or the water weight.

    Exactly one of ``coffee_g`` and ``water_g`` must be given.
    ``ratio`` overrides the method's default water-to-coffee ratio.
    """
    key = method.strip().lower().replace("_", "-").replace(" ", "-")
    if key not in METHODS:
        known = ", ".join(sorted(METHODS))
        raise ValueError(f"unknown method {method!r}; choose one of: {known}")
    if (coffee_g is None) == (water_g is None):
        raise ValueError("give exactly one of coffee_g or water_g")

    preset = METHODS[key]
    used_ratio = _positive("ratio", ratio) if ratio is not None else preset.ratio

    if coffee_g is not None:
        coffee = _positive("coffee_g", coffee_g)
        water = coffee * used_ratio
    else:
        water = _positive("water_g", water_g)  # type: ignore[arg-type]
        coffee = water / used_ratio

    return BrewPlan(
        method=preset.name,
        coffee_g=round(coffee, 1),
        water_g=round(water, 1),
        ratio=used_ratio,
        water_temp_c=preset.water_temp_c,
        grind=preset.grind,
        notes=preset.notes,
    )


def espresso_yield(dose_g: float, ratio: float = 2.0) -> float:
    """Return the target beverage weight for an espresso dose."""
    return round(_positive("dose_g", dose_g) * _positive("ratio", ratio), 1)


def extraction_yield(*, tds_percent: float, beverage_g: float, dose_g: float) -> float:
    """Extraction yield (%) from a refractometer TDS reading.

    EY = TDS x beverage weight / dose. A common target band for filter
    coffee is roughly 18-22%, but taste is the final judge.
    """
    tds = _positive("tds_percent", tds_percent)
    if tds >= 100:
        raise ValueError("tds_percent must be below 100")
    beverage = _positive("beverage_g", beverage_g)
    dose = _positive("dose_g", dose_g)
    return round(tds * beverage / dose, 2)


def tds_from_extraction(*, extraction_percent: float, beverage_g: float, dose_g: float) -> float:
    """Inverse of :func:`extraction_yield`: the TDS a target EY implies."""
    ey = _positive("extraction_percent", extraction_percent)
    beverage = _positive("beverage_g", beverage_g)
    dose = _positive("dose_g", dose_g)
    return round(ey * dose / beverage, 2)


def pour_schedule(
    total_water_g: float,
    *,
    coffee_g: float,
    pours: int = 3,
    bloom_ratio: float = 2.0,
) -> list[dict]:
    """Cumulative scale targets for a bloom plus equal pours.

    Returns one dict per stage with ``stage``, ``add_g`` (water added at
    that stage) and ``target_g`` (what the scale should read).
    """
    total = _positive("total_water_g", total_water_g)
    coffee = _positive("coffee_g", coffee_g)
    if pours < 1:
        raise ValueError("pours must be at least 1")
    bloom = coffee * _positive("bloom_ratio", bloom_ratio)
    if bloom >= total:
        raise ValueError("bloom water must be less than total water")

    each = (total - bloom) / pours
    schedule = [{"stage": "bloom", "add_g": round(bloom, 1), "target_g": round(bloom, 1)}]
    running = bloom
    for index in range(1, pours + 1):
        running += each
        schedule.append(
            {
                "stage": f"pour {index}",
                "add_g": round(each, 1),
                "target_g": round(min(running, total), 1),
            }
        )
    return schedule


def qahwa_for_guests(guests: int, *, ml_per_guest: float = 150.0) -> QahwaPlan:
    """Scale a starting-point Saudi qahwa recipe by guest count.

    Baseline per litre of water: 30 g lightly roasted coffee and 15 g
    ground cardamom, with a pinch of saffron. Households vary a lot;
    treat this as a starting point and adjust to taste.
    """
    if guests < 1:
        raise ValueError("guests must be at least 1")
    water_ml = guests * _positive("ml_per_guest", ml_per_guest)
    litres = water_ml / 1000.0
    return QahwaPlan(
        guests=guests,
        water_ml=round(water_ml, 1),
        coffee_g=round(30.0 * litres, 1),
        cardamom_g=round(15.0 * litres, 1),
        saffron_strands=max(3, round(10 * litres)),
    )


@dataclass(frozen=True)
class MatchaPlan:
    style: str
    servings: int
    matcha_g: float
    water_ml: float
    milk_ml: float
    water_temp_c: float

    def to_dict(self) -> dict:
        return asdict(self)


def matcha_plan(style: str = "latte", *, servings: int = 1) -> MatchaPlan:
    """Scale a starting-point matcha recipe.

    ``usucha`` (thin tea): 2 g matcha whisked in 70 ml water at about
    80 C. ``latte``: 4 g matcha whisked in 40 ml water, poured over
    160 ml milk. ``koicha`` (thick tea): 4 g in 40 ml, no milk.
    """
    if servings < 1:
        raise ValueError("servings must be at least 1")
    key = style.strip().lower()
    presets = {
        "usucha": (2.0, 70.0, 0.0, 80.0),
        "koicha": (4.0, 40.0, 0.0, 80.0),
        "latte": (4.0, 40.0, 160.0, 80.0),
    }
    if key not in presets:
        known = ", ".join(sorted(presets))
        raise ValueError(f"unknown matcha style {style!r}; choose one of: {known}")
    matcha, water, milk, temp = presets[key]
    return MatchaPlan(
        style=key,
        servings=servings,
        matcha_g=round(matcha * servings, 1),
        water_ml=round(water * servings, 1),
        milk_ml=round(milk * servings, 1),
        water_temp_c=temp,
    )


@dataclass(frozen=True)
class TurkishPlan:
    cups: int
    water_ml: float
    coffee_g: float
    sugar_g: float
    sweetness: str

    def to_dict(self) -> dict:
        return asdict(self)


def turkish_coffee(cups: int, *, sweetness: str = "medium") -> TurkishPlan:
    """Scale Turkish coffee by fincan count.

    Baseline per 60 ml cup: 7 g extra-fine coffee. Sugar per cup:
    ``none`` 0 g (sade), ``light`` 2 g (az sekerli), ``medium`` 4 g
    (orta), ``sweet`` 7 g (sekerli).
    """
    if cups < 1:
        raise ValueError("cups must be at least 1")
    key = sweetness.strip().lower()
    sugar_per_cup = {"none": 0.0, "light": 2.0, "medium": 4.0, "sweet": 7.0}
    if key not in sugar_per_cup:
        known = ", ".join(sorted(sugar_per_cup))
        raise ValueError(f"unknown sweetness {sweetness!r}; choose one of: {known}")
    return TurkishPlan(
        cups=cups,
        water_ml=round(60.0 * cups, 1),
        coffee_g=round(7.0 * cups, 1),
        sugar_g=round(sugar_per_cup[key] * cups, 1),
        sweetness=key,
    )
