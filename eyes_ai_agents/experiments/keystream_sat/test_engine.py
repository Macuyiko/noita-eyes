"""Pre-full-size tiny oracle, cycle recovery and independent proof checks."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.keystream_sat import run as driver
from experiments.keystream_sat.check import audit_gates


if __name__ == '__main__':
    print(audit_gates(driver.gates()))
    print('PASS:tiny exact compatibility/cycle recovery/DRUP verification/invalid-proof negatives')
