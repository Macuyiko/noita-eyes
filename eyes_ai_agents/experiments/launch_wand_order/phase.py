import ast
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
candidate = HERE/"result.json"
source = ROOT/"data/corpus.json"
relations = ROOT/"experiments/marker_policy_dependence/result.json"
checker = ROOT/"experiments/suffix_order_phases/fixed.py"
member = json.loads(candidate.read_bytes())["members"]
orders = {tuple(view["ranks"]) for pair in member.values() for view in pair}
assert len(orders)==1
order = list(orders.pop())
assert sorted(order)==list(range(83))
rows = json.loads(source.read_bytes())["full"]
windows = json.loads(relations.read_bytes())["maximal"]
definition = next(node for node in ast.parse(checker.read_bytes()).body
                  if isinstance(node,ast.FunctionDef) and node.name=="conflict")
from collections import defaultdict
namespace = {"defaultdict":defaultdict}
exec(compile(ast.Module(body=[definition],type_ignores=[]),str(checker),"exec"),namespace)
conflict = namespace["conflict"]
assert conflict([(0,1,5,[0,1]),(1,2,3,[1,2]),(0,2,8,[0,2])]) is None
assert conflict([(0,1,5,[0,1]),(1,2,3,[1,2]),(0,2,9,[0,2])])


def local(cell):
    name,t = cell
    a,b,c = rows[name][t-2:t+1]
    deck = [x for x in order if x!=b]
    return b,deck.index(c)-deck.index(a)


def check(cycle, ties):
    balance = [0]*83
    residue = 0
    for a,b in cycle:
        assert (a,b) in ties or (b,a) in ties
        middle,first = local(a)
        other,second = local(b)
        balance[middle] += 1
        balance[other] -= 1
        residue += first-second
    assert not any(balance)
    return residue%82


results = {}
for gap in (11,12):
    for trim in (0,1):
        ties = [((a,p+d),(b,q+d)) for i,(a,p,b,q,n) in enumerate(windows)
                if not trim or i not in (1,2) for d in range(trim,n)]
        for d in range(trim,24):
            offset = d+2*(d>=gap)
            ties.extend((("E2",45+d),other) for other in
                        (("E2",80+d),("W1",40+offset),("W1",70+offset)))
        edges = []
        for left,right in ties:
            a,x = local(left)
            b,y = local(right)
            edges.append((a,b,x-y,[left,right]))
        cycle = conflict(edges)
        residue = check(cycle,ties) if cycle else 0
        assert not cycle or residue
        results[f"{gap}_{trim}"] = {"cycle":cycle,"residue":residue}
        print(gap,trim,None if cycle is None else (len(cycle),residue))
paths = (candidate,source,relations,checker,HERE/"PLAN.md",Path(__file__))
hashes = {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths}
(HERE/"phase.json").write_text(json.dumps(dict(results=results,hashes=hashes),indent=2)+"\n")
