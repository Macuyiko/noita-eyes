from run import HERE,prev,H,AL,json,os,tempfile,Path,subprocess,re,random
from collections import Counter
import math


def main():
    raw,holmes,grimm,_=[p.read_bytes() for p in prev.FILES];c=json.loads(raw);real=[c['full'][k][1:] for k in c['names']];ns=list(map(len,real));assert sum(ns)==1027;book=holmes.decode().strip();text=' '.join(re.findall('[a-z]+',re.split(r'(?m)^\*\*\* (?:START|END) OF THE PROJECT GUTENBERG EBOOK.*$',grimm.decode('utf-8-sig'))[1].lower()));
    def random_map(rng):
        while True:
            p=rng.sample(range(83),83)
            if p.index(0)>=27:return p
    programs=[];background=[];strides=(27,31,37,41);faro=[0]+[x for pair in zip(range(1,42),range(42,83)) for x in pair];rng=random.Random(118341)
    for s in strides:
        programs += [(s,[p]) for p in (list(range(82,-1,-2))+list(range(1,82,2)),[pow((i+s)%83,81,83) for i in range(83)],[(j if j<41 else 123-j) for j in [(i+s)%83 for i in range(83)]],[faro[(i+s)%83] for i in range(83)])];background.append((s,[random_map(rng) for _ in range(8)]))
    profiles=programs+background;cases=[];meta=[]
    def enc(s,b,strings):
        rows=[]
        for word in strings:
            deck=list(range(83));row=[]
            for ch in word:
                p=AL.index(ch);row.append(deck[p]);deck=[deck[k] for k in b] if not p else deck[s:]+deck[:s]
            rows.append(row)
        return rows
    def source(seed):
        r=random.Random(seed);ss=[text.index(' ',r.randrange(len(text)//10,len(text)*9//10))+1 for _ in ns];p=[list(text[o:o+n]) for o,n in zip(ss,ns)]
        for i in range(1,9):p[i][:2]=p[0][:2]
        for i in (1,2):p[i][:24]=p[0][:24]
        for i in (4,5,6,7,8):p[i][:5]=p[3][:5]
        for i in (6,7,8):p[i][:9]=p[4][:9]
        for i in (7,8):p[i][:20]=p[6][:20]
        return p
    for a,(s,bs) in enumerate(programs):
        for j in range(12):
            seed=118400+12*a+j;cases.append(enc(s,bs[0],source(seed)));meta.append(('plant',a,seed))
    for j in range(48):
        seed=118700+j;cases.append(enc(strides[j%4],random_map(random.Random(seed)),source(seed)));meta.append(('negative',None,seed))
    for i,rec in enumerate(json.loads((HERE/'natural_scope.json').read_bytes())['cases']):
        a=8+i;s,bs=programs[a];cases.append(enc(s,bs[0],[text[o:o+n] for o,n in zip(rec['starts'],ns)]));meta.append(('natural',a,rec['seed']))
    with tempfile.TemporaryDirectory(dir=Path(os.environ['LOCALAPPDATA'])/'Temp/opencode') as t:
        d=Path(t);(d/'book').write_text(book);(d/'p.cpp').write_bytes((HERE/'profiles.cpp').read_bytes());rul=' '.join(map(str,[20,*(v for s,bs in profiles for v in (s,len(bs),*(x for b in bs for x in b)))]));(d/'rules').write_text(rul)
        def call(exe,*args):subprocess.run(['docker','run','--rm','--cpus=2','--mount',f'type=bind,source={t},target=/w','-w','/w','--entrypoint',exe,prev.IMAGE,*map(str,args)],check=True,timeout=130)
        call('g++','-O3','-std=c++17','p.cpp','-o','p')
        def score(cases):
            (d/'cases').write_text('\n'.join(' '.join(map(str,[len(ct),*(v for row in ct for v in (len(row),*row))])) for ct in cases));call('timeout',120,'./p');return [list(map(float,l.split())) for l in (d/'scores').read_text().splitlines()]
        scores=score(cases);assert len(scores)==len(meta)
        # Independent physical forward deck & suffix-count scoring for an entire model.
        def tokens(ct):
            last={};a=b=0
            for i,c in enumerate(ct):
                n=i-last.get(c,-100);v=n if n<=24 else 0;last[c]=i
                if i>=26:yield (a,b,v)
                a,b=b,v
        s,bs=programs[8];train=Counter(tokens(enc(s,bs[0],[book])[0]));two=Counter();one=Counter();ctx=Counter();ctx2=Counter()
        for (a,b,v),n in train.items():two[b,v]+=n;one[v]+=n;ctx[a,b]+=n;ctx2[b]+=n
        total=sum(one.values());defprob={}
        for a in range(25):
            for b in range(25):
                for v in range(25):
                    q=(one[v]+1)/(total+25);p=(two[b,v]+32*q)/(ctx2[b]+32);defprob[a,b,v]=math.log((train[a,b,v]+32*p)/(ctx[a,b]+32))
        for i in (0,191,192,241):
            for k,seg in enumerate((cases[i][:7],cases[i][7:])):
                val=sum(defprob[x] for row in seg for x in tokens(row));assert abs(scores[i][32+2*k]-val)<1e-7
        def record(q,kind,a,seed):
            jobs=sorted(range(16),key=lambda k:-q[4*k]);w=jobs[0];reserve=sorted(range(16),key=lambda k:-q[4*k+2]);gap=q[4*w]-q[4*jobs[1]];bg=q[4*w]-max(q[4*k] for k in range(16,20));reserve_bg=q[4*w+2]-max(q[4*k+2] for k in range(16,20));return dict(kind=kind,actual=a,seed=seed,winner=w,rank=jobs.index(a)+1 if a is not None else None,marginal=max(range(16),key=lambda k:q[k*4+1]),reserve_rank=reserve.index(w)+1,gap=gap,background_gap=bg,reserve_bg=reserve_bg,strong=gap>=3 and bg>=3 and reserve_bg>0)
        rr=[record(q,*row) for q,row in zip(scores,meta)];counts=[sum(r['winner']==a for r in rr if r['kind']=='plant' and r['actual']==a) for a in range(16)];false=sum(r['strong'] for r in rr if r['kind']=='negative');gate=sum(counts)>=144 and min(counts)>=6 and false<=2
        if gate:
            path=HERE.parent/'short_lag_resync_audit/controls.json';controls=json.loads(path.read_bytes());assert len(controls)==32 and all(z['status']=='ADMITTED' for z in controls)
            added=score([real]+[[z['full'][k][1:] for k in c['names']] for z in controls]);target=[record(added[0],'eyes',None,None)]+[record(q,'Euler',None,z['seed']) for q,z in zip(added[1:],controls)];rr.extend(target);scores.extend(added);print('Eyes',target[0],'Euler strong',sum(r['strong'] for r in target[1:]),'control hash',H(path.read_bytes()))
        out=dict(counts=counts,correct=sum(counts),false_accepts=false,gate=gate,programs=H(rul.encode()),hashes={str(p.relative_to(prev.ROOT)):H(p.read_bytes()) for p in [HERE/'profiles.py',HERE/'profiles.cpp',HERE/'RULE_PLAN.md',HERE/'natural_scope.json',HERE.parent/'short_lag_resync_audit/controls.json',*prev.FILES[:3]]},records=rr,scores=scores);(HERE/'profiles.json').write_text(json.dumps(out,separators=(',',':')));print(counts,sum(counts),false,'correct stride',sum(r['winner']//4==r['actual']//4 for r in rr[:192]),'marginal',sum(r['marginal']==r['actual'] for r in rr[:192]),'natural',rr[240:242]);print('positive strong correct/false',sum(r['strong'] and r['rank']==1 for r in rr[:192]),sum(r['strong'] and r['rank']!=1 for r in rr[:192]))

if __name__=='__main__':main()
