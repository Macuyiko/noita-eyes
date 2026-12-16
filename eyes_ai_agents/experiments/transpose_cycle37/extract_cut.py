import hashlib,itertools,json
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def reach(graph,start,removed):
    seen={start};pending=[start]
    while pending:
        a=pending.pop()
        for b in graph[a]:
            if b!=removed and b not in seen:seen.add(b);pending.append(b)
    return sorted(seen)
def certificate(graph,forced):
    queries=0
    for removed in range(len(graph)):
        reachable={a:reach(graph,a,removed) for a in forced if a!=removed}
        for a,b in itertools.combinations(reachable,2):
            queries+=1
            if b not in reachable[a] and a not in reachable[b]:return dict(removed=removed,a=a,b=b,reachable_a=reachable[a],reachable_b=reachable[b],queries=queries)
    return None
assert certificate([[1],[2],[0]],[0,1,2]) is None
assert certificate([[1,2],[0],[0]],[1,2])['removed']==0
prior=P.parent/'transpose_tight37/result.json';r=json.loads(prior.read_text());records=[]
for item in r['actual']:
    out=certificate(item['result']['graph'],item['result']['forced_holes']);records.append(dict(h=item['h'],certificate=out))
result=dict(prior_sha256=sha(prior),code_sha256=sha(Path(__file__)),protocol_sha256=sha(P/'CUT_AUDIT_PLAN.md'),records=records)
(P/'cut_certificate.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(records))
