from collections import defaultdict,Counter
from itertools import combinations
from suffix import run_suite,fields
from run import prev,H,HERE,AL,random,re,sys,json,Path,subprocess,tempfile,os


def lcp(x,y):return next((i for i,(a,b) in enumerate(zip(x,y)) if a!=b), min(len(x),len(y)))


def draws(ns,text,holmes):
    full=json.loads(prev.FILES[0].read_bytes());eyes=[full['full'][k][1:] for k in full['names']];ls=(2,5,9,20,24)
    starts=[m.end() for m in re.finditer(' ',text) if len(text)//10 <= m.end() < len(text)*9//10 and m.end()+max(ns)<len(text)]
    groups={L:defaultdict(list) for L in ls}
    for o in starts:
        for L,g in groups.items():g[text[o:o+L]].append(o)
    def variety(L,k):return len({text[o+L] for o in groups[L][k]})
    a=[k for k in groups[24] if variety(24,k)>=3]; b=[k for k in groups[20] if variety(20,k)>=3 and variety(9,k[:9])>=2 and variety(5,k[:5])>=3];pairs=[(x,y) for x in a for y in b if lcp(x,y)==2]
    info={'eligible_starts':len(starts),'A_prefixes':len(a),'B_prefixes':len(b),'compatible_prefix_pairs':len(pairs),'cases':[]}
    for i,seed in enumerate((118321,118322)):
        rng=random.Random(seed);deck=rng.sample(range(83),83);trigger=list(range(82,-1,-2))+list(range(1,82,2)) if not i else [pow((z+37)%83,81,83) for z in range(83)];rng.shuffle(pairs)
        order=(0,1,2,6,7,8,4,3,5);want=[0]*9
        def assign(t,pools):
            if t==9:return True
            k=order[t]; options=rng.sample(pools[k],len(pools[k]));
            for o in options:
                if any((not (o+ns[k]<=want[j] or want[j]+ns[j]<=o)) or lcp(text[o:o+26],text[want[j]:want[j]+26])!=lcp(eyes[k],eyes[j]) for j in order[:t]):continue
                want[k]=o
                if assign(t+1,pools):return True
            return False
        exact=False
        for x,y in pairs:
            if assign(0,[groups[24][x]]*3+[groups[5][y[:5]],groups[9][y[:9]],groups[5][y[:5]]]+[groups[20][y]]*3):exact=True;break
        if not exact:
            choices=[k for k in groups[2] if variety(2,k)>1];prefix=rng.choice(choices)
            for j in (0,3,1,2,4,5,6,7,8):
                pool=groups[2][prefix] if j in (0,3) else starts
                for o in rng.sample(pool,len(pool)):
                    if j==3 and lcp(text[o:o+3],text[want[0]:want[0]+3])!=2:continue
                    if any(want[z] and not(o+ns[j]<=want[z] or want[z]+ns[z]<=o) for z in range(9) if z!=j):continue
                    want[j]=o;break
                else:raise RuntimeError('no fallback assignment')
        pt=[[AL.index(c) for c in text[o:o+n]] for o,n in zip(want,ns)];ct=[]
        for row in pt:
            f=deck.copy();out=[]
            for p in row:out.append(f[p]);f=[f[q] for q in trigger] if not p else f[37:]+f[:37]
            ct.append(out)
        match=sum(lcp(ct[j],ct[k])==lcp(eyes[j],eyes[k]) for j,k in combinations(range(9),2));assert lcp(ct[0],ct[3])==2 and (not exact or match==36)
        info['cases'].append({'seed':seed,'exact':exact,'matched_pairs':match,'starts':want.copy(),'first_words':[text[o:].split(' ',1)[0] for o in want]});(HERE/'natural_scope.json').write_text(json.dumps(info,indent=1));yield seed,deck,trigger,want,pt,ct


def main():
    cached=[]
    def save(*args):
        for case in draws(*args):cached.append(case);yield case
    run_suite('natural.json',save,'NATURAL_PLAN.md');r=json.loads((HERE/'natural.json').read_text());r['hashes']['natural.py']=H(Path(__file__).read_bytes());r['hashes']['natural_scope.json']=H((HERE/'natural_scope.json').read_bytes())
    with tempfile.TemporaryDirectory(dir=Path(os.environ['LOCALAPPDATA'])/'Temp/opencode') as tmp:
        f=Path(tmp);(f/'lm.bin').write_bytes(prev.make_model(prev.FILES[1].read_text()).tobytes());(f/'beam.cpp').write_bytes((HERE/'beam.cpp').read_bytes())
        def call(exe,*args):return subprocess.check_output(['docker','run','--rm','--cpus=2','--mount',f'type=bind,source={tmp},target=/w','-w','/w','--entrypoint',exe,prev.IMAGE,*map(str,args)],text=True,timeout=625)
        call('g++','-O3','-std=c++17','beam.cpp','-o','beam')
        for rec,case in zip(r['cases'],cached):
            seed,_,b,offs,pt,ct=case;(f/'case').write_text(' '.join(map(str,fields(ct,pt,b))));stats=[list(map(int,l.split())) for l in call('timeout',600,'./beam','case',1000000,0,160,0).splitlines()];rec['plain_million']=stats;print('plain',seed,stats[-1],flush=True)
    (HERE/'natural.json').write_text(json.dumps(r,indent=1))


if __name__=='__main__':main()
