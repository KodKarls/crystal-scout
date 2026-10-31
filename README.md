# Crystal Scout

Projekt edukacyjny gry wykonanej z użyciem **Pythona 3.12** i **Pygame**.

Celem repozytorium jest nie tylko rozwijanie samej gry, ale również utrzymanie czytelnej struktury projektu, automatycznych testów i podstawowych narzędzi kontroli jakości.

## Wymagania

- `uv`
- Python `>=3.12,<3.13`

Projekt korzysta z `uv` do zarządzania środowiskiem, zależnościami oraz uruchamiania narzędzi developerskich.

Nie ma potrzeby ręcznego tworzenia ani aktywowania środowiska `venv`. `uv` utworzy i będzie zarządzał lokalnym środowiskiem `.venv`.

## Pierwsze uruchomienie

Po sklonowaniu lub rozpakowaniu projektu uruchom w jego głównym katalogu:

```powershell
uv sync --all-groups
uv run pre-commit install
```

Pierwsze polecenie synchronizuje środowisko zgodnie z `pyproject.toml` i `uv.lock`.

Drugie instaluje hooki Git używane przez projekt.

Wersję Pythona używaną przez środowisko można sprawdzić poleceniem:

```powershell
uv run python --version
```

## Uruchamianie gry

Grę można uruchomić przez zdefiniowany entry point:

```powershell
uv run crystal-scout
```

Alternatywnie pakiet można uruchomić jako moduł:

```powershell
uv run python -m crystal_scout
```

## Język interfejsu (PL / EN-GB)

W menu **Ustawienia** wybierz flagę Polski lub Wielkiej Brytanii. Możesz kliknąć flagę
myszą albo zaznaczyć wiersz **Język / Language** strzałkami góra/dół i przełączać
język strzałkami lewo/prawo.


## Najważniejsze polecenia

Uruchomienie testów:

```powershell
uv run pytest
```

Sprawdzenie kodu przez Ruff:

```powershell
uv run ruff check .
```

Sprawdzenie formatowania:

```powershell
uv run ruff format --check .
```

Automatyczne formatowanie:

```powershell
uv run ruff format .
```

Sprawdzenie typów:

```powershell
uv run mypy
```

Uruchomienie wszystkich hooków pre-commit:

```powershell
uv run pre-commit run --all-files
```

Budowa paczki Pythona:

```powershell
uv build
```

Budowa aplikacji wykonywalnej:

```powershell
uv run --group build python scripts/build_executable.py
```

Audyt zależności:

```powershell
uv run --group audit pip-audit
```

## Architektura

Projekt rozwijany jest z naciskiem na oddzielanie **logiki gry** od kodu zależnego od **Pygame**.

Mechaniki takie jak ruch, kolizje, stan świata czy zasady rozgrywki powinny w miarę możliwości pozostać niezależne od biblioteki odpowiedzialnej za okno, renderowanie i urządzenia wejściowe.

Pygame pełni przede wszystkim rolę warstwy odpowiedzialnej za:

- obsługę aplikacji i jej cyklu życia,
- wejście użytkownika,
- renderowanie,
- prezentację stanu gry.

Takie podejście ułatwia testowanie mechanik bez konieczności uruchamiania całego środowiska graficznego oraz ogranicza zależność logiki gry od konkretnego frameworka.

Architektura może ewoluować wraz z rozwojem projektu. Nowe abstrakcje powinny pojawiać się wtedy, gdy wynikają z rzeczywistej potrzeby, a nie wyłącznie z przewidywania przyszłych funkcjonalności.

## Testy

Projekt wykorzystuje `pytest`.

Testy są podzielone według tego, jaki rodzaj zachowania weryfikują:

- `tests/unit/` - pojedyncze reguły rozgrywki i funkcje pomocnicze, bez Pygame,
- `tests/integration/` - współpraca aplikacji, renderera, zasobów i wejścia z Pygame,
- `tests/acceptance/` - scenariusze gotowych poziomów, ich geometria, balans i możliwe trasy.

