# Contributing

Thanks for helping improve Dallah.

- Open an issue first for new brew methods or formula changes, and cite a
  source for any recipe default (ratio, temperature, grind).
- Every formula needs a unit test in `tests/`.
- Keep the library dependency-free and Python 3.10 compatible.
- Run the tests before opening a pull request:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

Recipe defaults are starting points. If your household or cafe brews
differently, that is exactly the kind of discussion issues are for.
