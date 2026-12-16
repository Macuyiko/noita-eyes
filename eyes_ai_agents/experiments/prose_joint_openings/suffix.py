"""A fourth, vocabulary-free beam arm. Share the frozen beam implementation."""
import array
import os
from run import (HERE,OLD,prev,H,fixture,AL,json,re,sys,Path,random,subprocess,time,tempfile)


def instrument(src):
    # Separate executable, preserving the exact ranked search of the first run.
    assert src.count('int np;in>>np;')==1 and src.count('pass++;Edge')==1
    return src.replace('int np;in>>np;', '''vector<U> raw(83*83*83*2),ok(raw.size());ifstream pairfile("pairs.bin",ios::binary);
    if(!pairfile.read((char*)raw.data(),raw.size()*sizeof(U)))return 2;
    for(int c=0;c<83;c++)for(int s=0;s<83;s++)for(int q=0;q<83;q++)for(int d=0;d<83;d++){
        if((raw[((c*83+s)*83+q)*2+d/64]>>(d%64))&1)
            ok[((c*83+d)*83+q)*2+s/64]|=U(1)<<(s%64);}
    int np;in>>np;''').replace('bool projected=false;', '''U mask[2]={~U(0),~U(0)};
            if(!seen[c])for(int d:bound){auto off=((c*83+d)*83+a.cs[d])*2;mask[0]&=ok[off];mask[1]&=ok[off+1];}
            bool projected=false;''').replace('pass++;Edge','if(!(mask[s/64] & (U(1)<<(s%64)))) continue;pass++;Edge')


def scalar(ct,b,a,d):
    # Independent row-of-bits implementation: move allowed successors back
    # by indexing at the two predecessor origins. Use byte translation LUTs
    # for each group of eight columns, not the native label-parallel DP.
    w=(1<<83)-1;ordm=(1<<27)-2
    table=[[sum(1<<b[k+j] for j in range(min(8,83-k)) if v>>j&1) for v in range(256)] for k in range(0,83,8)]
    root=[w^(1<<i) for i in range(83)]
    for row in ct:
        live=[w^(1<<i) for i in range(83)]
        for c in reversed(row):
            nxt=[0]*83
            for h in range(83):
                x=live[h];o=((x<<37)|(x>>(83-37)))&w;i=(h+37)%83
                if c==a:o=o if 0<i<27 else 0
                elif c==d:o &= ordm
                nxt[i]|=o
                j=b[h];ok=(j==0 if c==a else j!=0)
                if ok:
                    y=sum(m[k] for m,k in zip(table,x.to_bytes(11,'little')))
                    if c==d:y &= 1
                    elif c!=a:y &= ~1
                    nxt[j]|=y
            live=nxt
        root=[u&v for u,v in zip(root,live)]
    return root


def fields(ct,pt,b):
    return [*ct[0][:80],*ct[3][:80],*pt[0][:80],*pt[3][:80],*b,0,0]


