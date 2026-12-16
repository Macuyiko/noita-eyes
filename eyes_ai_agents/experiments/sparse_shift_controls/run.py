from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = ROOT / "experiments/suffix_sparse/run.py"
spec = spec_from_file_location("sparse_model", PRIOR)
model = module_from_spec(spec)
spec.loader.exec_module(model)


def main():
    source = ROOT / "data/corpus.json"
    relations = ROOT / "experiments/marker_policy_dependence/result.json"
    rows = json.loads(source.read_bytes())["full"]
    windows = json.loads(relations.read_bytes())["maximal"]
    assert sum(map(len, rows.values())) == 1036
    groups = {gap: model.ties(windows, gap, True) for gap in (11, 12)}
    control_groups = model.ties(windows, 11, False)
    plant, generator = model.plant(rows, control_groups)
    gate = model.solve(plant, control_groups)
    assert "key" in gate
    rng = Random(519)
    moving = sorted(set(range(83)) - {5, 66})
    results = []
    mappings = [list(range(83))]
    for _ in range(12):
        mapping = list(range(83))
        for a, b in zip(moving, rng.sample(moving, len(moving))):
            mapping[a] = b
        mappings.append(mapping)
    assert len({tuple(m) for m in mappings}) == 13
    for index, mapping in enumerate(mappings):
        renamed = {name: [mapping[x] for x in row] for name, row in rows.items()}
        cases = {gap: model.solve(renamed, groups[gap]) for gap in groups}
        results.append({"mapping": mapping, "cases": cases})
        print(index, [case["status"] for case in cases.values()], flush=True)
    paths = [source, relations, PRIOR, model.TIES, HERE / "PLAN.md", Path(__file__)]
    hashes = {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest() for p in paths}
    output = dict(results=results, shifts=model.SHIFTS, hashes=hashes, plant=gate,
                  plant_rows=plant, generator=generator)
    (HERE / "result.json").write_text(json.dumps(output) + "\n")


if __name__ == "__main__":
    main()
