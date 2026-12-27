import argparse
import random

from .linear import LEVELS
from .terminal import run

parser = argparse.ArgumentParser(prog="mathprep", description="Practice solving linear equations.")
parser.add_argument("level", nargs="?", type=int, choices=LEVELS, default=1, help="1 to 3 (default: 1)")
try:
    run(ask=input, say=print, level=parser.parse_args().level, rng=random.Random())
except (EOFError, KeyboardInterrupt):
    print()
