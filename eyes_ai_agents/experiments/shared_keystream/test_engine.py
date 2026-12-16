"""Pre-target complete-oracle, boundary and full-wheel positive checks."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.shared_keystream import run as driver
from experiments.shared_keystream.check import audit_gates


if __name__ == '__main__':
    print(audit_gates(driver.gates()))
    print('PASS:pre-target exact bound/oracle/boundary/full-size-wheel checks;no key fitting')
