# Changelog

## 0.4.0 — 2026-12-30

- Saved recipes: `dallah recipe save/list/show/scale/delete`, stored as
  JSON in `~/.dallah/recipes.json` (overridable with `--file`), with
  computed ratio, optional temperature/grind/notes, overwrite guard,
  and scaling to a target water amount or dose.
- Library API: `save_recipe`, `get_recipe`, `list_recipes`,
  `delete_recipe`, `scale_saved_recipe`, and `SavedRecipe`.

## 0.3.0 — 2026-12-30

- Brew log: `dallah log add/list/stats/export`, stored as JSON Lines in
  `~/.dallah/brews.jsonl` (overridable with `--file`), with computed
  ratio, 1-5 ratings, per-method stats, and CSV export.
- Library API: `add_entry`, `list_entries`, `brew_log_stats`,
  `export_csv`, and `BrewLogEntry`.

## 0.2.0 — 2026-12-30

- Matcha scaling (usucha, koicha, latte) in the library, CLI, and web page.
- Turkish coffee scaling by cup count and sweetness level.

## 0.1.0 — unreleased

- Filter recipe scaling for V60, Chemex, French press, AeroPress,
  cold brew, and moka pot.
- Espresso yield, extraction yield, and TDS conversion.
- Bloom + pour schedules with cumulative scale targets.
- Saudi qahwa scaling by guest count.
- CLI with `--json` output on every command.
- Bilingual (English/Arabic) web calculator in `docs/`, same formulas.
