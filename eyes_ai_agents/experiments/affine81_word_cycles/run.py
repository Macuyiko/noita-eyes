from pathlib import Path
from collections import deque
import hashlib,itertools,json,random,time

P=Path(__file__).resolve().parent; R=P.parent.parent
WINDOWS=[('E2',39,71,'E2',74,106),('E4',57,90,'E5',58,91),
         ('E4',68,102,'W4',71,105),('E1',33,50,'W1',33,50)]
ORDER=2*81*80*78*72*54
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def extract(rows):
    out=[]
    for a,s,e,b,t,u in WINDOWS:
        m={};reverse={}
        for x,y in zip(rows[a][s:e],rows[b][t:u]):
            assert m.get(x,y)==y and reverse.get(y,x)==x
            m[x]=y;reverse[y]=x
        out.append(m)
    return out

def cycles(m):
    done=set();out=[]
    for a in sorted(m):
        if a in done:continue
        path=[];local={};v=a
        while v in m and v not in done and v not in local:
            local[v]=len(path);path.append(v);v=m[v]
        if v in local:out.append(path[local[v]:])
        done.update(path)
    return out

def search(maps,n=83,order=ORDER,minimum=7,depth=8,cap=50000,seconds=30):
    gens=maps+[{v:k for k,v in m.items()} for m in maps]
    inverse=lambda i:(i+len(maps))%len(gens)
    initial=tuple((i,i) for i in range(n))
    queue=deque([(initial,-1,())]);seen={(initial,-1)}
    stats=dict(retained=1,expanded=0,attempted=0,domain_prunes=0,duplicates=0,max_depth=0)
    start=time.monotonic()
    while queue:
        if time.monotonic()-start>seconds:
            return dict(status='UNKNOWN_TIME',stats=stats)
        state,last,word=queue.popleft()
        if len(word)==depth:continue
        stats['expanded']+=1
        for j,g in enumerate(gens):
            if last>=0 and j==inverse(last):continue
            stats['attempted']+=1
            new=tuple((x,g[y]) for x,y in state if y in g)
            if len(new)<minimum:
                stats['domain_prunes']+=1;continue
            key=(new,j)
            if key in seen:
                stats['duplicates']+=1;continue
            if len(seen)>=cap:return dict(status='UNKNOWN_STATES',stats=stats)
            seen.add(key);nw=word+(j,)
            stats['retained']+=1;stats['max_depth']=max(stats['max_depth'],len(nw))
            bad=[c for c in cycles(dict(new)) if order%len(c)]
            if bad:return dict(status='OBSTRUCTION',word=nw,cycle=bad[0],stats=stats)
            queue.append((new,j,nw))
    return dict(status='NO_OBSTRUCTION_BOUNDED',stats=stats)

def vector(i):return [(i//(3**k))%3 for k in range(4)]
def action(A,b,swap=False):
    result=[]
    for x in range(81):
        v=vector(x)
        y=[(sum(a*z for a,z in zip(row,v))+t)%3 for row,t in zip(A,b)]
        result.append(sum(z*3**i for i,z in enumerate(y)))
    result += [82,81] if swap else [81,82]
    assert sorted(result)==list(range(83))
    return result

def fixtures():
    out=[]
    for seed in range(8):
        rng=random.Random(310000+seed);label=list(range(83));rng.shuffle(label)
        full=[];keys=[]
        for k in range(4):
            A=[[int(i==j) for j in range(4)] for i in range(4)];b=[0]*4
            if k==3:A[0][1]=1
            else:
                for _ in range(24):
                    i,j=rng.sample(range(4),2);c=rng.choice([1,2])
                    A[i]=[(x+c*y)%3 for x,y in zip(A[i],A[j])]
                b=[rng.randrange(3) for _ in range(4)]
            raw=action(A,b,swap=(k<3 and bool(rng.randrange(2))))
            renamed={label[x]:label[y] for x,y in enumerate(raw)}
            full.append(renamed);keys.append({'A':A,'b':b,'raw_action':raw})
        maps=[]
        for k,size in enumerate([26,30,29,14]):
            if k==3:
                fixed=[x for x in range(83) if full[k][x]==x]
                moved=[x for x in range(83) if full[k][x]!=x]
                domain=rng.sample(fixed,10)+rng.sample(moved,4)
            else:domain=rng.sample(range(83),size)
            maps.append({x:full[k][x] for x in domain})
        out.append({'seed':310000+seed,'labeling':label,'keys':keys,'full':full,'maps':maps})
    return out

def direct(maps,n,order,depth):
    gs=maps+[{v:k for k,v in m.items()} for m in maps]
    for length in range(1,depth+1):
        for word in itertools.product(range(len(gs)),repeat=length):
            if any(b==(a+len(maps))%len(gs) for a,b in zip(word,word[1:])):continue
            result={}
            for x in range(n):
                y=x
                for j in word:
                    if y not in gs[j]:break
                    y=gs[j][y]
                else:result[x]=y
            if any(order%len(c) for c in cycles(result)):return True
    return False

def main():
    rng=random.Random(310900)
    tiny=[]
    for k in range(24):
        maps=[]
        for _ in range(2):
            p=list(range(4));rng.shuffle(p);maps.append(dict(enumerate(p)))
        got=search(maps,n=4,order=2,minimum=3,depth=4)
        truth=direct(maps,4,2,4)
        assert (got['status']=='OBSTRUCTION')==truth
        tiny.append({'maps':maps,'result':got,'direct_obstruction':truth})
    negative=[{i:(-i)%7 for i in range(7)},{i:(1-i)%7 for i in range(7)}]
    ng=search(negative)
    assert ng['status']=='OBSTRUCTION' and len(ng['word'])==2 and len(ng['cycle'])==7
    plants=fixtures()
    for plant in plants:
        plant['result']=search(plant['maps'])
        assert plant['result']['status']!='OBSTRUCTION'
    rows=json.loads((R/'data/corpus.json').read_text())['full']
    assert sum(map(len,rows.values()))==1036
    actual_maps=extract(rows)
    actual=search(actual_maps)
    controls=[]
    for seed in range(16):
        rng=random.Random(310100+seed);rename=list(range(83));rng.shuffle(rename)
        changed={name:[rename[x] for x in row] for name,row in rows.items()}
        maps=extract(changed);got=search(maps)
        assert got['status']==actual['status'] and got['stats']==actual['stats']
        controls.append({'rename':rename,'result':got})
    serial=lambda x:hashlib.sha256(json.dumps(json.loads(json.dumps(x)),sort_keys=True,separators=(',',':')).encode()).hexdigest()
    result={'hashes':{str(path.relative_to(R)):sha(path) for path in
                     [R/'data/corpus.json',P/'PLAN.md',Path(__file__),P.parent/'affine_orbit_stutter/result.json']},
            'group_order':ORDER,'windows':WINDOWS,'actual_maps':actual_maps,'actual':actual,
            'plants':plants,'plant_input_key_sha256':serial(plants),
            'negative':{'maps':negative,'result':ng},'tiny':tiny,'controls':controls}
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Actual:',actual)
    print('Plants:',[x['result']['status'] for x in plants])
    print('Negative:',ng)

if __name__=='__main__':main()
