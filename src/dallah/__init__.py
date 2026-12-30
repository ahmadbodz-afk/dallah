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

__version__ = "0.3.0"

__all__ = [
    "DEFAULT_LOG_PATH",
    "METHODS",
    "BrewLogEntry",
    "BrewPlan",
    "MatchaPlan",
    "QahwaPlan",
    "TurkishPlan",
    "__version__",
    "add_entry",
    "brew_log_stats",
    "espresso_yield",
    "export_csv",
    "extraction_yield",
    "list_entries",
    "matcha_plan",
    "pour_schedule",
    "qahwa_for_guests",
    "scale_recipe",
    "tds_from_extraction",
    "turkish_coffee",
]
