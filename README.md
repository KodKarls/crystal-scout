# 💎 Crystal Scout - Kryształowy Zwiadowca

[![Polski](docs/media/flags/pl-active.png "Polski — aktualny język")](README.md) [![English](docs/media/flags/gb.png "English")](README.en.md)

![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Pygame 2.6.1](https://img.shields.io/badge/Pygame-2.6.1-237B63)
![uv](https://img.shields.io/badge/uv-package%20manager-DE5FE9?logo=uv&logoColor=white)
![Version 0.1.0](https://img.shields.io/badge/version-0.1.0-526D82)
![MIT](https://img.shields.io/badge/license-MIT-2A9D70)

**Zbieraj kryształy. Unikaj dronów. Dotrzyj do wyjścia, zanim skończy się czas.**

Crystal Scout to edukacyjna gra 2D w stylistyce science fiction, stworzona w Pythonie z wykorzystaniem Pygame. Projekt łączy prostą rozgrywkę zręcznościową z praktycznym podejściem do architektury, automatycznego testowania i dystrybucji aplikacji.

![Crystal Scout — rozgrywka w pierwszej komnacie](docs/media/gameplay.png)

*Rozgrywka: licznik czasu, wynik, energia, kryształy i patrolujący dron.*

## 🎮 Rozgrywka

Przemierz trzy komnaty stacji: Sektor wydobywczy, Stację zasilania i Rdzeń stacji. Zbierz wszystkie kryształy w każdej komnacie, aby otworzyć bramę wyjściową. Unikaj dronów i pilnuj czasu oraz energii.

- 18 kryształów w kampanii, po 10 punktów za każdy (łącznie 180 punktów).
- Trzy punkty energii na komnatę i 1,5 sekundy odporności po trafieniu.
- Animowana grafika, muzyka i efekty dźwiękowe.
- Menu, instrukcja, pauza, ustawienia obrazu i dźwięku oraz interfejs PL / EN-GB.

| Działanie | Sterowanie |
| --- | --- |
| Ruch | `W` `A` `S` `D` |
| Pauza / wznowienie | `P` lub `Esc` |
| Następna komnata | `Enter` po ukończeniu poziomu |
| Nowa gra | `R` po wygranej lub przegranej |
| Obsługa menu | Strzałki, `Enter` lub mysz |

## 📥 Pobranie projektu

**Opcja 1 - Git** (wymaga zainstalowanego Gita i dostępu do repozytorium):

```bash
git clone https://github.com/KodKarls/crystal-scout.git
cd crystal-scout
```

**Opcja 2 - ZIP:** [pobierz archiwum kodu źródłowego z GitHuba](https://github.com/KodKarls/crystal-scout/archive/refs/heads/main.zip) i rozpakuj je.

W obu przypadkach dalsze polecenia wykonuj w głównym katalogu projektu, obok `pyproject.toml` i `uv.lock`.

## 🚀 Instalacja i uruchomienie

### 1. Zainstaluj uv

Projekt wykorzystuje [uv](https://docs.astral.sh/uv/) do instalacji Pythona, zarządzania zależnościami, środowiskiem wirtualnym, uruchamiania narzędzi i budowania paczek. Wymagana wersja Pythona to **3.12.x**, a biblioteka graficzna to **Pygame 2.6.1**.

**Windows (PowerShell):**

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**Linux / macOS (terminal):**

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Inne metody i opis instalatora: [oficjalna dokumentacja uv](https://docs.astral.sh/uv/getting-started/installation/). Po instalacji otwórz nowy terminal i sprawdź:

```bash
uv --version
```

### 2. Przygotuj środowisko

```bash
uv python install 3.12
uv sync --locked --no-dev
```

`uv` tworzy lokalne środowisko `.venv` i instaluje zależności zgodnie z `uv.lock`. Opcja `--locked` zapobiega niejawnej zmianie pliku blokady, a `--no-dev` pomija narzędzia programistyczne. Nie trzeba ręcznie tworzyć ani aktywować środowiska lub instalować Pythona osobnym instalatorem.

### 3. Uruchom grę

```bash
uv run --locked --no-dev crystal-scout
```

Alternatywnie, jako moduł Pythona:

```bash
uv run --locked --no-dev python -m crystal_scout
```

W menu **Ustawienia** możesz zmienić rozdzielczość, włączyć pełny ekran, ustawić głośność muzyki i efektów oraz wybrać język za pomocą flag PL / EN.

## 📦 Budowanie projektu

Projekt obsługuje dwa rodzaje artefaktów: standardową paczkę Pythona oraz aplikację wykonywalną. Oba polecenia uruchamiaj w głównym katalogu projektu po przygotowaniu środowiska.

### Aplikacja Windows (.exe)

Na komputerze z systemem Windows uruchom w PowerShell:

```powershell
uv run --locked --no-dev --group build python scripts/build_executable.py
```

Skrypt korzysta z **PyInstaller**, dołącza zasoby gry i buduje aplikację w trybie `--windowed --onedir`. Gotowy program uruchomisz poleceniem:

```powershell
.\dist\CrystalScout\CrystalScout.exe
```

**Ważne:** do udostępnienia gry spakuj cały katalog `dist/CrystalScout/`, nie sam plik EXE. Zawiera on pliki niezbędne do uruchomienia gry na komputerze bez zainstalowanego Pythona i uv. PyInstaller buduje dla bieżącego systemu operacyjnego, dlatego wersję Windows należy przygotować na Windows.

### Paczka Pythona (wheel / sdist)

```bash
uv build
```

Standardowe artefakty dystrybucyjne `.whl` i `.tar.gz` trafią do `dist/`. Nie są one samodzielnymi aplikacjami EXE.

## 🧪 Rozwój, testy i jakość kodu

Zainstaluj wszystkie grupy zależności, jeśli chcesz rozwijać projekt, uruchamiać testy lub wykonywać audyt:

```bash
uv sync --locked --all-groups
```

| Polecenie | Zastosowanie |
| --- | --- |
| `uv run pytest` | Testy automatyczne i pomiar pokrycia |
| `uv run ruff check .` | Analiza jakości kodu |
| `uv run ruff format --check .` | Sprawdzenie formatowania |
| `uv run mypy` | Statyczna kontrola typów |
| `uv run --group audit pip-audit` | Audyt zależności pod kątem znanych podatności |

Testy obejmują reguły gry (`tests/unit/`), integrację z Pygame (`tests/integration/`) i scenariusze całych komnat (`tests/acceptance/`). Minimalne wymagane pokrycie wynosi 80%; pomiar uwzględnia również rozgałęzienia kodu (branch coverage).

W kopii sklonowanej przez Git możesz dodatkowo włączyć automatyczne kontrole przed commitem:

```bash
uv run pre-commit install
uv run pre-commit run --all-files
```

Konfiguracja projektu i jego zależności znajduje się w `pyproject.toml`, a rozwiązane wersje w `uv.lock`. Oba pliki należy aktualizować razem. Logika rozgrywki pozostaje niezależna od Pygame, co ułatwia testowanie bez okna graficznego. Więcej zasad współpracy: [CONTRIBUTING.md](CONTRIBUTING.md).

## 📸 Galeria

### Menu główne

![Crystal Scout — menu główne](docs/media/menu.png)

*Ekran startowy z dostępem do nowej gry, instrukcji i ustawień.*

### Ustawienia

![Crystal Scout — ustawienia](docs/media/settings.png)

*Rozdzielczość, tryb pełnoekranowy, niezależne suwaki głośności i wybór języka.*

## 🤖 Wykorzystanie sztucznej inteligencji

Grafiki i dźwięki wykorzystane w grze oraz część testów automatycznych zostały wygenerowane przy użyciu narzędzi sztucznej inteligencji (AI). Wszystkie testy - niezależnie od sposobu ich powstania - zostały przeze mnie indywidualnie przejrzane.

Mimo to mogłem przeoczyć pewne niedociągnięcia. Zachęcam do zgłaszania zauważonych błędów, nieścisłości oraz propozycji usprawnień.

## 📄 Licencja

Kod projektu jest udostępniany na warunkach [licencji MIT](LICENSE). Przed dalszą dystrybucją sprawdź również prawa do dołączonych grafik, muzyki i dźwięków.

---

[![Polski](docs/media/flags/pl-active.png "Polski — aktualny język")](README.md) [![English](docs/media/flags/gb.png "English")](README.en.md)
