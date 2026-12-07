# 💎 Crystal Scout

[![Polski](docs/media/flags/pl.png "Polski")](README.md) [![English](docs/media/flags/gb-active.png "English — current language")](README.en.md)

![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Pygame 2.6.1](https://img.shields.io/badge/Pygame-2.6.1-237B63)
![uv](https://img.shields.io/badge/uv-package%20manager-DE5FE9?logo=uv&logoColor=white)
![Version 0.1.0](https://img.shields.io/badge/version-0.1.0-526D82)
![MIT](https://img.shields.io/badge/license-MIT-2A9D70)

**Collect crystals. Avoid drones. Reach the exit before time runs out.**

Crystal Scout is an educational 2D sci-fi game built with Python and Pygame. It combines simple arcade gameplay with a practical approach to software architecture, automated testing and application distribution.

![Crystal Scout — gameplay in the first chamber](docs/media/gameplay.png)

*Gameplay: countdown, score, energy, crystals and a patrolling drone.*

## 🎮 Gameplay

Explore three chambers of the station: the Mining Sector, Power Station and Station Core. Collect every crystal in each chamber to unlock the exit gate. Avoid drones and keep an eye on your remaining time and energy.

- 18 crystals across the campaign, worth 10 points each (180 points in total).
- Three energy points per chamber and 1.5 seconds of invulnerability after a hit.
- Animated graphics, music and sound effects.
- Main menu, instructions, pause screen, display and audio settings, and a PL / EN-GB interface.

| Action | Controls |
| --- | --- |
| Move | `W` `A` `S` `D` |
| Pause / resume | `P` or `Esc` |
| Next chamber | `Enter` after completing a level |
| New game | `R` after winning or losing |
| Menu navigation | Arrow keys, `Enter` or mouse |

## 📥 Download the project

**Option 1 - Git** (requires Git and repository access):

```bash
git clone https://github.com/KodKarls/crystal-scout.git
cd crystal-scout
```

**Option 2 - ZIP:** [download the source code archive from GitHub](https://github.com/KodKarls/crystal-scout/archive/refs/heads/main.zip) and extract it.

In either case, run the following commands from the project root, alongside `pyproject.toml` and `uv.lock`.

## 🚀 Installation and quick start

### 1. Install uv

The project uses [uv](https://docs.astral.sh/uv/) to install Python, manage dependencies and the virtual environment, run development tools and build packages. It requires **Python 3.12.x** and uses **Pygame 2.6.1** for graphics.

**Windows (PowerShell):**

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**Linux / macOS (terminal):**

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

For other installation methods and installer details, see the [official uv documentation](https://docs.astral.sh/uv/getting-started/installation/). After installation, open a new terminal and check:

```bash
uv --version
```

### 2. Set up the environment

```bash
uv python install 3.12
uv sync --locked --no-dev
```

`uv` creates a local `.venv` and installs dependencies according to `uv.lock`. The `--locked` option prevents implicit lockfile changes, while `--no-dev` skips development tools. There is no need to create or activate a virtual environment manually or install Python using a separate installer.

### 3. Run the game

```bash
uv run --locked --no-dev crystal-scout
```

Alternatively, run it as a Python module:

```bash
uv run --locked --no-dev python -m crystal_scout
```

Open **Settings** to change the resolution, enable fullscreen mode, adjust music and sound effect volumes, or select a language using the PL / EN flags.

## 📦 Building the project

The project supports two kinds of distribution artefacts: a standard Python package and a standalone executable application. Run both commands from the project root after setting up the environment.

### Windows application (.exe)

On Windows, run the following in PowerShell:

```powershell
uv run --locked --no-dev --group build python scripts/build_executable.py
```

The build script uses **PyInstaller**, includes the game's resources and creates an application in `--windowed --onedir` mode. To launch the resulting application, run:

```powershell
.\dist\CrystalScout\CrystalScout.exe
```

**Important:** to distribute the game, archive the entire `dist/CrystalScout/` directory, not just the EXE file. It contains the files needed to run the game on a computer without Python or uv installed. PyInstaller builds for the current operating system, so the Windows version must be built on Windows.

### Python package (wheel / sdist)

```bash
uv build
```

Standard Python distribution artefacts (`.whl` and `.tar.gz`) are written to `dist/`. These are not standalone EXE applications.

## 🧪 Development, testing and code quality

Install all dependency groups if you want to develop the project, run tests or audit dependencies:

```bash
uv sync --locked --all-groups
```

| Command | Purpose |
| --- | --- |
| `uv run pytest` | Automated tests and coverage measurement |
| `uv run ruff check .` | Code linting |
| `uv run ruff format --check .` | Formatting checks |
| `uv run mypy` | Static type checking |
| `uv run --group audit pip-audit` | Dependency audit for known vulnerabilities |

Tests cover gameplay rules (`tests/unit/`), Pygame integration (`tests/integration/`) and complete chamber scenarios (`tests/acceptance/`). The minimum required coverage is 80%, with branch coverage enabled.

In a Git clone, you can also enable automatic checks before committing:

```bash
uv run pre-commit install
uv run pre-commit run --all-files
```

Project configuration and dependencies are defined in `pyproject.toml`, with resolved versions recorded in `uv.lock`. Both files should be updated together. Gameplay logic remains independent of Pygame, making it easier to test without a graphical window. For more contribution guidelines, see [CONTRIBUTING.md](CONTRIBUTING.md).

## 📸 Gallery

### Main menu

![Crystal Scout — main menu](docs/media/menu.png)

*The main menu provides access to a new game, instructions and settings.*

### Settings

![Crystal Scout — settings](docs/media/settings.png)

*Resolution, fullscreen mode, separate volume sliders and language selection.*

## 🤖 Use of artificial intelligence

The graphics and sounds used in the game, along with some of the automated tests, were generated using artificial intelligence (AI) tools. I have individually reviewed all tests, regardless of how they were created.

Nevertheless, I may have overlooked some issues. I welcome reports of any bugs or inconsistencies, as well as suggestions for improvement.

## 📄 Licence

The project code is available under the [MIT licence](LICENSE). Before redistributing the game, also verify the rights to the included graphics, music and sound effects.

---

[![Polski](docs/media/flags/pl.png "Polski")](README.md) [![English](docs/media/flags/gb-active.png "English — current language")](README.en.md)
