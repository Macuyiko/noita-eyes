"""Find a second completion per gap with a different first generator."""
import hashlib
import json
from pathlib import Path

from run import HERE, ROOT, actions, observed, replay, solve


def main():
    source = ROOT / "data/corpus.json"
    rows = json.loads(source.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    first, second = actions()
    for gap in (11, 12):
        primary = HERE / f"result_{gap}.json"
        old = json.loads(primary.read_bytes())
        frame = old["frames"][0]
        alternatives = [a for a in first[::-1] if a[0, 1] != frame[2]]
        maps = observed(rows, gap)
        result = solve(maps, alternatives, second)
        if result["status"] == "SAT":
            replay(maps, result)
            assert result["frames"][0] != frame
        result["hashes"] = {
            str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in (source, primary, HERE / "run.py", Path(__file__))
        }
        (HERE / f"alternate_{gap}.json").write_text(json.dumps(result, indent=2) + "\n")
        print(gap, result["status"], result["counts"], flush=True)


if __name__ == "__main__":
    main()
