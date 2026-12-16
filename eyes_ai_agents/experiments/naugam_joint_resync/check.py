"""Independent inverse-position replay and full identity-library reconstruction."""
import hashlib
import itertools
import json
import random
import re
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def advance(pos,eye):
    h=pos[eye]; assert h<41
    j=(h+33)%83
    return {c:((j if x==h else h if x==j else x)+8)%83 for c,x in pos.items()}

def replay(rows,key,heads):
    assert sorted(key)==list(range(83)) and len(rows)==len(heads)==2
    trajectories=[]
    for row,hh in zip(rows,heads):
        assert len(row)==len(hh)==49
        pos={c:i for i,c in enumerate(key)}; trace=[pos]
        for eye,h in zip(row,hh):
            assert pos[eye]==h
            pos=advance(pos,eye); trace.append(pos)
        for a,b in [(24,28),(32,36)]:
            assert trace[b]=={c:(x+32)%83 for c,x in trace[a].items()}
        trajectories.append(trace)
    for t in [24,28,32,36,49]: assert trajectories[0][t]==trajectories[1][t]
    return 98

def identities():
    # Three adjacent transpositions followed by a fourth cancel iff the first
    # three themselves leave exactly one neighbouring transposition to undo.
    words=[]
    for heads in itertools.product(range(41),repeat=3):
        deck=list(range(83))
        for t,h in enumerate(heads):
            a=(h-8*t)%83; b=(a+33)%83
            deck[a],deck[b]=deck[b],deck[a]
        moved=[i for i,c in enumerate(deck) if i!=c]
        if len(moved)!=2: continue
        x,y=moved
        edge=x if (x+33)%83==y else y if (y+33)%83==x else None
        if edge is None: continue
        last=(edge+24)%83
        if last<41: words.append((*heads,last))
    assert len(words)==len(set(words))==2241
    return sorted(words)

def regenerate(seed,lib):
    rng=random.Random(seed); key=rng.sample(range(83),83)
    pref=[rng.randrange(41) for _ in range(24)]
    bridge=[rng.randrange(41) for _ in range(4)]
    suffix=[rng.randrange(41) for _ in range(13)]
    resets=[list(rng.choice(lib)) for _ in range(4)]
    heads=[pref+resets[0]+bridge+resets[2]+suffix,
           pref+resets[1]+bridge+resets[3]+suffix]
    rows=[]
    for hh in heads:
        pos={c:i for i,c in enumerate(key)}; row=[]
        for h in hh:
            eye=next(c for c,x in pos.items() if x==h)
            row.append(eye); pos=advance(pos,eye)
        rows.append(row)
    return key,heads,rows

def main():
    result=json.loads((HERE/'result.json').read_bytes())
    for path,h in result['hashes'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    library=identities(); sources=json.loads((HERE/'sources.json').read_bytes()); cells=0
    for src in sources:
        key,heads,rows=regenerate(src['seed'],library)
        assert key==src['key'] and digest(key)==src['key_hash'] and heads==src['inputs'] and rows==src['rows']
        cells+=replay(rows,key,heads)
    corpus=json.loads((ROOT/'data/corpus.json').read_bytes()); raw=[corpus['full'][n] for n in corpus['names']]
    assert sum(map(len,raw))==1036
    cases=[]
    for i,fit in enumerate(result['controls']): cases.append(('source'+str(i),sources[i]['rows'],fit))
    if result['target'] is not None: cases.append(('actual',[r[1:50] for r in raw[:2]],result['target']))
    native=[]
    for name,rows,fit in cases:
        receipt=json.loads((HERE/(name+'.receipt.json')).read_bytes())
        inp=json.loads((HERE/(name+'.input.json')).read_bytes())
        assert inp['rows']==rows and inp['budget']==(120 if name=='actual' else 60)
        log=(HERE/(name+'.log')).read_text()
        assert not receipt['external_guard'] and receipt['returncode']==0
        assert fit['input_hash']==digest(rows) and fit['workers']==16 and fit['ortools']=='9.15.6755'
        assert '16 workers' in log
        search=bool(re.search(r'Starting search at [\d.]+s',log))
        if fit.get('physical_replay'):
            assert fit['key_hash']==digest(fit['key'])
            cells+=replay(rows,fit['key'],fit['inputs'])
        native.append(dict(name=name,status=fit['status'],search_started=search,receipt=receipt))
    if result['target'] and result['target'].get('physical_replay'):
        key=result['target']['key']; expected=[]
        for row in raw[:2]:
            pos={c:i for i,c in enumerate(key)}; legal=0; first=None
            for index,eye in enumerate(row[1:],1):
                h=pos[eye]
                if h>=41: first=dict(raw=index,output=eye,head=h); break
                pos=advance(pos,eye); legal+=1
            expected.append(dict(first_illegal=first,legal_cells=legal,total_payload=len(row)-1))
        ext=json.loads((HERE/'extension.json').read_bytes())
        assert ext==dict(key_hash=digest(key),results=expected)
        assert all(x['first_illegal'] is None or x['first_illegal']['raw']>=50 for x in expected)
    audit=dict(status='PASS',independent_identity_prefixes=41**3,identity_words=len(library),
        physical_cells=cells,native=native,
        result_hash=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
        checker_hash=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n'); print(json.dumps(audit,indent=2))

if __name__=='__main__': main()
