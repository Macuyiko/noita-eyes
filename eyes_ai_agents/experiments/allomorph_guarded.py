"""Structural no-doubles as read/reserve incompatibilities in permutation closure."""
from pathlib import Path
import hashlib
import itertools
import json
import random
import re
import numpy as np
from numba import njit
from allomorph_transcribing import QUOTE,ROOT,encode,find,passes

HERE=Path(__file__).resolve().parent
@njit
def guarded(pt,ct,classes,n):
    tmax=len(pt)
    # Node t*n+c describes the position of card c before read t.
    size=(tmax+1)*n
    par=np.arange(size)
    nxt=np.full(size,-1)
    end=np.arange(size)
    letter=np.full(size,-1)
    reserve=np.zeros(size,np.uint8)
    previous=np.full(max(pt)+1,-1)
    work=[(0,0)]
    for t in range(tmax):
        c=ct[t];a=pt[t];q=t*n+c
        if reserve[q]:return False
        letter[q]=a
        reserve[q+n]=1
        if previous[a]>=0:work.append((previous[a],q))
        previous[a]=q
    while work:
        x,y=work.pop()
        x=find(par,x);y=find(par,y)
        if x==y:continue
        if (reserve[x] and letter[y]>=0) or (reserve[y] and letter[x]>=0):return False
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
        reserve[x]|=reserve[y]
        letter[x]=max(letter[x],letter[y])
    return True




def controls():
    rng=random.Random(1498)
    keys=[]
    for n in (7,83):
        for classes in (1,2,3):
            for _ in range(8):
                k=n//3
                groups=[i%classes for i in range(k)]
                rows=[]
                for g in range(classes):
                    row=[-1]*n
                    used=set()
                    hs=[h for h in range(k) if groups[h]==g]
                    for h,x in zip(hs,rng.sample(range(k,n),len(hs))):
                        row[h]=x;used.add(x)
                    fill=iter(rng.sample(sorted(set(range(n))-used),n-len(used)))
                    rows.append([next(fill) if x<0 else x for x in row])
                deck=rng.sample(range(n),n);root=deck.copy()
                pt=np.array(rng.choices(range(k),k=140))
                cls=np.array([groups[h] for h in pt]);ct=[]
                for h,g in zip(pt,cls):
                    ct.append(deck[h])
                    nxt=deck.copy()
                    for i,j in enumerate(rows[g]):nxt[j]=deck[i]
                    deck=nxt
                assert guarded(pt,np.array(ct),cls,n)
                keys.append(hashlib.sha256(json.dumps([rows,root]).encode()).hexdigest())
    # Physical exhaustive oracle for n=3, heads 0,1. Separate rows per letter.
    perms=list(itertools.permutations(range(3)))
    for p,q in itertools.product(perms,repeat=2):
        if p[0]!=2 or q[1]!=2:continue
        for word in itertools.product(range(2),repeat=5):
            deck=list(range(3));ct=[]
            for h in word:
                ct.append(deck[h]);row=(p,q)[h]
                deck=[deck[row.index(i)] for i in range(3)]
            assert guarded(np.array(word),np.array(ct),np.array(word),3)
    return keys


def scan(source,row,mode):
    p,cls=encode(source,mode);ct=np.array(row)
    fits=[];longest=0;best=None
    for i in range(len(p)-95):
        for j in range(len(ct)-95):
            width=min(len(p)-i,len(ct)-j)
            def ok(length):
                return guarded(p[i:i+length],ct[j:j+length],cls[i:i+length],83)
            if not ok(96):continue
            fits.append(i-j)
            lo=max(96,longest+1);hi=width
            while lo<=hi:
                mid=(lo+hi)//2
                if ok(mid):longest=mid;best=[i,j];lo=mid+1
                else:hi=mid-1
    return dict(passing=len(fits),alignments=len(set(fits)),longest=longest,best=best)


def main():
    keys=controls()
    path=ROOT/'data/corpus.json'
    rows=json.loads(path.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    profiles={'letters':re.sub('[^a-z]','',QUOTE.lower()),'literal':QUOTE.replace('\n',' ')}
    records=[]
    for prof,txt in profiles.items():
        for name,row in rows.items():
            for kind,ct in [('target',row),('rotate',row[len(row)//2:]+row[:len(row)//2])]:
                for mode in ('vowels','free'):
                    records.append(dict(profile=prof,panel=name,kind=kind,mode=mode,**scan(txt,ct,mode)))
        print(prof,[(kind,m,sum(r['passing'] for r in records if (r['profile'],r['kind'],r['mode'])==(prof,kind,m))) for kind in ('target','rotate') for m in ('vowels','free')],flush=True)
    full=rows['E3'];txt=profiles['literal'][41:41+len(full)]
    p,cls=encode(txt,'vowels');ct=np.array(full)
    assert passes(p,ct,cls,83)
    core=None
    if not guarded(p,ct,cls,83):
        for span in range(2,len(ct)+1):
            for a in range(len(ct)-span+1):
                sl=slice(a,a+span)
                if not guarded(p[sl],ct[sl],cls[sl],83):
                    core=dict(raw=[a,a+span],source=[a+41,a+41+span],text=txt[sl],ct=full[sl])
                    break
            if core:break
    print('full E3 core',core)
    files=(path,Path(__file__),HERE/'allomorph_transcribing.py',HERE/'allomorph_transcribing.json')
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=records,core=core,keys=keys,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()
