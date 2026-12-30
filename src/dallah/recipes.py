"""Saved brew recipes: one JSON file you can read, share, or delete.

Recipes live in ``~/.dallah/recipes.json`` by default, keyed by a
short name (``my-v60``, ``house-espresso`` ...). Pass ``path=`` to
any function to use a different file — handy for tests, or for
keeping one recipe book per cafe.
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_RECIPES_PATH = Path.home() / ".dallah" / "recipes.json"

_NAME_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")


@dataclass(frozen=True)
class SavedRecipe:
    name: str
    method: str
    dose_g: float
    water_ml: float
    ratio: float
    water_temp_c: float | None = None
    grind: str = ""
    notes: str = ""
    created: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


def _resolve(path: str | Path | None) -> Path:
    return Path(path).expanduser() if path is not None else DEFAULT_RECIPES_PATH


def _normalise_name(name: str) -> str:
    slug = name.strip().lower().replace(" ", "-")
    if not _NAME_RE.match(slug):
        raise ValueError(
            "recipe name must use letters, numbers, hyphens, or underscores"
        )
    return slug


def _positive(name: str, value: float) -> float:
    if value is None or value <= 0:
        raise ValueError(f"{name} must be greater than zero")
    return float(value)


def _load(path: str | Path | None) -> dict[str, SavedRecipe]:
    store = _resolve(path)
    if not store.exists():
        return {}
    try:
        raw = json.loads(store.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return {}
    if not isinstance(raw, dict):
        return {}
    recipes = {}
    for key, value in raw.items():
        recipe = _recipe_from(key, value)
        if recipe is not None:
            recipes[recipe.name] = recipe
    return recipes


def _recipe_from(key: object, raw: object) -> SavedRecipe | None:
    if not isinstance(raw, dict):
        return None
    try:
        dose = float(raw["dose_g"])
        water = float(raw["water_ml"])
        if dose <= 0 or water <= 0:
            return None
        return SavedRecipe(
            name=_normalise_name(str(raw.get("name", key))),
            method=str(raw["method"]).strip().lower(),
            dose_g=dose,
            water_ml=water,
            ratio=round(water / dose, 2),
            water_temp_c=(
                float(raw["water_temp_c"]) if raw.get("water_temp_c") is not None else None
            ),
            grind=str(raw.get("grind", "")),
            notes=str(raw.get("notes", "")),
            created=str(raw.get("created", "")),
        )
    except (KeyError, TypeError, ValueError):
        return None


def _store(recipes: dict[str, SavedRecipe], path: str | Path | None) -> None:
    store = _resolve(path)
    store.parent.mkdir(parents=True, exist_ok=True)
    payload = {name: recipe.to_dict() for name, recipe in sorted(recipes.items())}
    store.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def save_recipe(
    name: str,
    method: str,
    *,
    dose_g: float,
    water_ml: float,
    water_temp_c: float | None = None,
    grind: str = "",
    notes: str = "",
    overwrite: bool = False,
    path: str | Path | None = None,
) -> SavedRecipe:
    """Save a named recipe and return it.

    ``name`` is normalised to a slug (``My V60`` -> ``my-v60``).
    Saving over an existing name raises unless ``overwrite=True``.
    """
    slug = _normalise_name(name)
    method_name = method.strip().lower()
    if not method_name:
        raise ValueError("method must not be empty")
    dose = _positive("dose_g", dose_g)
    water = _positive("water_ml", water_ml)
    temp = _positive("water_temp_c", water_temp_c) if water_temp_c is not None else None

    recipes = _load(path)
    if slug in recipes and not overwrite:
        raise ValueError(
            f"recipe {slug!r} already exists; pass overwrite=True to replace it"
        )
    recipe = SavedRecipe(
        name=slug,
        method=method_name,
        dose_g=dose,
        water_ml=water,
        ratio=round(water / dose, 2),
        water_temp_c=temp,
        grind=grind.strip(),
        notes=notes.strip(),
        created=datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
    )
    recipes[slug] = recipe
    _store(recipes, path)
    return recipe


def get_recipe(name: str, *, path: str | Path | None = None) -> SavedRecipe:
    """Return the named recipe, or raise ``ValueError`` if it is missing."""
    slug = _normalise_name(name)
    recipes = _load(path)
    if slug not in recipes:
        raise ValueError(f"no saved recipe named {slug!r}")
    return recipes[slug]


def list_recipes(*, path: str | Path | None = None) -> list[SavedRecipe]:
    """Return all saved recipes sorted by name; a missing file reads empty."""
    recipes = _load(path)
    return [recipes[name] for name in sorted(recipes)]


def delete_recipe(name: str, *, path: str | Path | None = None) -> SavedRecipe:
    """Delete the named recipe and return it; missing names raise."""
    slug = _normalise_name(name)
    recipes = _load(path)
    if slug not in recipes:
        raise ValueError(f"no saved recipe named {slug!r}")
    removed = recipes.pop(slug)
    _store(recipes, path)
    return removed


def scale_recipe(
    name: str,
    *,
    target_water_ml: float | None = None,
    target_dose_g: float | None = None,
    path: str | Path | None = None,
) -> dict:
    """Scale a saved recipe to a new water amount or dose, keeping its ratio.

    Exactly one of ``target_water_ml`` / ``target_dose_g`` is required.
    """
    if (target_water_ml is None) == (target_dose_g is None):
        raise ValueError("give exactly one of target_water_ml or target_dose_g")
    recipe = get_recipe(name, path=path)
    if target_water_ml is not None:
        water = _positive("target_water_ml", target_water_ml)
        dose = round(water / recipe.ratio, 2)
    else:
        dose = _positive("target_dose_g", target_dose_g)  # type: ignore[arg-type]
        water = round(dose * recipe.ratio, 2)
    return {
        "name": recipe.name,
        "method": recipe.method,
        "dose_g": dose,
        "water_ml": water,
        "ratio": recipe.ratio,
        "water_temp_c": recipe.water_temp_c,
        "grind": recipe.grind,
        "notes": recipe.notes,
    }
