from __future__ import annotations

from pathlib import Path
from runpy import run_path


def main() -> None:
    script_path = Path(__file__).with_name("etl") / "generate_data.py"
    run_path(str(script_path), run_name="__main__")


if __name__ == "__main__":
    main()

