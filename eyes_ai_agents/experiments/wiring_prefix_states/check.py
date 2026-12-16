from prepare import *
from collections import Counter
def hall(graph):
    owner={}
    for y in graph:
        labels=set();slots=set()
        def visit(x):
            labels.add(x)
            for v in graph[x]:
                if v in slots:continue
                slots.add(v)
                if v not in owner or visit(owner[v]):
                    owner[v]=x;return True
            return False
        if not visit(y):
            assert slots==set().union(*(graph[x] for x in labels)) and len(slots)<len(labels)
            return sorted(labels),sorted(slots)
    raise AssertionError('Unexpected perfect matching')
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def main():
    base,pinned,group,M,I=setup();known=set(pinned);free=sorted(set(range(83))-known)
    sw=json.loads((HERE/'switches.json').read_text());ab={};evidence={}
    certs={}
    data=json.loads((ROOT/'data/corpus.json').read_text());actual=[data['full'][x] for x in data['names']]
    plant=json.loads((HERE/'control.json').read_text())
    for tag,rows in [('actual',actual),('plant',plant['rows'])]:
        rec=json.loads((HERE/(tag+'_opt.json')).read_text());best=rec['minimum'];target=best-1;wit=rec['witness']
        hits=[tuple(map(int,s.split())) for s in (HERE/(tag+'.hits')).read_text().splitlines()]
        audit={tuple(map(int,s.split())) for s in (HERE/(tag+'.audit')).read_text().splitlines()}
        assert audit=={r[:3] for r in hits}
        k=wit['switch'];u,v=wit['moves'];ch=wit['chart'];g0,g1=group[u],group[v]
        assert set(ch)==set(base) and all(ch[x]==base[x] for x in pinned)
        mode=0 if k<25 else 2 if k<325 else 4
        words=wit['words'];actual_states=[]
        for word,row in zip(words,rows):
            state=list(range(8));encoded=[];states=[]
            for x in word:
                states.append(tuple(state));z=g1 if x.bit_count()==mode else g0
                encoded.append(ch.index(action(state,x)));state=[state[i] for i in z]
            assert encoded==row;actual_states.append(states)
        names=data['names']
        for left,s,right,t,n in specs[:2]:
            a=names.index(left);b=names.index(right)
            assert words[a][s:s+n]==words[b][t:t+n]
        assert len(set(sum(words,[])))==best
        certs[tag]=[]
        # Build independent inverse tables in physical byte values; recompute support on every hit.
        inverse_bytes=[[action(inverse(list(p)),x) for x in base] for p in group]
        for k,u,v,reported in hits:
            cls=sw[k];flags=0;stamps=[set() for _ in range(83)]
            for row in rows:
                g=0
                for y in row:
                    if y in known:flags|=1<<inverse_bytes[g][y]
                    elif reported<=target:stamps[y].add(g)
                    g=M[g][v if cls[y] else u]
            assert flags.bit_count()==reported
            if reported>target:continue
            empty=[b for b in base if not(flags>>b&1)]
            mode=0 if k<25 else 2 if k<325 else 4
            for extra in itertools.combinations(empty,target-reported):
                allowed=flags+sum(1<<x for x in extra)
                edges={y:{base[i] for i in free if (base[i].bit_count()==mode)==bool(cls[y]) and all(allowed>>inverse_bytes[g][i]&1 for g in stamps[y])} for y in free}
                labels,slots=hall(edges)
                certs[tag].append(dict(k=k,u=u,v=v,extra=extra,labels=labels,possible_bytes=slots))
        evidence[tag]=dict(entry_fits=len(hits),minimum=best,lower_certificates=len(certs[tag]),min_pinned=min(r[-1] for r in hits),plaintext_sha256=hashlib.sha256(bytes(sum(words,[]))).hexdigest(),chart_sha256=hashlib.sha256(bytes(ch)).hexdigest(),input_sha256=hashlib.sha256(bytes(sum(rows,[]))).hexdigest(),moves=wit['moves'])
    # A different optimal extension can still give a valid planted support; the withheld
    # physical plant itself must also realize the true root, routes and passage words.
    assert any(r.startswith(f"{plant['switch']} 1 2 ") for r in (HERE/'plant.hits').read_text().splitlines())
    (HERE/'hall.json').write_text(json.dumps(certs,separators=(',',':')))
    rep=dict(scope='H3/H5 interpreted as equal inputs; common reset; N1022 codebook and 58 labels fixed; every bijective filling of remaining 25',corpus_sha256=sha(ROOT/'data/corpus.json'),specs=specs[:2],results=evidence,control_key_sha256=hashlib.sha256(bytes(plant['chart']+plant['codebook']+[1,2])).hexdigest(),files={n:sha(HERE/n) for n in ['prepare.py','optimise.py','check.py','screen.cpp','audit_pairs.cpp','actual.audit','plant.audit','actual.hits','plant.hits','actual_opt.json','plant_opt.json','switches.json','control.json','hall.json']})
    (HERE/'result.json').write_text(json.dumps(rep,indent=2));print(evidence)
if __name__=='__main__':main()
