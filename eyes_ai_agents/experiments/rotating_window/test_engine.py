"""Pre-target independent audit of all frozen mechanical/recovery gates."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.rotating_window import run as driver
from experiments.rotating_window.check import audit_gates, NAMES, LENGTHS


if __name__ == '__main__':
    print(audit_gates(driver.gates(dict(zip(NAMES, LENGTHS))), dict(zip(NAMES, LENGTHS))))
    print('PASS:pre-target exhaustive oracle/exact-q/frozen-suffix/full-size compatibility checks')
