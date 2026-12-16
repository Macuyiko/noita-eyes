import hashlib
import json
import os
import random
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'prose_opening_beam'
import importlib.util
sp=importlib.util.spec_from_file_location('previous',OLD/'run.py'); prev=importlib.util.module_from_spec(sp); sp.loader.exec_module(prev)
N=83; AL=' abcdefghijklmnopqrstuvwxyz'; H=prev.sha


def fixture(seed,index,ns,text):
    rng=random.Random(seed); deck=rng.sample(range(N),N)
    b=list(range(82,-1,-2))+list(range(1,82,2)) if index%2==0 else [pow((i+37)%83,81,83) for i in range(83)]
    offs=[text.index(' ',rng.randrange(len(text)//10,len(text)*9//10))+1 for _ in ns]
    rows=[list(text[o:o+n]) for o,n in zip(offs,ns)]
    for i in (1,2):rows[i][:24]=rows[0][:24]
    for i in (4,5,6,7,8):rows[i][:5]=rows[3][:5]
    for i in (6,7,8):rows[i][:9]=rows[4][:9]
    for i in (7,8):rows[i][:20]=rows[6][:20]
    plain=[[AL.index(c) for c in row] for row in rows];ct=[]
    for row in plain:
        fr=deck[:];out=[]
        for p in row:
            out.append(fr[p]);fr=[fr[k] for k in b] if not p else fr[37:]+fr[:37]
        ct.append(out)
    return deck,b,offs,plain,ct


def pins(word,row):
    a={};z={}
    for i,p in enumerate([AL.index(c) for c in word]+[0]):
        s=(i*37+p)%83;c=row[i]
        if a.setdefault(c,s)!=s or z.setdefault(s,c)!=c:return None
    return a


def oracle_trace(ct,pt,b,domains,initial,lm,width,mode,steps):
    # Literal independent stable beam, retaining paths as words rather than frame IDs.
    true=(); live=[(0,(),{},[list(range(83)),list(range(83))],[0,0])];expected=[]
    if mode==2:live[0][2].update(initial)
    for t in range(steps):
        side=t%2;c=ct[side][t//2];true+=(pt[side][t//2],);children=[]
        for i,(score,word,map0,frames,ctx) in enumerate(live):
            for p in range(27):
                s=frames[side][p];mm={**map0,c:s}
                if c in map0 and map0[c]!=s or len(set(mm.values()))!=len(mm):continue
                if mode==1 and not all(any(all(mm.get(k,v)==v and (v not in mm.values() or k in mm) for k,v in w.items()) for w in dom) for dom in domains):continue
                sc=score+lm[27*ctx[side]+p];cc=ctx[:];cc[side]=(cc[side]*27+p)%19683
                ff=frames[:];f=ff[side];ff[side]=[f[k] for k in b] if not p else f[37:]+f[:37]
                children.append((sc,word+(p,),mm,ff,cc,i*27+p))
        children.sort(key=lambda x:(-x[0],x[-1]));live=[x[:-1] for x in children[:width]]
        expected.append('edges'+''.join(f' {x[-1]}:{x[0]}' for x in children[:width]))
        if not any(x[1]==true for x in live):break
    return expected


def main():
    raw,holmes,book,_=[f.read_bytes() for f in prev.FILES];corpus=json.loads(raw);ns=[len(corpus['full'][k])-1 for k in corpus['names']];assert sum(ns)==1027
    text=' '.join(re.findall('[a-z]+',re.split(r'(?m)^\*\*\* (?:START|END) OF THE PROJECT GUTENBERG EBOOK.*$',book.decode('utf-8-sig'))[1].lower()));model=prev.make_model(holmes.decode());vocab=sorted(set(holmes.decode().split()));arch=json.loads((OLD/'result.json').read_text());assert H(model.tobytes())==arch['model']
    res={'coordinates':'zero-based header-inclusive half-open; output depths count alternating body characters E1,W2 starting raw 1','hashes':{str(f.relative_to(prev.ROOT)):H(f.read_bytes()) for f in [*prev.FILES[:3],OLD/'run.py',HERE/'run.py',HERE/'beam.cpp',HERE/'PLAN.md']},'model':H(model.tobytes()),'vocabulary':len(vocab),'cases':[]}
    with tempfile.TemporaryDirectory(dir=Path(os.environ['LOCALAPPDATA'])/'Temp/opencode') as tmp:
        d=Path(tmp);(d/'beam.cpp').write_bytes((HERE/'beam.cpp').read_bytes());(d/'lm.bin').write_bytes(model.tobytes())
        def call(exe,*args):
            return subprocess.check_output(['docker','run','--rm','--cpus=2','--mount',f'type=bind,source={d},target=/w','-w','/w','--entrypoint',exe,prev.IMAGE,*map(str,args)],text=True,timeout=625)
        call('g++','-std=c++17','-O3','beam.cpp','-o','beam')
        for index,seed in enumerate((118301,118302,118311,118312)):
            deck,b,offs,plain,cipher=fixture(seed,index,ns,text);digest=H(b''.join(map(bytes,cipher)))
            if index<2:assert digest==arch['cases'][index]['cipher_sha']
            words=[''.join(AL[p] for p in row).split()[0] for row in plain[:7]]
            rec={'seed':seed,'deck':H(bytes(deck)),'action':H(bytes(b)),'offsets':offs,'cipher':digest,'first_words':words,'in_vocab':[w in vocab for w in words],'first_distinct_raw':next(i+1 for i,(a,z) in enumerate(zip(cipher[0],cipher[3])) if a!=z),'runs':{}};res['cases'].append(rec)
            old={}
            for relabel in (False,True):
                rename=random.Random(900118).sample(range(83),83) if relabel else list(range(83));ct=[[rename[v] for v in row] for row in cipher];pi=[plain[0],plain[3]];ci=[ct[0],ct[3]]
                doms=[[m for word in vocab if len(word)<len(row) and (m:=pins(word,row)) is not None] for row in ct[:7]]
                truthpins={}
                for word,row in zip(words,ct):
                    for c,s in pins(word,row).items():assert truthpins.setdefault(c,s)==s and deck[s]==rename.index(c)
                rec.update(domain_sizes=list(map(len,doms)),oracle_pins=len(truthpins));fields=[*ci[0][:80],*ci[1][:80],*pi[0][:80],*pi[1][:80],*b,len(doms)]
                for dom in doms:
                    fields.append(len(dom))
                    for m in dom:
                        fields.append(len(m));fields.extend(x for pair in m.items() for x in pair)
                fields.extend([len(truthpins),*(x for pair in truthpins.items() for x in pair)]);(d/'case').write_text(' '.join(map(str,fields)))
                def beam(width,mode,depth,trace=0):return call('timeout','600','./beam','case',width,mode,depth,trace)
                if not relabel:
                    for m in range(3):
                        rt=beam(13,m,8,1);expected=oracle_trace(ci,pi,b,doms,truthpins,model,13,m,8);assert [l for l in rt.splitlines() if l.startswith('edges')]==expected
                for mode in range(3):
                    if mode==2 and not all(old.get((1000000,m),[[0]])[-1][0]<160 for m in (0,1)):continue
                    for width in ([1000000] if relabel or mode==2 else [1024,32768,1000000]):
                        st=time.monotonic();key=f'{mode}/{width}';out=beam(width,mode,160);stats=[list(map(int,l.split())) for l in out.splitlines()];last=stats[-1];status='lost' if last[4]==0 or last[4]>width else 'survived' if last[0]==160 else 'capped'
                        if relabel:assert old[width,mode]==stats;rec['runs'][key]['relabel_identical']=True
                        else:old[width,mode]=stats;rec['runs'][key]=dict(stats=stats,status=status,seconds=round(time.monotonic()-st,2))
                        print(seed,mode,width,relabel,status,last,flush=True)
                        (HERE/'result.json').write_text(json.dumps(res,indent=1))


if __name__=='__main__':main()
