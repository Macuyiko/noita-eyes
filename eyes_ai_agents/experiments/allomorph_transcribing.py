"""Single-panel fixed-head permutation closure; generate implications only after merges."""
import hashlib
import json
import random
import re
import subprocess
import tempfile
from pathlib import Path
import numpy as np
from numba import njit
from naugam_transcribing_scan import QUOTE,ROOT

HERE=Path(__file__).resolve().parent
MODES=('one','vowels','free')


@njit
def find(par,x):
    while x!=par[x]:
        par[x]=par[par[x]]
        x=par[x]
    return x


@njit
def passes(pt,ct,classes,n):
    tmax=len(pt)
    # Node t*n+c describes the position of card c before read t.
    size=(tmax+1)*n
    par=np.arange(size)
    nxt=np.full(size,-1)
    end=np.arange(size)
    letter=np.full(size,-1)
    previous=np.full(max(pt)+1,-1)
    work=[(0,0)]
    for t in range(tmax):
        c=ct[t];a=pt[t];q=t*n+c
        letter[q]=a
        if previous[a]>=0:work.append((previous[a],q))
        previous[a]=q
    while work:
        x,y=work.pop()
        x=find(par,x);y=find(par,y)
        if x==y:continue
        if letter[x]>=0 and letter[y]>=0 and letter[x]!=letter[y]:return False
        # Compare these lists once, before joining. Each prior equivalence
        # has already generated all of its own forward and inverse implications.
        u=x
        while u>=0:
            t=u//n
            v=y
            while v>=0:
                s=v//n
                if s==t:return False
                if t<tmax and s<tmax and classes[t]==classes[s]:work.append((u+n,v+n))
                if t>0 and s>0 and classes[t-1]==classes[s-1]:work.append((u-n,v-n))
                v=nxt[v]
            u=nxt[u]
        par[y]=x;nxt[end[x]]=y;end[x]=end[y]
        letter[x]=max(letter[x],letter[y])
    return True


def encode(txt,mode):
    ids={};pt=np.array([ids.setdefault(c,len(ids)) for c in txt])
    groups=pt if mode=='free' else np.array([int(mode=='vowels' and c.lower() in 'aeiou') for c in txt])
    return pt,groups


def oracle_check(samples):
    js=Path(tempfile.gettempdir())/'eyes-n1486-crib.js'
    assert hashlib.sha256(js.read_bytes()).hexdigest()=='50b177a1e79f7890c95ae19aaaff7da4de42d80452e669457c5de92b9bf41203'
    code="""const c=require(process.argv[1]), fs=require('fs');const a=JSON.parse(fs.readFileSync(0,'utf8'));console.log(JSON.stringify(a.map(([txt,ct,mode])=>{const chars=[...new Set(txt)];const groups=mode==='free'?[]:mode==='one'?[chars.join('')]:[chars.filter(x=>'aeiou'.includes(x.toLowerCase())).join(''),chars.filter(x=>!'aeiou'.includes(x.toLowerCase())).join('')];return !c.closure({A:txt},{A:ct},['A'],groups)})));"""
    ref=json.loads(subprocess.run(['node','-e',code,str(js)],input=json.dumps(samples),capture_output=True,text=True,check=True).stdout)
    actual=[]
    for txt,ct,mode in samples:
        pt,cl=encode(txt,mode)
        actual.append(bool(passes(pt,np.array(ct),cl,83)))
    assert ref==actual
    return dict(checks=len(ref),passed=sum(ref),checkerHash=hashlib.sha256(js.read_bytes()).hexdigest())


def scan(source,row,mode):
    p,cls=encode(source,mode);ct=np.array(row)
    fits=[];longest=0;best=None
    for offset in range(96-len(row),len(source)-95):
        # Existence of a passing substring is monotone in its length.
        i=max(offset,0);j=max(-offset,0)
        length=min(len(p)-i,len(ct)-j)
        for t in range(length-95):
            a=i+t;b=j+t
            if not passes(p[a:a+96],ct[b:b+96],cls[a:a+96],83):continue
            fits.append((a,b))
            lo=max(96,longest+1);hi=length-t
            if longest==0:best=(a,b);longest=96
            while lo<=hi:
                mid=(lo+hi)//2
                if passes(p[a:a+mid],ct[b:b+mid],cls[a:a+mid],83):
                    longest=mid;best=(a,b);lo=mid+1
                else:hi=mid-1
    return dict(passingWindows=len(fits),alignments=len({a-b for a,b in fits}),longest=longest,best=best)


def main():
    src=ROOT/'data/corpus.json'
    rows=json.loads(src.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    profiles={'letters':re.sub('[^a-z]','',QUOTE.lower()),'literal':QUOTE.replace('\n',' ')}
    rng=random.Random(1497)
    samples=[];controls=[]
    for mode in MODES:
        for j in range(12):
            txt=rng.choice(list(profiles.values()))[j:j+96]
            pt,cl=encode(txt,mode)
            deck=rng.sample(range(83),83)
            key=deck.copy()
            heads=rng.sample(range(83),len(set(pt)))
            perms={int(g):rng.sample(range(83),83) for g in set(cl)}
            ct=[]
            for a,g in zip(pt,cl):
                ct.append(deck[heads[a]])
                deck=[deck[i] for i in perms[g]]
            assert passes(pt,np.array(ct),cl,83)
            samples.append((txt,ct,mode))
            controls.append(hashlib.sha256(json.dumps([key,heads,perms],sort_keys=True).encode()).hexdigest())
            row=rng.choice(list(rows.values()))
            start=rng.randrange(len(row)-95)
            samples.append((txt,row[start:start+96],mode))
    audit=oracle_check(samples)
    print('oracle',audit,flush=True)
    records=[]
    for profile,source in profiles.items():
        for label,ct in rows.items():
            for kind,row in [('target',ct),('rotate',ct[len(ct)//2:]+ct[:len(ct)//2])]:
                for mode in MODES:
                    val=scan(source,row,mode)
                    records.append(dict(profile=profile,label=label,kind=kind,mode=mode,**val))
        print(profile,[(kind,m,sum(r['passingWindows'] for r in records if r['profile']==profile and r['kind']==kind and r['mode']==m)) for kind in ['target','rotate'] for m in MODES],flush=True)
    files=(src,Path(__file__),HERE/'naugam_transcribing_scan.py')
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=records,oracle=audit,plantKeyHashes=controls,coords='raw0 half-open windows; source offset after normalization; private entry per test',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()
