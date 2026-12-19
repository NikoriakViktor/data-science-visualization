"""Додає теку застосунку в sys.path, щоб тести бачили data, figures, app і step_*."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
