"""Complete two initial decks for the frozen seven-edit path."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random

from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent


def observations(rows, edits):
    last_i = last_j = 0
    for i,j,dx,dy in [*edits,(*map(len,rows),0,0)]:
        assert i-last_i==j-last_j>=0
        for a,b in zip(range(last_i,i),range(last_j,j)):
            yield a,b
        last_i,last_j = i+dx,j+dy
    assert (last_i,last_j)==tuple(map(len,rows))


def solve(rows, edits, cap=83, n=83):
    model = cp_model.CpModel()
    charts = [[model.new_int_var(0,n-1,f'position_{i}_{c}') for c in range(n)] for i in (0,1)]
    for chart in charts:
        model.add_all_different(chart)
    model.add(charts[0][rows[0][0]]==0)
    paired = list(observations(rows, edits))
    for i,j in paired:
        lhs,rhs = charts[0][rows[0][i]], charts[1][rows[1][j]]
        model.add_modulo_equality(rhs,lhs+(j-i)%n,n)
    if cap < n:
        used = [model.new_bool_var(f'used_{i}') for i in range(n)]
        model.add(sum(used)<=cap)
        for side,row in enumerate(rows):
            for t,label in enumerate(row):
                model.add_element(charts[side][label],
                                  [used[(pos-t)%n] for pos in range(n)],1)
    assert not model.validate()
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 16
    solver.parameters.max_time_in_seconds = 8.0
    solver.parameters.log_search_progress = False
    status = solver.solve(model)
    result = dict(cap=cap,status=solver.status_name(status),branches=solver.num_branches)
    if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        return result
    fitted = [[solver.value(x) for x in side] for side in charts]
    words = [[(chart[label]-t)%n for t,label in enumerate(row)]
             for chart,row in zip(fitted,rows)]
    assert all(words[0][i]==words[1][j] for i,j in paired)
    for chart, word, row in zip(fitted,words,rows):
        by_pos = [chart.index(x) for x in range(n)]
        out = []
        for head in word:
            out.append(by_pos[head])
            by_pos = by_pos[1:]+by_pos[:1]
        assert out == row
    support = len(set(words[0]+words[1]))
    assert support<=cap
    result.update(charts=fitted,heads=words,support=support,
                  chart_sha256=sha256(json.dumps(fitted).encode()).hexdigest())
    return result


def test():
    rng = Random(1227075)
    first = [rng.randrange(7) for _ in range(42)]
    other = first[:12]+[2]+first[12:]
    charts = [rng.sample(range(17),17) for _ in (0,1)]
    rows = [[chart.index((t+head)%17) for t,head in enumerate(word)]
            for chart,word in zip(charts,[first,other])]
    result = solve(rows,[(12,12,0,1)],cap=7,n=17)
    assert result['support']<=7
    return result


def main():
    source = (HERE.parent.parent/'data'/'corpus.json').read_bytes()
    full = json.loads(source)['full']
    prior_blob = (HERE/'slack.json').read_bytes()
    prior = json.loads(prior_blob)
    assert sha256(source).hexdigest()==prior['corpus_sha256']
    assert sum(map(len,full.values()))==1036
    witness = next(r for r in prior['trials'] if r['pair']==['E1','W1'] and r['offset']==0)
    edits = witness['examples']['cycle']
    rows = [full[name] for name in witness['pair']]
    planted = test()
    trials = []
    for cap in (83,37,50,64):
        result = solve(rows,edits,cap)
        print(cap,result['status'],result.get('support'),flush=True)
        trials.append(result)
    record = dict(corpus_sha256=sha256(source).hexdigest(),
                  slack_sha256=sha256(prior_blob).hexdigest(),
                  code_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                  controls=planted,edits=edits,trials=trials,workers=16,time_cap=8)
    (HERE/'lift.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
