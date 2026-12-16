import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']; TRAIN=[0,1,2,6,7,8]; RESERVE=[3,4,5]
WORDS=[(2,38,2,73,32),(6,56,8,57,33),(6,67,7,70,34)]
def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def trie(rows):
    ids={():0}; paths=[]; children=[{}]; parent=[None]; depth=[0]
    for row in rows:
        prefix=(); trace=[]
        for c in row:
            old=ids[prefix]; prefix=prefix+(c,)
            if prefix not in ids:
                ids[prefix]=len(ids); children[old][c]=ids[prefix]; children.append({}); parent.append((old,c)); depth.append(len(prefix))
            trace.append(ids[prefix])
        paths.append(trace)
    live=[set() for _ in ids]
    for v in range(len(ids)-1,0,-1):
        u,c=parent[v]; live[u]|=live[v]|{c}
    return dict(children=children,parent=parent,depth=depth,live=live,paths=paths)

def decode(rows,key,param,states=False):
    p,d,s,k=param; assert sorted(key)==list(range(p)); out=[]; tr=trie(rows); known={}
    for row,path in zip(rows,tr['paths']):
        inverse=key[:]; position=[key.index(c) for c in range(p)]; ops=[]; node=0
        for t,(c,w) in enumerate(zip(row,path)):
            if node in known: assert known[node]==position
            else: known[node]=position[:]
            a=position[c]; h=(a+t*s)%p
            if h>=k: return None,None
            ops.append(h); b=(a+d)%p; other=inverse[b]
            inverse[a],inverse[b]=other,c; position[c],position[other]=b,a; node=w
        if node in known: assert known[node]==position
        else: known[node]=position[:]
        out.append(ops)
    return out,known if states else None

def domain_check(rows,param,key):
    p,d,s,k=param; tr=trie(rows); domains={(v,c):set(range(p)) for v,ls in enumerate(tr['live']) for c in ls}
    changed=True; rounds=0
    while changed:
        changed=False; rounds+=1
        for w in range(1,len(tr['parent'])):
            v,eye=tr['parent'][w]; t=tr['depth'][v]
            active={(h-t*s)%p for h in range(k)}; target={(h+d)%p for h in active}
            for c in tr['live'][v]:
                child=domains.get((w,c)); support=set(); after=set()
                for a in domains[v,c]:
                    if c==eye: candidates={(a+d)%p} if a in active else set()
                    else: candidates={a}|({(a-d)%p} if a in target else set())
                    good=candidates if child is None else candidates&child
                    if good: support.add(a); after|=good
                if support!=domains[v,c]: domains[v,c]=support; changed=True
                if child is not None and child!=after: domains[w,c]=after; changed=True
    decoded,known=decode(rows,key,param,True); assert decoded is not None
    assert all(known[v][c] in allowed for (v,c),allowed in domains.items())
    return dict(card_states=len(domains),slots_remaining=sum(map(len,domains.values())),
                initial_sizes=dict(Counter(len(domains[0,c]) for c in tr['live'][0])),rounds=rounds,
                domain_sha256=digest([[v,c,sorted(a)] for (v,c),a in sorted(domains.items())]))

def preflight(path):
    cases=json.loads(path.read_bytes()); tried=cells=0
    for c in cases:
        p,d,s,k=c['parameter']; exists=False
        for key in itertools.permutations(range(p)):
            tried+=1; ops,_=decode(c['rows'],list(key),(p,d,s,k))
            if ops is not None: exists=True; break
        assert exists==c['expected']; r=c['result']; assert ('key' in r)==exists
        if exists:
            assert digest(r['key'])==r['key_freeze_sha256']; ops,_=decode(c['rows'],r['key'],(p,d,s,k)); assert ops==r['decoded']
            cells+=sum(map(len,c['rows'])); profile=domain_check(c['rows'],(p,d,s,k),r['key'])
            assert profile['card_states']==r['profile']['card_states'] and profile['slots_remaining']==r['profile']['slots_remaining']
    return dict(tiny_cases=len(cases),tiny_key_candidates=tried,tiny_physical_cells=cells)

def source_check(src,target_rows):
    assert digest(src['rows'])==src['source_sha256'] and digest(src['inputs'])==src['input_sha256'] and digest(src['key'])==src['key_sha256']
    actual=trie(target_rows); generated=trie(src['rows']); assert actual['paths']==generated['paths']
    ops,_=decode(src['rows'],src['key'],(83,33,8,41)); assert ops==src['inputs']
    for a,u,b,v,l in WORDS: assert ops[a][u+1:u+l]==ops[b][v+1:v+l]
    assert all(a!=b for row in src['rows'] for a,b in zip(row,row[1:]))
    return dict(full_eye_coverage=len({v for row in src['rows'] for v in row}),
                train_eye_coverage=len({v for p in TRAIN for v in src['rows'][p]}),
                full_input_coverage=len({v for row in src['inputs'] for v in row}),
                train_input_coverage=len({v for p in TRAIN for v in src['inputs'][p]}))

def main():
    record=json.loads((HERE/'abort.json').read_bytes())
    for path,h in record['hashes'].items(): assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    tiny=preflight(HERE/'preflight.json'); full=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; raw=[full[n] for n in NAMES]; assert sum(map(len,raw))==1036
    src=json.loads((HERE/'source.json').read_bytes()); coverage=source_check(src,[r[1:] for r in raw]); assert coverage==record['coverage']
    profile=domain_check([src['rows'][p] for p in TRAIN],(83,33,8,41),src['key'])
    assert profile['card_states']==13501 and profile['slots_remaining']==1069829
    assert record['status']=='ABORTED_INVALID_CALIBRATION' and not (HERE/'target.json').exists() and not (HERE/'control.json').exists()
    out=dict(status='PASS',**tiny,**coverage,known_source_domain_witness=profile,
             native_control_interrupted_not_UNKNOWN=True,target_never_fit=True,no_recovery_or_exclusion=True,
             abort_receipt_sha256=hashlib.sha256((HERE/'abort.json').read_bytes()).hexdigest(),
             audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))

if __name__=='__main__': main()
