from hashlib import sha256
from pathlib import Path
import json
from ortools.sat.python import cp_model

here = Path(__file__).resolve().parent
root = here.parents[1]
source = root/"data/corpus.json"
w1 = json.loads(source.read_bytes())["full"]["W1"]
pairs = [(60,90),(61,91)]


def test(kept):
    model = cp_model.CpModel()
    front = {i:model.new_bool_var(f"f{i}") for i in range(20,92)}
    ranks = {}
    for i in range(20,92):
        old = next((p for p in range(i-1,19,-1) if w1[p]==w1[i]),None)
        if old is None:
            continue
        last = [max(p for p in range(old+1,i) if w1[p]==x) for x in set(w1[old+1:i])]
        rank = sum(front[p] for p in last)+(82-len(last))*(1-front[old])
        ranks[i] = rank
        model.add(rank>=1)
        model.add(rank<=81)
    for a,b in kept:
        model.add(front[a]==front[b])
        model.add(ranks[a]==ranks[b])
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 5
    solver.parameters.num_search_workers = 1
    return solver.status_name(solver.solve(model))


scores = [test(pairs),test(pairs[:1]),test(pairs[1:])]
assert scores==["INFEASIBLE","OPTIMAL","OPTIMAL"],scores
result = dict(window=[20,92],pairs=pairs,statuses=scores,
              corpus_sha256=sha256(source.read_bytes()).hexdigest(),
              code_sha256=sha256(Path(__file__).read_bytes()).hexdigest())
(here/"local.json").write_text(json.dumps(result,indent=2)+"\n")
print(scores)