def run_suite(outname,casegen,plan):
    raw,holmes,book,_=[f.read_bytes() for f in prev.FILES];corpus=json.loads(raw);ns=[len(corpus['full'][k])-1 for k in corpus['names']];assert sum(ns)==1027
    text=' '.join(re.findall('[a-z]+',re.split(r'(?m)^\*\*\* (?:START|END) OF THE PROJECT GUTENBERG EBOOK.*$',book.decode('utf-8-sig'))[1].lower()));model=prev.make_model(holmes.decode())
    result=dict(hashes={str(p.relative_to(prev.ROOT)):H(p.read_bytes()) for p in [HERE/'suffix.py',HERE/'run.py',HERE/'beam.cpp',HERE/'pair.cpp',HERE/plan,OLD/'run.py',*prev.FILES[:3]]},model=H(model.tobytes()),cases=[])
    with tempfile.TemporaryDirectory(dir=Path(os.environ['LOCALAPPDATA'])/'Temp/opencode') as t:
        f=Path(t)
        def call(exe,*args):return subprocess.check_output(['docker','run','--rm','--cpus=2','--mount',f'type=bind,source={t},target=/w','-w','/w','--entrypoint',exe,prev.IMAGE,*map(str,args)],text=True,timeout=625)
        (f/'beam.cpp').write_text(instrument((HERE/'beam.cpp').read_text()));(f/'pair.cpp').write_bytes((HERE/'pair.cpp').read_bytes());(f/'lm.bin').write_bytes(model.tobytes());call('g++','-O3','-std=c++17','beam.cpp','-o','beam');call('g++','-O3','-std=c++17','-fopenmp','pair.cpp','-o','pair')
        for case,(seed,deck,b,offs,pt,cipher) in enumerate(casegen(ns,text,holmes.decode())):
            rec=dict(seed=seed,offsets=offs,cipher=H(b''.join(map(bytes,cipher))),deck=H(bytes(deck)),action=H(bytes(b)),runs={});result['cases'].append(rec)
            for ctrl in ([False,True] if case==0 else [False]):
                names=random.Random(92088).sample(range(83),83) if ctrl else list(range(83));ct=[[names[c] for c in row] for row in cipher];(f/'pair.in').write_text(' '.join(map(str,[7,*(v for r in ct[:7] for v in [len(r),*r]),*b])));(f/'case').write_text(' '.join(map(str,fields(ct,pt,b))))
                st=time.monotonic();call('timeout',180,'./pair');buf=(f/'pairs.bin').read_bytes();assert len(buf)==83**3*16;arr=array.array('Q');arr.frombytes(buf);pos=[deck.index(names.index(c)) for c in range(83)]
                def has(c,d,i,j):return arr[((c*83+i)*83+j)*2+d//64]>>(d%64)&1
                assert all(has(c,d,pos[c],pos[d]) for c in range(83) for d in range(83) if c!=d)
                for a,d in [(0,1),(ct[0][0],ct[3][4])]:
                    if a==d:d=(d+1)%83
                    exact=scalar(ct[:7],b,a,d)
                    assert all(has(a,d,i,j)==(exact[i]>>j&1)==has(d,a,j,i) for i in range(83) for j in range(83))
                if not ctrl:
                    rec.update(pair_sha=H(buf),supported=sum(x.bit_count() for x in arr),possible=(83*82)**2,seconds_preprocess_and_check=round(time.monotonic()-st,2))
                    unary=[sum(all(any(has(c,d,i,j) for j in range(83)) for d in range(83) if d!=c) for i in range(83)) for c in range(83)]
                    rec['unary_domain_sizes']=unary
                    # Independent width-13 trace: expand full physical decks-of-origins,
                    # enforcing raw DP lookup directly, not via transposed bitsets.
                    states=[(0,(),{},[list(range(83)),list(range(83))],[0,0])];truth=();tr=[]
                    for t0 in range(10):
                        h=t0%2;c0=(ct[0],ct[3])[h][t0//2];truth+=((pt[0],pt[3])[h][t0//2],);kids=[]
                        for idx,(score,w,m,g,ctx) in enumerate(states):
                            for p in range(27):
                                s=g[h][p];mm={**m,c0:s}
                                if m.get(c0,s)!=s or len(set(mm.values()))!=len(mm) or not all(has(c0,dc,s,s1) for dc,s1 in m.items() if dc!=c0):continue
                                sc=score+model[ctx[h]*27+p];cc=ctx[:];cc[h]=(cc[h]*27+p)%19683;gg=g[:];gg[h]=[g[h][k] for k in b] if p==0 else g[h][37:]+g[h][:37];kids.append((sc,w+(p,),mm,gg,cc,idx*27+p))
                        kids.sort(key=lambda z:(-z[0],z[-1]));states=[z[:-1] for z in kids[:13]];tr.append('edges'+''.join(f' {z[-1]}:{z[0]}' for z in kids[:13]))
                        if not any(z[1]==truth for z in states):break
                    assert [l for l in call('./beam','case',13,0,10,1).splitlines() if l.startswith('edges')]==tr
                for width in ([1000000] if ctrl else [1024,32768,1000000]):
                    stats=[list(map(int,l.split())) for l in call('timeout',600,'./beam','case',width,0,160,0).splitlines()];last=stats[-1];status='lost' if last[4]==0 or last[4]>width else 'survived' if last[0]==160 else 'capped'
                    if ctrl:assert stats==rec['runs'][width]['stats'];rec['relabel_identical']=True
                    else:rec['runs'][width]=dict(status=status,stats=stats)
                    print(seed,ctrl,width,status,last,'support',round(rec['supported']/rec['possible'],4),flush=True)
                    (HERE/outname).write_text(json.dumps(result,indent=1))


def original(ns,text,holmes):
    for index,seed in enumerate((118301,118302,118311,118312)):yield (seed,*fixture(seed,index,ns,text))


if __name__=='__main__': run_suite('suffix.json',original,'SUFFIX_PLAN.md')
