from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from reachy_bot.reachy.listener import main


if __name__ == "__main__":
    main()
