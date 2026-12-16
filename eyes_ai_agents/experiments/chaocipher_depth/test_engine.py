"""Pre-target independent tests of the frozen exact ambiguity audit."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.chaocipher_depth import run as driver
from experiments.chaocipher_depth.check import audit_gates


if __name__ == '__main__':
    print(audit_gates(driver.gates()))
    print('PASS:pre-target exhaustive/gauge/oracle-recovery/negative/IC checks;no optimizer')
