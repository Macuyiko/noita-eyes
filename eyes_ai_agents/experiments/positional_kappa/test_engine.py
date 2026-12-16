"""Preflight only; no full-sized Noita statistic or calibration plants."""
from run import preflight


if __name__ == '__main__':
    print(preflight()[3])
    print('PASS: N33 allocation/count/identity and frozen resource-length gates')
