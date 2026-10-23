# Contributing

Before opening a pull request, run:

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run pytest
uv build
```

Rules:

- Add tests for gameplay rules and bug fixes.
- Place isolated rules in `tests/unit`, Pygame boundaries in `tests/integration`, and full-level scenarios in `tests/acceptance`.
- Keep pure gameplay rules independent of Pygame where practical.
- Keep Pygame-specific input, rendering, and application lifecycle code in `pygame_app`.
- Treat the coverage threshold as a regression guard, not a target to maximize.
- Do not commit `.venv`, `build/`, `dist/`, coverage output, or IDE files.
- Update `uv.lock` whenever dependencies change.
- Prefer small commits and pull requests with one clear purpose.
