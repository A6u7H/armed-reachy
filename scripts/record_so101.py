from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from reachy_bot.so101.datasets import record_main


if __name__ == "__main__":
    record_main()
