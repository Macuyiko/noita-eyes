from phrase_fold import *
import collections
A=Path(__file__);files=[A,C,P]
def read(n):
    f=A.with_name('phrase_'+n+'.json');files.append(f)
    j=json.loads(f.read_bytes())
    for name,val in j['hashes'].items():
        p=C if name==C.name else A.with_name(name)
        assert hashlib.sha256(p.read_bytes()).hexdigest()==val
    return j
stats={}
for n in ('key','trio','var'):
    records=read(n)['results'];patterns=set();eligible=collections.Counter();widths=collections.Counter()
    for r in records:
        key=r['key'];assert r['digest']==hashlib.sha256(json.dumps(key).encode()).hexdigest()
        deck=key['deck'];rows={int(k):v for k,v in key['rows'].items()}
        assert sorted(deck)==list(range(83))
        move={h:[v.index(i) for i in range(83)] for h,v in rows.items()}
        assert all(m[h] not in rows for h,m in move.items())
        W=words(None if n=='key' else 16)
        assignment={};canonical={};pattern=[]
        for k,tape in r['tape'].items():
            loc=[deck.index(c)for c in range(83)];assert len(tape)==len(W[k])==len(D[k])-1
            for i,h in enumerate(tape):
                assert assignment.setdefault(W[k][i],h)==h
                assert loc[D[k][1+i]]==h
                loc=[move[h][j] for j in loc]
                pattern.append(canonical.setdefault(h,len(canonical)))
        patterns.add(tuple(pattern));widths[len(canonical)]+=1
        for k,ct in D.items():
            if k in W:continue
            loc=[deck.index(c)for c in range(83)]
            for i,c in enumerate(ct[1:],1):
                h=loc[c]
                if h not in rows:break
                loc=[move[h][j]for j in loc]
            else:i=len(ct)
            eligible[k,i-1]+=1
    stats[n]=dict(count=len(records),shapes=len(patterns),width=dict(widths),other={str(k):v for k,v in eligible.items()})
    print(n,len(records),len(patterns),widths,max(i for k,i in eligible))
for n in ('fast','path','third','map'):read(n)
A.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files},coordinates='all nine raw1 to end or first unreadable, template W1 E2 optional E1',stats=stats))+'\n')
