import collections,hashlib,itertools,json
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def groups(rows):
    prefixes=collections.defaultdict(list)
    for name,row in rows.items():
        for depth in range(1,len(row)+1):prefixes[tuple(row[:depth])].append(name)
    clades=collections.defaultdict(list)
    for prefix,members in prefixes.items():
        if 1<len(members)<len(rows):clades[tuple(members)].append(len(prefix))
    return [dict(members=list(members),depths=sorted(depths)) for members,depths in clades.items()]
def failures(order,clades):
    positions={name:i for i,name in enumerate(order)}
    return [k for k,g in enumerate(clades) if max(positions[n] for n in g['members'])-min(positions[n] for n in g['members'])+1!=len(g['members'])]
def main():
    fixture={'a':(0,0),'b':(0,1),'c':(1,0),'d':(1,1)};cg=groups(fixture)
    assert sum(not failures(p,cg) for p in itertools.permutations(fixture))==8
    assert not failures(list('abcd'),cg) and failures(list('acbd'),cg)
    cp=R/'data/corpus.json';assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    c=json.loads(cp.read_text())['full'];assert sum(map(len,c.values()))==1036
    names=list(c);clades=groups({n:a[1:] for n,a in c.items()})
    tp=P.parent/'marker_trail/result.json';tr=json.loads(tp.read_text());assert tr['corpus_sha256']==sha(cp)
    records=[]
    for entry in tr['trails']:
        trail=[names[i] for i in entry['order']]
        order=sorted(trail,key=lambda n:c[n][0]%5)
        records.append(dict(trail=trail,first_column=order,failures=failures(order,clades),observed=entry['order']==tr['chosen']['order']))
    hist=collections.Counter(len(failures(order,clades)) for order in itertools.permutations(names))
    result=dict(corpus_sha256=sha(cp),trail_sha256=sha(tp),code_sha256=sha(Path(__file__)),plan_sha256=sha(P/'PLAN.md'),clades=clades,records=records,arbitrary_failure_histogram=dict(hist),compatible_trails=sum(not x['failures'] for x in records),distinct_orders=len({tuple(x['first_column']) for x in records}),distinct_compatible_orders=len({tuple(x['first_column']) for x in records if not x['failures']}),e5_trails=sum(x['trail'][0]=='E5' for x in records),e5_compatible=sum(x['trail'][0]=='E5' and not x['failures'] for x in records),chosen=next(x for x in records if x['observed']))
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='records'}))
if __name__=='__main__':main()
