import hashlib,itertools,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
NAMES=['E1','W1','E2'];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def first_bad(a,b):
    ab={};ba={}
    for j,(x,y) in enumerate(zip(a,b)):
        if (x in ab and ab[x]!=y) or (y in ba and ba[y]!=x):return j
        ab[x]=y;ba[y]=x
    return None
def constraints(raw):
    out={}
    for ai,a in enumerate(NAMES):
        for b in NAMES[ai:]:
            rows=[]
            for i in range(1,len(raw[a])):
                for j in range(i+1 if a==b else 1,len(raw[b])):
                    k=first_bad(raw[a][i-1:],raw[b][j-1:])
                    if k is not None:rows.append([i,j,k])
            out[a+'/'+b]=sorted(rows,key=lambda x:(x[2],x[0],x[1]))
    return out
def conflict(text,sa,sb,rules):
    for i,j,k in rules:
        if text[sa+i:sa+i+k]==text[sb+j:sb+j+k]:return [i,j,k]
    return None
def positions(text,prefix):
    out=[];p=text.find(prefix)
    while p>=0:out.append(p);p=text.find(prefix,p+1)
    return out
def search(text,prefixes,raw,rules):
    selfcases={n:{} for n in NAMES};paircases={};groups=[];survivors=[];count=0;limited=False
    for prefix in prefixes:
        starts=positions(text,prefix);domains={}
        for n in NAMES:
            domains[n]=[p for p in starts if len(text)-p>=len(raw[n])]
            for p in domains[n]:selfcases[n][str(p)]=conflict(text,p,p,rules[n+'/'+n])
        kept={n:[p for p in domains[n] if selfcases[n][str(p)] is None] for n in NAMES}
        group=dict(prefix=prefix,domains=domains,kept=kept,eligible_triples=0,survivors=0)
        for triple in itertools.product(*(kept[n] for n in NAMES)):
            count+=1
            if count>1_000_000:limited=True;break
            if len({text[p+24] for p in triple})<3:continue
            group['eligible_triples']+=1;ok=True
            for ai,bi in [(0,1),(0,2),(1,2)]:
                a,b=NAMES[ai],NAMES[bi];pa,pb=triple[ai],triple[bi];key=f'{a}:{pa}/{b}:{pb}'
                if key not in paircases:
                    if len(paircases)>=1_000_000:limited=True;ok=False;break
                    paircases[key]=conflict(text,pa,pb,rules[a+'/'+b])
                if paircases[key] is not None:ok=False;break
            if ok:survivors.append(dict(prefix=prefix,starts=dict(zip(NAMES,triple))));group['survivors']+=1
            if limited:break
        groups.append(group)
        if limited:break
    return dict(selfcases=selfcases,paircases=paircases,groups=groups,survivors=survivors,cartesian_considered=count,limited=limited)
def main():
    # Supplied fresh physical keys; no actual/source inference in calibration.
    rng=random.Random(251001);initial=list(range(83));rng.shuffle(initial);perms={}
    for i,ch in enumerate('abcdefghijklmnopqrstuvwxyz'):
        head=i+1;tail=[j for j in range(83) if j!=head];rng.shuffle(tail);perms[ch]=[head]+tail
    lengths=dict(zip(NAMES,[98,102,117]));plain={};raw={};prefix='abcdefghijklmnopqrstuvwx'
    for n,ch in zip(NAMES,'abc'):
        plain[n]=prefix+ch+''.join(rng.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(lengths[n]-25))
        deck=initial[:];raw[n]=[]
        for char in plain[n]:deck=[deck[i] for i in perms[char]];raw[n].append(deck[0])
        assert all(a!=b for a,b in zip(raw[n],raw[n][1:]))
    text='zz'.join(plain.values());truth={};p=0
    for n in NAMES:truth[n]=p;p+=len(plain[n])+2
    cr=constraints(raw);cal=search(text,[prefix],raw,cr)
    assert any(x['starts']==truth for x in cal['survivors']) and not cal['limited']
    assert first_bad([1,0,1],[0,1,0]) is None and first_bad([1,0,1],[0,1,2])==2
    # Same source word aa at internal starts1/2; two-cycle positive/damage.
    def mini(row):
        return first_bad(row[0:],row[1:])
    assert mini([1,0,1,0]) is None and mini([1,0,1,2])==2
    cp=R/'data/corpus.json';assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    c=json.loads(cp.read_text())['full'];assert sum(map(len,c.values()))==1036
    rawactual={n:c[n][1:] for n in NAMES};rules=constraints(rawactual)
    prior=P.parent/'source_prefix_tree/result.json';old=json.loads(prior.read_text(encoding='utf-8'));assert old['corpus_sha256']==sha(cp)
    sources={};receipts={}
    for mode in ['fi_letters','fi_space']:
        path=R/old['normalized'][mode]['path'];assert sha(path)==old['normalized'][mode]['sha256']
        text=path.read_text(encoding='utf-8');prefixes=[x['prefix'] for x in old['sources'][mode]['p24']]
        sources[mode]=search(text,prefixes,rawactual,rules);receipts[mode]=dict(path=str(path.relative_to(R)),sha256=sha(path))
    result=dict(corpus_sha256=sha(cp),code_sha256=sha(Path(__file__)),plan_sha256=sha(P/'PLAN.md'),prior_sha256=sha(prior),normalized=receipts,rules=rules,sources=sources,calibration=dict(initial=initial,permutations=perms,plain=plain,raw=raw,source='zz'.join(plain.values()),truth=truth,rules=cr,result=cal))
    (P/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({mode:dict(candidates={n:len(cases) for n,cases in r['selfcases'].items()},self_survivors={n:sum(v is None for v in cases.values()) for n,cases in r['selfcases'].items()},pairs=len(r['paircases']),survivors=len(r['survivors']),limited=r['limited'],cartesian=r['cartesian_considered']) for mode,r in sources.items()}))
if __name__=='__main__':main()
