"""Frozen preflight only; no full candidate or recovery fitting."""
from run import preflight


if __name__ == '__main__':
    print(preflight()[1]['counts'])
    print('PASS: N34 mechanics/cache/replay/budget/resource preflight')
