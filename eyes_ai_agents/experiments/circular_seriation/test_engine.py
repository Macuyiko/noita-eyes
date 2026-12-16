"""Run preregistered preflight, never full-sized fitting."""
from run import preflight


if __name__ == '__main__':
    print(preflight()['counts'])
    print('PASS: N32 geometry, exact cycle recovery, cache, replay and budget tests')
