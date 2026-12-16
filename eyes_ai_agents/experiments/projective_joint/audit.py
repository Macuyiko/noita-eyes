"""Replay frozen solutions on raw cells and compare unforced map entries."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ROWS = json.loads((ROOT / "data/corpus.json").read_bytes())["full"]
COPIES = (("E2", 45), ("E2", 80), ("W1", 40), ("W1", 70))


def action(frame):
    def determinant(p, q):
        return (p[0]*q[1] - p[1]*q[0]) % 83

    points = [(i, 1) for i in range(83)] + [(1, 0)]
    u, v, w = [points[x] for x in frame]
    assert determinant(u, v) and determinant(u, w) and determinant(v, w)
    left, right = determinant(w, v), determinant(u, w)
    out = []
    for x, y in points:
        image = tuple(x*left*a + y*right*b for a, b in zip(u, v))
        matches = [i for i, q in enumerate(points) if determinant(q, image) == 0]
        assert len(matches) == 1
        out.extend(matches)
    assert len(set(out)) == 84
    return out


def replay(gap, prefix="result"):
    witness = json.loads((HERE / f"{prefix}_{gap}.json").read_bytes())
    coord = {int(x): y for x, y in witness["coordinates"].items()}
    labels = {y: x for x, y in coord.items()}
    assert len(labels) == len(coord) == 55
    assert all(0 <= y < 84 for y in labels)
    actions = list(map(action, witness["frames"]))
    known = set()
    for k in range(24):
        a, *others = [ROWS[n][s+k+2*(n=="W1" and k>=gap)] for n,s in COPIES]
        for j, b in enumerate(others):
            assert actions[j][coord[a]] == coord[b]
            known.add((j, a))
    assert len(known) == 57
    predictions = {(j, a): labels[op[x]] for j, op in enumerate(actions)
                   for a, x in coord.items() if (j, a) not in known and op[x] in labels}
    return predictions


def main():
    assert sum(map(len, ROWS.values())) == 1036
    a, b = replay(11), replay(12)
    both = sorted(a.keys() & b.keys())
    different = [(op, x, a[op,x], b[op,x]) for op, x in both if a[op,x] != b[op,x]]
    print("Both alignments replay 72 cell pairs, 57 distinct edges each.")
    print(f"Unforced common predictions: {len(both)}. Different: {len(different)}.")
    print(different[:10])
    for gap, primary in ((11, a), (12, b)):
        other = replay(gap, "alternate")
        common = primary.keys() & other.keys()
        disagree = sorted((j, x, primary[j,x], other[j,x])
                          for j, x in common if primary[j,x] != other[j,x])
        print(f"Within gap {gap}, {len(disagree)} of {len(common)} common predictions differ.")
        print(disagree[:3])


if __name__ == "__main__":
    main()
