from lag_two_matching import *
P=Path(__file__)
def main():
    data=json.loads(C.read_bytes())['full'];ct=[r[1:] for r in data.values()]
    starts=[(i,t) for i,r in enumerate(ct) for t in range(len(r)-2) if r[t]==r[t+2]]
    shifts=[d for d in range(-100,101) if all(10<=t+d<len(ct[i])-2 for i,t in starts)]
    pats=[[(i,t+d) for i,t in starts] for d in shifts]
    prefix=[]
    for i,r in enumerate(ct):
        prefix.append([next(t for t,(a,b) in enumerate(zip(r,s)) if a!=b) for s in ct[:i]])
    files=[P,C]
    results=dict(seed=21282,shifts=shifts,starts=starts,coords='body zero-based starts, add 1 to obtain raw. All nine full bodies. All common shifts retaining starts at body 10 or later; exposed.',reps=32768,controls={})
    rng=random.Random(21282)
    for name,file in [('en','english_grimm_source/en_space.txt'),('fi','lumikki_rank_source/fi_space.normalized.txt')]:
        src=P.parent/file;files.append(src)
        for spaced in (True,False):
            s=(' ' if spaced else '').join(src.read_text(encoding='utf8').split())
            alph=sorted(set(s))
            text=bytes(map(alph.index,s))
            hashes=hashlib.sha256();hist=[[0,0,0] for _ in shifts]
            for j in range(results['reps']):
                pt=[]
                for i,r in enumerate(ct):
                    t=rng.randrange(len(text)-len(r)+1)
                    x=bytearray(text[t:t+len(r)])
                    if i:
                        q=max(prefix[i])
                        x[:q]=pt[prefix[i].index(q)][:q]
                        used={pt[m][q] for m,p in enumerate(prefix[i]) if p==q}
                        while x[q] in used:x[q]=(x[q]+1)%len(alph)
                        assert all(x[:u]==pt[m][:u] and x[u]!=pt[m][u] for m,u in enumerate(prefix[i]))
                    pt.append(bytes(x));hashes.update(t.to_bytes(4,'little')+x)
                freq=Counter(r[t:t+3] for r in pt for t in range(len(r)-2))
                for k,pat in enumerate(pats):
                    sig=[pt[i][t:t+3] for i,t in pat]
                    if any(freq[x]!=sig.count(x) for x in sig):continue
                    hist[k][0]+=1
                    end=Counter((r[t],r[t+2]) for r in pt for t in range(len(r)-2))
                    dest=defaultdict(set)
                    pos=Counter()
                    for x,u,y in sig:dest[x].add(y);pos[x,y]+=1
                    amb={y for x,y in pos if len(dest[x])>1 or end[x,y]>pos[x,y]}
                    if len(amb)>3:continue
                    hist[k][1]+=1
                    # Distinct repeated-endpoint inputs require distinct landing slots unless
                    # two initial heads merge. A 3-cycle permits only one merge.
                    used=Counter(y for x,y in pos)
                    # Allow two preimages at each of up to three exceptional destinations.
                    # A further extra input anywhere can be explained by one merge.
                    extra=sum(max(0,n-1-int(y in amb)) for y,n in used.items())
                    extra-=min(3-len(amb),sum(n>1 and y not in amb for y,n in used.items()))
                    if extra>1:continue
                    hist[k][2]+=1
            base=hist[shifts.index(0)]
            print(name,spaced,base,[(min(z),sorted(z)[len(z)//2],max(z),sum(x<=b for x in z)) for b,z in zip(base,zip(*hist))],flush=True)
            results['controls'][name+str(spaced)]=dict(counts=hist,hash=hashes.hexdigest())
    results['hashes']={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in files+[P.with_name('lag_two_matching.py')]}
    P.with_suffix('.json').write_text(json.dumps(results,indent=2))
if __name__=='__main__':main()


