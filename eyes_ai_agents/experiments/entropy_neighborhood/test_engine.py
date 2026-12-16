"""N37tiny exact-neighborhood preflight, no full-sized diagnosis."""
from run import preflight
import check
from inputs import load


if __name__ == '__main__':
    actual = preflight()
    assert actual == check.tiny_preflight(load())
    print(actual)
    print('PASS: N37tiny complete-oracle/gauge/neighborhood/product preflight')
