# Contributing

Before opening a pull request, run:

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy src
uv run pytest
uv build
```

Rules:

- Add tests for gameplay rules and bug fixes.
- Keep pure rules independent of Pygame where practical.
- Do not commit `.venv`, `build/`, `dist/`, coverage output, or IDE files.
- Update `uv.lock` whenever dependencies change.
- Prefer small commits and pull requests with one clear purpose.
