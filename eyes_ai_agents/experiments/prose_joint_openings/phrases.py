from run import prev,H,HERE,AL,random,re,json,Path,subprocess,tempfile,os
from collections import Counter

def pat(values):
    result=[];last={}
    for i,c in enumerate(values):result.append(i-last[c] if c in last else 0);last[c]=i
    return bytes(result)

def main():
    corpus=json.loads(prev.FILES[0].read_bytes());ns=[len(corpus['full'][k])-1 for k in corpus['names']];assert sum(ns)==1027
    book=prev.FILES[1].read_text().strip();grimm=' '.join(re.findall('[a-z]+',re.split(r'(?m)^\*\*\* (?:START|END) OF THE PROJECT GUTENBERG EBOOK.*$',prev.FILES[2].read_text(encoding='utf-8-sig'))[1].lower()));ops=[list(range(82,-1,-2))+list(range(1,82,2)),[pow((i+37)%83,81,83) for i in range(83)]]
    def enc(txt,deck,b):
        c=[];f=deck[:]
        for ch in txt:
            p=AL.index(ch);c.append(f[p]);f=f[37:]+f[:37] if p else [f[i] for i in b]
        return c
    groups={};datasets=[];natural=json.loads((HERE/'natural_scope.json').read_text());check=json.loads((HERE/'natural.json').read_text())
    lengths=(12,16,24,32);rename=random.Random(8890).sample(range(83),83)
    for case,seed in enumerate((118331,118332,118321,118322)):
        rng=random.Random(seed);deck=rng.sample(range(83),83);act=case%2
        if case<2:starts=[rng.randrange(len(book)-n+1) for n in ns];texts=[book[o:o+n] for o,n in zip(starts,ns)];decks=[rng.sample(range(83),83) for _ in ns]
        else:starts=natural['cases'][case-2]['starts'];texts=[grimm[o:o+n] for o,n in zip(starts,ns)];decks=[deck]*9
        ct=[enc(t,d,ops[act]) for t,d in zip(texts,decks)];digest=H(b''.join(map(bytes,ct)))
        if case>=2:assert digest==check['cases'][case-2]['cipher']
        for rev in (False,True):
            qs=[]
            for n,row in enumerate(ct):
                rr=row[::-1] if rev else row
                for L in lengths:
                    for j in range(len(rr)-L+1):
                        sig=pat(rr[j:j+L]);assert sig==pat([rename[x] for x in rr[j:j+L]])
                        if not rev and j%17==0:assert sig==pat(enc(texts[n][j:j+L],list(range(83)),ops[act]))
                        qs.append((n,j,L,groups.setdefault(sig,len(groups)),L-sig.count(0)))
            datasets.append((seed,rev,act,texts,starts,digest,[H(bytes(d)) for d in decks],qs))
    with tempfile.TemporaryDirectory(dir=Path(os.environ['LOCALAPPDATA'])/'Temp/opencode') as tmp:
        f=Path(tmp);(f/'phrases.cpp').write_bytes((HERE/'phrases.cpp').read_bytes());(f/'book').write_text(book);(f/'query').write_text(str(len(groups))+'\n'+'\n'.join(' '.join(map(str,[len(sig),*sig])) for sig in groups));
        def call(exe,*args):subprocess.run(['docker','run','--rm','--cpus=2','--mount',f'type=bind,source={tmp},target=/w','-w','/w','--entrypoint',exe,prev.IMAGE,*map(str,args)],timeout=200,check=True)
        call('g++','-O3','-std=c++17','phrases.cpp','-o','phrases');call('timeout',180,'./phrases');hits={}
        for line in (f/'hits').read_text().splitlines():
            a,i,c,o,m=map(int,line.split());hits[a,i]=c,o,m
    sigs=list(groups);result=dict(ngroups=len(groups),hashes={str(p.relative_to(prev.ROOT)):H(p.read_bytes()) for p in [HERE/'phrases.cpp',HERE/'phrases.py',HERE/'PHRASE_PLAN.md',HERE/'natural_scope.json',*prev.FILES[:3]]},cases=[])
    for seed,rev,act,texts,starts,digest,decks,qs in datasets:
        counts=Counter();ranks=[[] for _ in texts]
        for n,j,L,i,R in qs:
            split='train' if n<7 else 'reserve';tag=f'{split}/{L}/';counts[tag+'windows']+=1;truth=texts[n][j:j+L];inside=not rev and truth in book
            if inside:counts[tag+'in_index']+=1
            options=set();many=False
            for a in range(2):
                c,o,m=hits[a,i];many|=bool(m)
                if c:options.add(book[o:o+L]);assert o>=0
            if inside:assert hits[act,i][0]>0
            if not many and len(options)==1:
                pred=options.pop();counts[tag+'single']+=1;ranks[n].append((L,R,-j,pred));
                if not rev and pred==truth:counts[tag+'correct']+=1
            elif not options:counts[tag+'no_candidate']+=1
        primary=[]
        for n,rr in enumerate(ranks):
            if not rr:primary.append(None);continue
            L,R,z,guess=max(rr);j=-z;primary.append(dict(raw_start=1+j,L=L,repeats=R,pred=guess,correct=(guess==texts[n][j:j+L] if not rev else None)))
        result['cases'].append(dict(seed=seed,reversed=rev,starts=starts,source_cipher_sha=digest,decks=decks,action=H(bytes(ops[act])),counts=counts,primary=primary));print(seed,rev,[(p['L'],p['correct']) if p else None for p in primary],flush=True)
    # Literal secondary audit on entire index restricted to two chosen
    # fingerprints: regenerate emitted slots independently in scalar Python
    # for sparse sampled starts on both actions; every match must be catalogued.
    for start in random.Random(118337).sample(range(len(book)-32),2048):
        for a in range(2):
            col=enc(book[start:start+32],list(range(83)),ops[a]);
            for L in lengths:
                i=groups.get(pat(col[:L]));
                if i is not None:
                    c,o,m=hits[a,i];assert c>0 and (m or book[start:start+L]==book[o:o+L])
    (HERE/'phrases.json').write_text(json.dumps(result,indent=1))


if __name__=='__main__':main()
