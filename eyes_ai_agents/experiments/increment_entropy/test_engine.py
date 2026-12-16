"""Preflight only; no full-size calibration or Noita fitting."""
from run import preflight


if __name__ == '__main__':
    print(preflight()[1]['counts'])
    print('PASS: N36 tiny-oracle/cache/replay/budget/resource checks')
