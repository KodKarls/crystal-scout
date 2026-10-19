from pathlib import Path

from PyInstaller.__main__ import run

ROOT = Path(__file__).resolve().parents[1]
ENTRYPOINT = ROOT / "src" / "crystal_scout" / "main.py"


def main() -> None:
    run(
        [
            "--noconfirm",
            "--clean",
            "--windowed",
            "--onedir",
            "--name=CrystalScout",
            f"--paths={ROOT / 'src'}",
            "--collect-data=crystal_scout",
            str(ENTRYPOINT),
        ]
    )


if __name__ == "__main__":
    main()
