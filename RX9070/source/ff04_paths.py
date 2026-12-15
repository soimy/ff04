"""Project data and generated files, independent of the working directory."""
import os
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
ORIGINAL = PROJECT.parent / 'original'
OUTPUT = Path(os.getenv('RX_OUTPUT') or PROJECT).expanduser().resolve()
CAD = OUTPUT / 'cad'
STEP = OUTPUT / 'step'
CHECKS = OUTPUT / 'checks'
PRINT = OUTPUT / 'print'
