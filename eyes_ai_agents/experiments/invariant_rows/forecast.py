"""Apply frozen row predictions to the immediately neighboring cells."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def main():
    base = ROOT/"data/corpus.json"
    coords = ROOT/"experiments/marker_policy_dependence/result.json"
    primary = HERE/"result.json"
    rows = json.loads(base.read_bytes())["full"]
    assert sum(map(len,rows.values())) == 1036
    windows = json.loads(coords.read_bytes())["maximal"]
    cases = json.loads(primary.read_bytes())["cases"]
    results = {}
    for gap in (11,12):
        case = cases[f"joint{gap}"]
        witness = case["sizes"]["3"]
        if "block" not in witness:
            continue
        block = witness["block"]
        observed = []
        for a,i,b,j,n in windows:
            observed.append([(rows[a][i+k],rows[b][j+k],a,i+k,b,j+k)
                             for k in (*range(-4,0),*range(n,n+4))])
        for a,s in (("W1",40),("W1",70)):
            observed.append([(rows["E2"][45+k],rows[a][s+k+2*(k>=gap)],
                              "E2",45+k,a,s+k+2*(k>=gap))
                             for k in (*range(-4,0),*range(24,28))])
        forecasts = []
        for edges, flank in zip(case["maps"],observed,strict=True):
            pairs = dict(edges)
            row_map = {block[a]:block[b] for a,b in edges}
            tests = []
            for a,b,*coords_raw in flank:
                if a in pairs or block[a] not in row_map:
                    continue
                row = row_map[block[a]]
                options = sorted(i for i,r in enumerate(block)
                                 if r==row and i not in pairs.values())
                assert options
                tests.append(dict(a=a,b=b,coords=coords_raw,options=options,
                                  correct=b in options))
            forecasts.append(tests)
        tests = [t for f in forecasts for t in f]
        exact = [t for t in tests if len(t["options"])==1]
        print(gap,"row",sum(t["correct"] for t in tests),len(tests),
              "exact",sum(t["correct"] for t in exact),len(exact))
        results[gap] = forecasts
    paths = (base,coords,primary,HERE/"FORECAST_PLAN.md",Path(__file__))
    payload = dict(forecasts=results,hashes={
        str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    (HERE/"forecast_result.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
