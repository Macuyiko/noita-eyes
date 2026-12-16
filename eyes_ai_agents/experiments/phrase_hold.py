"""Audit without using chart construction, solver or generator. Check every ambiguity certificate."""
import hashlib,json,itertools,collections
from pathlib import Path
P=Path(__file__);C=P.parents[1]/'data/corpus.json';data=json.loads(C.read_bytes())['full']
files=[P,C]
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def load(n):
    f=P.with_name('phrase_'+n+'.json');files.append(f)
    j=json.loads(f.read_bytes())
    for name,val in j['hashes'].items():
        path=C if name==C.name else P.with_name(name)
        assert sha(path)==val
    return j['results']
pieces={'A':24,'X':4,'Y':9,'Z':4,'T':2,'B':5,'P':16,'R':1,'U':1,'F':6,'C':3,'D':12}
shape={'W1':'AXBPRFXCPRFXD','E2':'AYBPRFYCPRFYD','E1':'AZBPUFTCPUFTD'}
labels={};ct={}
for k,text in shape.items():
    line=[(x,i) for x in text for i in range(pieces[x])]
    assert len(line)==len(data[k])-1
    for i,x in enumerate(line,1):
        labels[k,i]=x;ct[k,i]=data[k][i]
# A known identical prefix gives a copy. Otherwise enumerate two equal-input
# intervals with one endpoint missing and a return in the complete one.
forced={};source={}
for u in ct:
    k,i=u
    for l,j in ct:
        if u==(l,j) or labels[u]!=labels[l,j]:continue
        reason=None
        if i==j and all(labels[k,t]==labels[l,t] for t in range(1,i+1)):
            reason=['prefix',l,j];pred=ct[l,j]
        else:
            for a,b in ct:
                if a!=l or (a,b)==u or b==j or ct[a,b]!=ct[l,j]:continue
                h=b-j
                if all((k,i+t) in labels and labels[k,i+t]==labels[l,j+t] for t in range(min(0,h),max(0,h)+1)):
                    reason=['repeat',l,j,b,i+h];pred=ct[k,i+h];break
        if reason:
            assert forced.setdefault(u,pred)==ct[u]
            source[str(u)]=reason
assert len(ct)==317 and len(forced)==141
assert {str(u):x for u,x in forced.items()}==load('predict')[1]['pred']
report={}
for witness,base,index in [('alt','trio',0),('twin','var',1)]:
    example=load(base)[index];tapes=example['tape'];root=example['key']['deck']
    known={};used=set()
    for k,i in ct:
        h=tapes[k][i-1];used.add(h)
        assert known.setdefault(labels[k,i],h)==h
    assert len(used)==(21 if index==0 else 37)
    if index:assert all(a!=b for v in tapes.values()for a,b in zip(v,v[1:]))
    seen=set()
    for rec in [example]+load(witness):
        key=rec['key']
        assert hashlib.sha256(json.dumps(key).encode()).hexdigest()==rec.get('sha',rec.get('digest'))
        assert key['deck']==root and sorted(root)==list(range(83))
        rows={int(h):r for h,r in key['rows'].items()}
        assert used==set(rows)
        if index:assert all(rows[h]==list(range(1,83))+[0] for h in range(0,34,2))
        dest={h:[r.index(c) for c in range(83)] for h,r in rows.items()}
        assert all(m[h] not in used for h,m in dest.items())
        actual={}
        for k,tape in tapes.items():
            pos=[root.index(c) for c in range(83)]
            for i,h in enumerate(tape,1):
                actual[k,i]=pos.index(h)
                pos=[dest[h][x]for x in pos]
        diff={u for u in ct if actual[u]!=ct[u]}
        if 'site' in rec:
            u=tuple(rec['site']);assert diff=={u}
            assert rec['old']==ct[u] and rec['new']==actual[u]
            seen.add(u)
        else:assert not diff
    assert seen==set(ct)-set(forced)
    report[witness]=dict(heads=len(used),changed=len(seen),rootsha=hashlib.sha256(json.dumps(root).encode()).hexdigest())
print(report,collections.Counter(v[0]for v in source.values()))
P.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:sha(f)for f in files},coordinates='raw W1 E2 E1 1 to end',reasons=source,summary=report))+'\n')
