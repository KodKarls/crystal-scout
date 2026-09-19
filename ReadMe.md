# Crystal Scout

Projekt edukacyjny wykonany z użyciem **Pythona 3.12** i biblioteki **Pygame 2.6.1**.

## Wymagania

- `uv`
- Python `>=3.12,<3.13`

Nie musisz osobno tworzyć ani aktywować `venv`. `uv` utworzy lokalne środowisko `.venv` w katalogu projektu i będzie go używać automatycznie.

## Pierwsze uruchomienie

Po sklonowaniu lub rozpakowaniu projektu otwórz terminal w katalogu zawierającym `pyproject.toml` i wykonaj:

```powershell
uv sync --all-groups
uv run pre-commit install
```

`uv sync --all-groups` instaluje zależności aplikacji oraz grupy narzędzi developerskich, build i audit zgodnie z `pyproject.toml` oraz `uv.lock`.

Sprawdzenie wersji Pythona używanej przez projekt:

```powershell
uv run python --version
```

## Uruchamianie gry

Najprościej przez skrypt zdefiniowany w `pyproject.toml`:

```powershell
uv run crystal-scout
```

Możesz też uruchomić pakiet jako moduł:

```powershell
uv run python -m crystal_scout
```

Obie drogi prowadzą ostatecznie do funkcji `main()` z `src/crystal_scout/main.py`.

## Najważniejsze polecenia

```powershell
uv run crystal-scout
uv run pytest
uv run ruff check .
uv run ruff format .
uv run mypy
uv build
uv run --group build python scripts/build_executable.py
uv run --group audit pip-audit
```

Znaczenie poleceń:

- `uv run crystal-scout` - uruchamia grę.
- `uv run pytest` - uruchamia testy oraz raport coverage.
- `uv run ruff check .` - sprawdza kod statycznie pod kątem błędów i reguł stylu.
- `uv run ruff format .` - formatuje kod.
- `uv run mypy` - sprawdza typy w `src`, `tests` i `scripts`.
- `uv build` - buduje paczkę Pythona: wheel i sdist.
- `uv run --group build python scripts/build_executable.py` - buduje aplikację przez PyInstaller.
- `uv run --group audit pip-audit` - sprawdza znane podatności w zależnościach.

## Struktura projektu

```text
Crystal_Scout/
├── src/
│   └── crystal_scout/
│       ├── __init__.py
│       ├── __main__.py
│       ├── main.py
│       ├── ...
│       └── ...
├── tests/
│   ├── conftest.py
│   ├── unit/
│   │   └── ...
│   └── integration/
│       └── ...
├── scripts/
│   └── build_executable.py
├── .editorconfig
├── .gitignore
├── .pre-commit-config.yaml
├── .python-version
├── Contributing.md
├── pyproject.toml
├── uv.lock
└── ReadMe.md
```

### `src/crystal_scout/`

Kod właściwej aplikacji znajduje się w katalogu `src`. Taki układ oddziela kod pakietu od plików repozytorium i pomaga wychwytywać przypadkowe importy działające tylko dlatego, że uruchamiamy program z katalogu projektu.

### Dlaczego są `main.py` i `__main__.py`?

To dwa różne zadania, mimo podobnej nazwy:

- `main.py` zawiera funkcję `main()` i może być wskazany jako entry point aplikacji.
- `__main__.py` jest specjalnym plikiem Pythona uruchamianym przy `python -m crystal_scout` i tylko deleguje wykonanie do `main()`.

Dzięki temu logika startu aplikacji nie jest duplikowana.

## Testy

Testy są rozdzielone na dwie kategorie.

### Unit tests

Katalog:

```text
tests/unit/
```

Tutaj trafiają małe, szybkie testy pojedynczych fragmentów naszej logiki.
Unit test powinien w miarę możliwości izolować testowany fragment od reszty systemu.

### Integration tests

Katalog:

```text
tests/integration/
```

Tutaj sprawdzamy współpracę kilku elementów naraz.

`tests/conftest.py` ustawia sterowniki SDL `dummy`, dzięki czemu testy Pygame mogą działać bez fizycznego okna i urządzenia audio.

## Coverage

Coverage jest już podłączone do `pytest` w `pyproject.toml`, dlatego zwykłe:

```powershell
uv run pytest
```

uruchamia również pomiar pokrycia kodu wraz z branch coverage i pokazuje brakujące linie w terminalu.

Na tym etapie coverage traktujemy jako informację pomocniczą, a nie cel sam w sobie. Testujemy istniejące zachowanie projektu zamiast sztucznie podnosić procent testami bez wartości.

## Ruff, mypy i pre-commit

Projekt korzysta z trzech podstawowych kontroli jakości:

- **Ruff** - linting i formatowanie.
- **mypy** - statyczne sprawdzanie typów.
- **pre-commit** - automatyczne uruchamianie kontroli przed utworzeniem commita.

Po jednorazowym wykonaniu:

```powershell
uv run pre-commit install
```

Git będzie przed commitem uruchamiał skonfigurowane hooki Ruff i mypy.

Wszystkie hooki można uruchomić ręcznie dla całego repozytorium:

```powershell
uv run pre-commit run --all-files
```

## Zarządzanie zależnościami przez uv

Zależności projektu zapisujemy w `pyproject.toml`, a dokładnie rozwiązane wersje w `uv.lock`.

Przykłady:

```powershell
uv add nazwa-pakietu
uv add --dev nazwa-pakietu
uv lock --upgrade
uv sync
```

Po zmianie zależności commitujemy zarówno `pyproject.toml`, jak i `uv.lock`.

`.venv` jest lokalnym środowiskiem tego projektu. Nie jest wspólne dla innych projektów i nie powinno być commitowane do repozytorium.

## Budowanie projektu

W projekcie występują dwa różne rodzaje buildu.

### Paczka Pythona

```powershell
uv build
```

Polecenie tworzy standardowe artefakty dystrybucyjne Pythona w katalogu `dist/`:

- wheel (`.whl`),
- source distribution (`.tar.gz`).

Służy to do sprawdzenia i dystrybucji projektu jako pakietu Pythona.

### Aplikacja wykonywalna

```powershell
uv run --group build python scripts/build_executable.py
```

Skrypt używa PyInstaller i jako punkt startowy wskazuje:

```text
src/crystal_scout/main.py
```

Aktualna konfiguracja używa `--onedir` i `--windowed`, więc wynik jest katalogiem aplikacji bez konsoli. PyInstaller tworzy również katalog roboczy `build/` oraz wynik w `dist/`.

PyInstaller nie jest cross-compilerem. Windowsowy `.exe` budujemy na Windowsie, wersję dla macOS na macOS, a wersję linuksową na Linuxie.

## Zależności od Pygame

Na obecnym, bardzo wczesnym etapie projektu `Game` bezpośrednio korzysta z Pygame i jest to świadomie proste rozwiązanie.

Wraz z rozwojem gry warto utrzymywać zasadę: kod odpowiedzialny za okno, zdarzenia, rysowanie i obiekty Pygame może zależeć od Pygame, natomiast reguły, które da się zapisać jako zwykłą logikę Pythona, powinny być od niego oddzielane. Dzięki temu późniejsze unit testy pozostają szybkie i proste.

Nie tworzymy jednak dodatkowych warstw, klas ani modułów, dopóki nie pojawi się rzeczywista mechanika, która ich potrzebuje.
