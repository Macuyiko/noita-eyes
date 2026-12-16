from pathlib import Path
import json,random,hashlib
P=Path(__file__);C=P.parents[1]/'data/corpus.json';F=P.with_name('row_one_step.json')
data=json.loads(C.read_bytes())['full']
rng=random.Random(21261)
def solve(record):
    h=record['h']
    H,flags,a,b=record['key']
    assert sum(H)==37
    edges=dict(record['edges'])
    z=record['start']
    assert z==78 and not flags[data['E2'][52]]
    T=[H[x] for x in a];U=[H[x] for x in b]
    x0=[i for i in range(83) if T[i]>U[i]]
    x1=[i for i in range(83) if T[i]<U[i]]
    assert len(x0)==len(x1)==7
    pools=[([i for i in range(83) if T[i]==v and i not in edges],[i for i in range(83) if H[i]==v and i not in edges.values()]) for v in [0,1]]
    def dec(ct):
        st=list(range(83));out=[]
        for c in ct:
            x=st[c]
            if not H[x]:return None
            out.append(x);m=(a,b)[flags[x]]
            st=[m[t] for t in st]
        return out
    def enc(msg):
        d=list(range(83));out=[]
        for x in msg:
            assert H[x]
            out.append(d[x]);m=(a,b)[flags[x]]
            old=d[:]
            for i,j in enumerate(m):d[j]=old[i]
        return out
    for rep in range(100000):
        for src,dst in pools:
            rng.shuffle(dst)
            for x,y in zip(src,dst,strict=True):a[x]=y
        rng.shuffle(x1)
        b=a[:]
        for x,y in zip(x0,x1):b[x],b[y]=b[y],b[x]
        msg=dec(data['W1'][78:87])
        if not msg:continue
        assert sorted(a)==sorted(b)==list(range(83)) and sum(x!=y for x,y in zip(a,b))==14
        assert all(not H[(a,b)[flags[x]][x]] for x in range(83) if H[x])
        assert enc(msg)==data['W1'][78:87]
        assert enc([6]+msg)==data['E2'][52:62]
        for row in data.values():
            for i in [h]+list(range(26,len(row),26)):
                ct=row[i:i+2]
                assert enc(dec(ct))==ct
        # If both continuations are readable, test the next input prediction physically.
        left=dec(data['W1'][78:88]);right=dec(data['E2'][52:63])
        if not left or not right:continue
        assert left[-1]!=right[-1]
        forecast=enc(right[1:])[-1]
        assert forecast==a[data['E2'][62]]==57 and data['W1'][87]==10
        return dict(h=h,key=[H,flags,a,b],key_hash=hashlib.sha256(bytes(H+flags+a+b)).hexdigest(),tries=rep+1,left=left,right=right,forecast_if_equal=forecast,actual=data['W1'][87])
    return dict(h=h,tries=100000)
rr=[solve(r) for r in json.loads(F.read_bytes())['results'] if not r['shift'] and r['name']=='nine' and r['width']==37]
print([{k:v for k,v in r.items() if k!='key'} for r in rr])
P.with_suffix('.json').write_text(json.dumps(dict(results=rr,seed=21261,hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in (P,C,F)},coordinates='Raw starts h and each multiple of 26, first two cells each plus W1[78:88), E2[52:63). Exposed next character used to require readability only.')))