Test scenariuszowy może działać bez okna Pygame, ale nadal należy do `acceptance`,
jeżeli weryfikuje wymaganie dotyczące całej mapy zamiast jednej reguły.
Nie tworzymy osobnego katalogu `smoke`; przyszły pełny przebieg kampanii również będzie
scenariuszem akceptacyjnym.

Testy uruchamiane są poleceniem:

```powershell
uv run pytest
```

## Coverage

Coverage jest mierzone automatycznie podczas uruchamiania testów.

Projekt wykorzystuje również **branch coverage**, dzięki czemu pomiar uwzględnia nie tylko wykonanie poszczególnych linii kodu, ale również różne ścieżki wykonania.

Minimalny wymagany poziom coverage wynosi:

```text
80%
```

Próg ten jest zabezpieczeniem przed znaczącym pogorszeniem pokrycia testami podczas dalszego rozwoju projektu.

Nie traktujemy 100% coverage jako celu samego w sobie. Ważniejsze jest testowanie istotnych zachowań, przypadków brzegowych i potencjalnych regresji niż tworzenie testów wyłącznie dla podniesienia statystyki.

Jeżeli całkowite coverage spadnie poniżej ustalonego progu, `pytest` zakończy się błędem.

## Kontrola jakości

Projekt korzysta z kilku uzupełniających się narzędzi:

- **Ruff** - linting i formatowanie kodu,
- **mypy** - statyczne sprawdzanie typów,
- **pytest** - testy automatyczne,
- **pytest-cov** - pomiar coverage,
- **pre-commit** - automatyczne uruchamianie wybranych kontroli przed commitem.

Przed utworzeniem większego commita warto uruchomić:

```powershell
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run pytest
```

Pełny zestaw hooków można również sprawdzić ręcznie:

```powershell
uv run pre-commit run --all-files
```

## Zarządzanie zależnościami

Zależności projektu są definiowane w `pyproject.toml`.

Dokładnie rozwiązane wersje znajdują się w `uv.lock`, dzięki czemu środowisko można odtworzyć w powtarzalny sposób.

Przykładowe polecenia:

```powershell
uv add nazwa-pakietu
uv add --dev nazwa-pakietu
uv sync
```

Po zmianie zależności należy commitować zarówno odpowiednie zmiany w `pyproject.toml`, jak i zaktualizowany `uv.lock`.

Lokalne środowisko `.venv` nie powinno być dodawane do repozytorium.

## Budowanie projektu

Projekt obsługuje dwa rodzaje buildu.

### Paczka Pythona

```powershell
uv build
```

Polecenie tworzy standardowe artefakty dystrybucyjne Pythona w katalogu `dist/`.

### Aplikacja wykonywalna

```powershell
uv run --group build python scripts/build_executable.py
```

Do przygotowania wersji wykonywalnej wykorzystywany jest **PyInstaller**.

PyInstaller buduje aplikację dla systemu, na którym jest uruchamiany. Nie jest cross-compilerem, dlatego przykładowo wersję Windows należy budować w środowisku Windows.

## Rozwój projektu

Przy dodawaniu nowych funkcjonalności warto trzymać się kilku podstawowych zasad:

- logikę gry utrzymywać możliwie niezależnie od Pygame,
- dodawać testy razem z nowymi zachowaniami i poprawkami błędów,
- nie tworzyć abstrakcji bez konkretnej potrzeby,
- utrzymywać małe i spójne commity,
- uruchamiać narzędzia kontroli jakości przed commitem,
- aktualizować dokumentację wtedy, gdy zmienia się sposób uruchamiania, budowania lub rozwijania projektu.

Szczegółowa struktura kodu może zmieniać się wraz z rozwojem gry. README opisuje przede wszystkim stabilne zasady i sposób pracy z projektem, a nie aktualny układ implementacji.
