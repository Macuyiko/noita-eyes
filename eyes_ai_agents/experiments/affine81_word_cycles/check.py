from pathlib import Path
import hashlib,itertools,json

P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((P/'result.json').read_text())
for name,digest in r['hashes'].items():assert sha(R/name)==digest
rows=json.loads((R/'data/corpus.json').read_text())['full']
assert sum(map(len,rows.values()))==1036
ORDER=2*3**4
for i in range(4):ORDER*=3**4-3**i
assert ORDER==r['group_order']
assert ORDER%7 and ORDER%11 and ORDER%13==0

def dictionaries(maps):return [{int(k):v for k,v in m.items()} for m in maps]
def arrays(maps,n):
    out=[]
    for m in dictionaries(maps):
        a=[-1]*n; b=[-1]*n
        for x,y in m.items():
            assert a[x]<0 and b[y]<0;a[x]=y;b[y]=x
        out.append(tuple(a))
    for m in dictionaries(maps):
        b=[-1]*n
        for x,y in m.items():b[y]=x
        out.append(tuple(b))
    return out

def badcycle(p,order):
    for start in range(len(p)):
        y=start
        for k in range(1,len(p)+1):
            y=p[y]
            if y<0:break
            if y==start:
                if order%k:return k
                break
    return None

def enumerate_states(maps,n=83,order=ORDER,minimum=7,depth=8):
    gs=arrays(maps,n);m=len(maps)
    states=[(tuple(range(n)),-1,())];known={(states[0][0],-1)}
    head=0;stats=dict(retained=1,expanded=0,attempted=0,domain_prunes=0,duplicates=0,max_depth=0)
    while head<len(states):
        current,last,word=states[head];head+=1
        if len(word)>=depth:continue
        stats['expanded']+=1
        for j,b in enumerate(gs):
            if last>=0 and j==(last+m)%len(gs):continue
            stats['attempted']+=1
            p=tuple(b[current[x]] if current[x]>=0 else -1 for x in range(n))
            if sum(v>=0 for v in p)<minimum:
                stats['domain_prunes']+=1;continue
            key=(p,j)
            if key in known:stats['duplicates']+=1;continue
            assert len(known)<50000
            known.add(key);nextword=word+(j,)
            stats['retained']+=1;stats['max_depth']=max(stats['max_depth'],len(nextword))
            bad=badcycle(p,order)
            if bad:return {'status':'OBSTRUCTION','stats':stats,'word':nextword,'length':bad},states
            states.append((p,j,nextword))
    return {'status':'NO_OBSTRUCTION_BOUNDED','stats':stats},states

def compare(maps,saved,**kwargs):
    got,states=enumerate_states(maps,**kwargs)
    assert got['status']==saved['status'] and got['stats']==saved['stats']
    if got['status']=='OBSTRUCTION':
        assert list(got['word'])==saved['word'] and got['length']==len(saved['cycle'])
        gs=arrays(maps,kwargs.get('n',83))
        for a,b in zip(saved['cycle'],saved['cycle'][1:]+saved['cycle'][:1]):
            x=a
            for j in saved['word']:x=gs[j][x];assert x>=0
            assert x==b
    return states

actual=[]
for a,s,e,b,t,u in r['windows']:
    assert e-s==u-t
    result={};rev={}
    for i in range(e-s):
        x,y=rows[a][s+i],rows[b][t+i]
        assert result.get(x,y)==y and rev.get(y,x)==x
        result[x]=y;rev[y]=x
    actual.append(result)
assert actual==dictionaries(r['actual_maps'])
states=compare(actual,r['actual'])
assert len(states)==73 and r['actual']['stats']['expanded']==73
assert max(len(w) for p,j,w in states)==3<8

serial=json.dumps(r['plants'],sort_keys=True,separators=(',',':')).encode()
assert hashlib.sha256(serial).hexdigest()==r['plant_input_key_sha256']
for plant in r['plants']:
    label=plant['labeling'];assert sorted(label)==list(range(83))
    full=dictionaries(plant['full']);partial=dictionaries(plant['maps'])
    for j,key in enumerate(plant['keys']):
        A=key['A'];b=key['b'];result=[None]*83
        for v in itertools.product(range(3),repeat=4):
            x=sum(c*3**i for i,c in enumerate(v))
            output=b[:]
            for col in range(4):
                for row in range(4):output[row]+=v[col]*A[row][col]
            y=sum((c%3)*3**i for i,c in enumerate(output));result[x]=y
        result[81:]=key['raw_action'][81:]
        assert result==key['raw_action'] and sorted(result)==list(range(83))
        assert full[j]=={label[x]:label[y] for x,y in enumerate(result)}
        assert all(full[j][x]==y for x,y in partial[j].items())
    assert [len(x) for x in partial]==[26,30,29,14]
    assert sum(x==y for x,y in partial[3].items())==10
    compare(partial,plant['result'])
compare(r['negative']['maps'],r['negative']['result'])
for tiny in r['tiny']:
    maps=dictionaries(tiny['maps']);compare(maps,tiny['result'],n=4,order=2,minimum=3,depth=4)
    gs=arrays(maps,4);exists=False
    for length in range(1,5):
        for word in itertools.product(range(4),repeat=length):
            if any(b==(a+2)%4 for a,b in zip(word,word[1:])):continue
            p=[]
            for x in range(4):
                for j in word:x=gs[j][x]
                p.append(x)
            exists|=bool(badcycle(p,2))
    assert exists==tiny['direct_obstruction']
for control in r['controls']:
    rename=control['rename'];assert sorted(rename)==list(range(83))
    changed=[{rename[x]:rename[y] for x,y in m.items()} for m in actual]
    compare(changed,control['result'])

receipt={'status':'PASS','actual_retained_states':len(states),'saturated_before_depth_limit':True,
         'known_affine_fixtures':8,'tiny_full_word_oracles':24,'global_label_invariances':16,
         'result_sha256':sha(P/'result.json'),'checker_sha256':sha(Path(__file__))}
(P/'check.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
