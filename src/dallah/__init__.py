"""Dallah: small, dependency-free coffee brewing calculations."""

from .core import (
    METHODS,
    BrewPlan,
    MatchaPlan,
    QahwaPlan,
    TurkishPlan,
    espresso_yield,
    extraction_yield,
    matcha_plan,
    pour_schedule,
    qahwa_for_guests,
    scale_recipe,
    tds_from_extraction,
    turkish_coffee,
)
from .log import (
    DEFAULT_LOG_PATH,
    BrewLogEntry,
    add_entry,
    export_csv,
    list_entries,
)
from .log import stats as brew_log_stats
from .recipes import (
    DEFAULT_RECIPES_PATH,
    SavedRecipe,
    delete_recipe,
    get_recipe,
    list_recipes,
    save_recipe,
)
from .recipes import scale_recipe as scale_saved_recipe

__version__ = "0.4.0"

__all__ = [
    "DEFAULT_LOG_PATH",
    "DEFAULT_RECIPES_PATH",
    "METHODS",
    "BrewLogEntry",
    "BrewPlan",
    "MatchaPlan",
    "QahwaPlan",
    "SavedRecipe",
    "TurkishPlan",
    "__version__",
    "add_entry",
    "delete_recipe",
    "brew_log_stats",
    "espresso_yield",
    "export_csv",
    "get_recipe",
    "extraction_yield",
    "list_entries",
    "list_recipes",
    "matcha_plan",
    "pour_schedule",
    "qahwa_for_guests",
    "save_recipe",
    "scale_recipe",
    "scale_saved_recipe",
    "tds_from_extraction",
    "turkish_coffee",
]
