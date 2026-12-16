import hashlib,itertools,json,random,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
SEEDS=[('E2',39,'E2',74,32),('E4',57,'E5',58,33),('E4',68,'W4',71,34)]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def cycles(n):
    yield ()
    yield from itertools.combinations(range(n),2)
    for a,b,c in itertools.combinations(range(n),3):yield (a,b,c);yield (a,c,b)
def act(c,v):return c[(c.index(v)+1)%len(c)] if v in c else v
def mapping(a,b):
    m={};inv={}
    for x,y in zip(a,b):
        if x in m and m[x]!=y or y in inv and inv[y]!=x:return None
        m[x]=y;inv[y]=x
    return m
def solve(a,b,length,n=83):
    old=mapping(a[:length],b[:length]);assert old is not None
    fit=mapping(a[length:length+4],b[length:length+4]);retained=[]
    if fit is not None:
        for c in cycles(n):
            m={x:act(c,y) for x,y in old.items()};inv={y:x for x,y in m.items()};ok=True
            for x,y in fit.items():
                if x in m and m[x]!=y or y in inv and inv[y]!=x:ok=False;break
                m[x]=y;inv[y]=x
            if ok:retained.append(list(c))
    queries=[]
    for at in range(length+4,len(a)):
        x=a[at];possible=set();unknown=False
        for c in retained:
            if x in old:possible.add(act(c,old[x]))
            elif fit is not None and x in fit:possible.add(fit[x])
            else:unknown=True;break
        pred=next(iter(possible)) if len(possible)==1 and not unknown else None
        queries.append({'offset':at,'source':x,'observed':b[at],'prediction':pred,'status':'NO_MODEL' if not retained else 'UNKNOWN' if pred is None else 'CORRECT' if pred==b[at] else 'WRONG'})
    return {'old_map':sorted(old.items()),'fit_pairs':list(zip(a[length:length+4],b[length:length+4])),'candidates':retained,'candidate_sha256':digest(retained),'queries':queries}
def physical(seed):
    rng=random.Random(seed);n=83;base=list(range(n));rng.shuffle(base);a=list(range(n));b=list(range(n));rng.shuffle(a);rng.shuffle(b);initial=[a[:],b[:]]
    r0={a[i]:b[i] for i in range(n)};allowed=[j for j in range(n) if j!=0 and base[j]!=0]
    left=[rng.choice(allowed) for _ in range(51)];right=left[:];right[31]=next(j for j in allowed if j!=left[31])
    outs=[[a[0]],[b[0]]];states=[a,b];r_after=None
    for t in range(51):
        for k,ops in enumerate([left,right]):
            d=[states[k][i] for i in base];j=ops[t];d[0],d[j]=d[j],d[0];states[k]=d;outs[k].append(d[0])
        if t==31:r_after={states[0][i]:states[1][i] for i in range(n)}
    tau={r0[x]:r_after[x] for x in r0};moved=sorted(x for x in tau if tau[x]!=x);assert len(moved)==3
    c=[moved[0],tau[moved[0]],tau[tau[moved[0]]]]
    result=solve(*outs,32);assert c in result['candidates'] and all(q['status']!='WRONG' for q in result['queries'])
    return {'seed':seed,'base':base,'initial':initial,'selectors':[left,right],'traces':outs,'true_correction':c,'key_sha256':digest([base,initial]),'input_sha256':digest(outs),'result':result}
def main():
    assert sum(1 for _ in cycles(83))==187166
    tiny=[]
    for n in range(3,7):
        expected=set()
        for perm in itertools.permutations(range(n)):
            moved=[i for i in range(n) if perm[i]!=i]
            if not moved or len(moved)==2 or len(moved)==3 and all(perm[perm[i]]!=i for i in moved):expected.add(perm)
        got={tuple(act(c,i) for i in range(n)) for c in cycles(n)};assert got==expected;tiny.append([n,len(got)])
    plants=[physical(342000+i) for i in range(12)]
    a=list(range(8))+[0,1,3,4]+[2,5];b=list(range(8))+[1,2,4,5]+[0,3];negative=solve(a,b,8,8);assert not negative['candidates']
    rows=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,rows.values()))==1036
    cases=[]
    for pa,sa,pb,sb,length in SEEDS:
        count=min(len(rows[pa])-sa,len(rows[pb])-sb);a=rows[pa][sa:sa+count];b=rows[pb][sb:sb+count];assert count>=length+4
        cases.append({'seed':[pa,sa,pb,sb,length],'aligned_length':count,'result':solve(a,b,length)})
    # Invariance checks need the complete candidate fits, but store only hashes/counts.
    controls=[]
    for i in range(16):
        rng=random.Random(342100+i);rename=list(range(83));rng.shuffle(rename);renamed={name:[rename[v] for v in row] for name,row in rows.items()};answers=[]
        for case in cases:
            pa,sa,pb,sb,length=case['seed'];count=case['aligned_length'];out=solve(renamed[pa][sa:sa+count],renamed[pb][sb:sb+count],length)
            expected=set()
            for c in case['result']['candidates']:
                d=[rename[v] for v in c]
                if len(d)==2:d.sort()
                elif len(d)==3:
                    at=d.index(min(d));d=d[at:]+d[:at]
                expected.add(tuple(d))
            assert set(map(tuple,out['candidates']))==expected
            for x,y in zip(case['result']['queries'],out['queries']):assert x['status']==y['status'] and y['prediction']==(None if x['prediction'] is None else rename[x['prediction']])
            answers.append({'candidate_count':len(out['candidates']),'candidate_sha256':out['candidate_sha256'],'queries':out['queries']})
        controls.append({'seed':342100+i,'rename':rename,'input_sha256':digest(renamed),'answers':answers})
    r={'hashes':{str(p.relative_to(ROOT)):sha(p) for p in [ROOT/'data/corpus.json',P/'PLAN.md',Path(__file__)]},'tiny':tiny,'plants':plants,'negative':negative,'cases':cases,'controls':controls,'terminal':True}
    assert not (P/'result.json').exists();(P/'result.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({'cases':[{'seed':c['seed'],'candidates':len(c['result']['candidates']),'statuses':{s:sum(q['status']==s for q in c['result']['queries']) for s in ['CORRECT','WRONG','UNKNOWN','NO_MODEL']}} for c in cases],'plants':[len(p['result']['candidates']) for p in plants]}))
if __name__=='__main__':main()
