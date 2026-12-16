from physical import *
import hashlib,random,math

def eligible(rows,group,k):
    words=[[v for v in row if v in group] for row in rows]
    branches={}
    for w in words:
        if any(a==b for a,b in zip(w,w[1:])):return False
        for i,c in enumerate(w):branches.setdefault(tuple(w[:i]),set()).add(c)
    return all(len(children)<=k for children in branches.values())

def trace(z,w,deck):
    d=deck.copy();r=[]
    for u in w:
        h=2*u+1;t=h+1;s=z[u];r.append(d[h])
        d[h],d[t],d[s]=d[s],d[h],d[t]
    return r

def brute(rows,group,k):
    words=[[v for v in row if v in group] for row in rows]
    for z in itertools.product(*(range(2*i+1) for i in range(k))):
        for initial in itertools.permutations(group):
            for w in words:
                d=list(initial)
                for c in w:
                    h=d.index(c)
                    if h%2!=1:break
                    u=(h-1)//2;t=h+1;s=z[u]
                    d[h],d[t],d[s]=d[s],d[h],d[t]
                else:continue
                break
            else:return True
    return False

def main():
    rng=random.Random(1005);records=[]
    for trial in range(6):
        for k in [1,2,3,4]:
            n=2*k+4;z=[rng.randrange(2*u+1) for u in range(k)]
            group=rng.sample(range(n),2*k+1);out=list(set(range(n))-set(group))
            rows=[]
            for p in range(4):
                trace_row=trace(z,rng.choices(range(k),k=12),group)
                row=[]
                for c in trace_row:
                    if rng.randrange(3)==0:row.append(rng.choice(out))
                    row.append(c)
                rows.append(row)
            tag='fixture'; generate(rows,n,k,tag)
            candidates={tuple(map(int,l.split())) for l in (HERE/(tag+'.sets')).read_text().splitlines()}
            direct={g for g in itertools.combinations(range(n),2*k+1) if eligible(rows,set(g),k)}
            assert direct==candidates
            physical(rows,k,tag,tag+'.sets')
            winners={tuple(map(int,l.split())) for l in (HERE/(tag+'.fits')).read_text().splitlines()}
            assert tuple(sorted(group)) in winners
            if k<=2:assert winners=={g for g in direct if brute(rows,g,k)}
            records.append([trial,k,len(candidates),len(winners)])
    # Full-size common-entry source, with exactly the 37-input decomposition tested.
    lengths=list(map(len,json.loads((ROOT/'data/corpus.json').read_bytes())['full'].values()))
    size_list=[4]*8+[5];base=list(range(83));rng.shuffle(base);chart=[0]*41
    start=4;groups=[];expected=[]
    for root,k in enumerate(size_list):
        us=list(range(start,start+k));slots=[root]+[v for u in us for v in (2*u+1,2*u+2)]
        groups.append(us);expected.append(tuple(sorted(base[v] for v in slots)))
        for j,u in enumerate(us):
            chart[u]=slots[rng.randrange(2*j+1)]
        start+=k
    for attempt in range(1000):
        words=[rng.choices(range(4,41),k=n) for n in lengths]
        rows=[trace(chart,w,base) for w in words]
        if len(set(itertools.chain.from_iterable(rows)))==83:break
    else:raise RuntimeError('incomplete synthetic coverage')
    for k in [4,5]:
        known=[g for g,us in zip(expected,groups) if len(us)==k];tag='plant%d'%k
        assert all(eligible(rows,set(g),k) for g in known)
        (HERE/(tag+'.sets')).write_text(''.join(' '.join(map(str,g))+'\n' for g in known))
        nums=physical(rows,k,tag,tag+'.sets')
        assert nums[1:]==[len(known),len(known)]
    (HERE/'controls.json').write_text(json.dumps(dict(fixtures=records,chart=chart,deck=base,words=words,expected=expected,attempt=attempt)))
if __name__=='__main__':main()
