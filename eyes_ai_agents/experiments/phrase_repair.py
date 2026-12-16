from phrase_ablate import *
Z=Path(__file__)
V=Z.with_name('phrase_var.json')
A=Z.with_name('phrase_ablate.json')
def compose(a,b):return [a[j]for j in b]
def inv(a):return [a.index(i)for i in range(83)]
def audit(deck,rows,tape,w):
    used=set(itertools.chain(*tape.values()))
    assert set(rows)==used and sorted(deck)==list(range(83))
    for h,v in rows.items():
        assert sorted(v)==list(range(83)) and v.index(h) not in used
    dest={h:inv(v)for h,v in rows.items()}
    heads={}
    for k,line in tape.items():
        assert len(w[k])==len(line)==len(D[k])-1
        assert all(x!=y for x,y in zip(line,line[1:]))
        slots=inv(deck)
        for t,(label,h) in enumerate(zip(w[k],line),1):
            assert h==heads.setdefault(label,h)
            assert slots[D[k][t]]==h
            slots=[dest[h][x]for x in slots]
def repair(i,o):
    deck=o['key']['deck'];tape={k:v[:]for k,v in o['tape'].items()}
    used=set(itertools.chain(*tape.values()))
    rows={int(h):v for h,v in o['key']['rows'].items()if int(h) in used}
    audit(deck,rows,tape,W)
    h=tape['E1'][49];g=tape['W1'][49];j=tape['E1'][50]
    assert [(k,t)for k,v in tape.items()for t,x in enumerate(v,1) if x==h]==[('E1',50),('E1',78)]
    common=rows[g]
    x=common.index(rows[h][j])
    if x in rows or common.index(h) in used|{x} or any(v.index(y)==x for y,v in rows.items() if y!=h):return
    combined=compose(rows[h],rows[j])
    rows[h]=common;rows[x]=compose(inv(common),combined)
    assert compose(rows[h],rows[x])==combined
    for t in (51,79):
        assert tape['E1'][t-1]==j
        tape['E1'][t-1]=x
    audit(deck,rows,tape,alt)
    assert rows[tape['E1'][49]]==rows[tape['W1'][49]]
    return dict(source=i,deck=deck,rows=rows,tape=tape,original_next=j,new_next=x)
alt={k:list(r)for k,r in W.items()}
for t in (51,79):alt['E1'][t-1]=87
alt={k:tuple(v)for k,v in alt.items()}
refdata=json.loads(A.read_text())['results']
assert test(alt,ct,83)['pred']==refdata['full']['forced']
for name in ['core','split']:
    mapped={}
    for k,line in refdata[name]['words'].items():
        for i,h in enumerate(line):
            if name=='core':assert mapped.setdefault(h,alt[k][i])==alt[k][i]
out=[r for i,o in enumerate(json.loads(V.read_text())['results'])if (r:=repair(i,o))]
print(collections.Counter(len(v['rows'])for v in out))
keys=[v for v in out if len(v['rows'])==37]
print([(x['source'],x['original_next'],x['new_next'])for x in keys])
for v in keys:
    print([k for k in W if v['tape'][k][49]==v['tape']['W1'][49]])
Z.with_suffix('.json').write_text(json.dumps(dict(sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in (C,Q,P,V,A,Z,Z.with_name('phrase_predict.py'))},raw='zero based [1,end) W1 E2 E1',alt=alt,successes=len(out),keys=keys)))
