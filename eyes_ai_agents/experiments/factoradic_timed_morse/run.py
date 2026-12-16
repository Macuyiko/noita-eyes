import hashlib,itertools,json,math
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
catalogpath=ROOT/'experiments/morse_roles/codes.json';catalog=json.loads(catalogpath.read_bytes());allowed={v:k for k,v in catalog.items()}

def readout(v):
    available=list(range(6));p=[]
    for n in range(5,-1,-1):q,v=divmod(v,math.factorial(n));p.append(available.pop(q))
    return p.index(5)-2

TABLE=[readout(v) for v in range(83)];assert set(TABLE)==set(range(4))

def decode(row,h,key):
    events=[key[TABLE[v]] for v in row[h:]];code='';out=[];code_start=h;space=False
    for i,role in enumerate(events+[2]):
        if role<2:
            if not code:code_start=h+i
            code+='.' if role==0 else '-'
        else:
            if code:
                if code not in allowed:return dict(valid=False,reason='UNLISTED_CODE',signal=code,span=[code_start,h+i])
                if space and out:out.append(' ')
                out.append(allowed[code]);code='';space=False
            if role==3:space=True
    return dict(valid=True,text=''.join(out))

def fixture(key):
    words='THE EYES 83'.split();events=[]
    for wi,word in enumerate(words):
        for ci,ch in enumerate(word):
            code=catalog[ch]
            for j,s in enumerate(code):
                events.append(0 if s=='.' else 1)
            if ci+1<len(word):events.append(2)
        if wi+1<len(words):events.append(3)
    rows=[]
    for i,role in enumerate(events):
        token=key.index(role);pool=[v for v in range(83) if TABLE[v]==token];rows.append(pool[i%len(pool)])
    assert decode(rows,0,key)==dict(valid=True,text='THE EYES 83')
    pulse=next(v for v in range(83) if key[TABLE[v]]==0)
    assert not decode([pulse]*9,0,key)['valid']
    return dict(key=list(key),key_sha256=sha(dump(key)),rows=rows,input_sha256=sha(dump(rows)))

assignments=list(itertools.permutations(range(4)));controls=[fixture(k) for k in assignments]
raw=(ROOT/'data/corpus.json').read_bytes();rows=json.loads(raw)['full']
assert sha(raw)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276' and sum(map(len,rows.values()))==1036
configs=[dict(h=h,key=list(k),panels={n:decode(row,h,k) for n,row in rows.items()}) for h in (0,1) for k in assignments]
result=dict(corpus_sha256=sha(raw),code_sha256=sha(Path(__file__).read_bytes()),plan_sha256=sha((P/'PLAN.md').read_bytes()),
            catalog_sha256=sha(catalogpath.read_bytes()),timing_source_sha256=sha((ROOT/'experiments/morse_roles/itu.txt').read_bytes()),
            readout=TABLE,controls=controls,configurations=configs,
            global_survivors=sum(all(p['valid'] for p in c['panels'].values()) for c in configs))
(P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(global_survivors=result['global_survivors'],valid_panels=sum(p['valid'] for c in configs for p in c['panels'].values()),panel_checks=432)))
