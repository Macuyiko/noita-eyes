"""Source retrieval from returns on an arbitrary common permutation clock."""
import csv,json,re,random
from pathlib import Path
from hashlib import sha256
from math import gcd
import numpy as np
from numba import njit

def constraints(rows,length):
    edges=[];triples=[]
    for panel,(positions,times,labels) in enumerate(rows):
        last={}
        for pos,t,c in zip(positions,times,labels,strict=True):
            if pos>=length:continue
            if c in last:
                a,u=last[c];edges.append((a,pos,t-u))
            last[c]=(pos,t)
            triples.append((pos,t,c,panel))
    return np.array(edges,dtype=np.int64).reshape(-1,3),np.array(triples,dtype=np.int64)

@njit
def admissible(word,edges,reads):
    # h[current] = P^distance(h[prior]); offsets in each connected orbit
    # are integers modulo its unknown length, which divides every loop sum.
    m=int(word.max())+1
    group=np.arange(m);d=np.zeros(m,np.int64);period=np.zeros(m,np.int64)
    for i,j,dt in edges:
        a,b=word[i],word[j];u,v=group[a],group[b]
        diff=d[a]+dt-d[b]
        if u==v:
            period[u]=np.gcd(period[u],abs(diff))
            if period[u]==1 and np.sum(group==u)>1:return False
        else:
            for x in range(m):
                if group[x]==v:
                    group[x]=u;d[x]+=diff
            period[u]=np.gcd(period[u],period[v])
    for u in range(m):
        members=np.flatnonzero(group==u)
        if not len(members):continue
        if len(members)==1 and period[u]==0:continue
        ok=False
        for ell in range(83,len(members)-1,-1):
            if period[u]%ell:continue
            used=np.zeros(ell,np.uint8);valid=True
            for x in members:
                y=d[x]%ell
                if used[y]:valid=False;break
                used[y]=1
            if not valid:continue
            occupied=np.full((3,ell),-1)
            for i,t,c,p in reads:
                x=word[i]
                if group[x]!=u:continue
                origin=(d[x]-t)%ell
                if occupied[p,origin]!=-1 and occupied[p,origin]!=c:
                    valid=False;break
                occupied[p,origin]=c
            if valid:ok=True;break
        if not ok:return False
    return True

@njit
def scan(text,edges,reads,length,offsets):
    return np.array([a for a in offsets if admissible(text[a:a+length],edges,reads)],dtype=np.int64)

def make_rows(e,w,reset):
    if reset:return [(list(range(66)),list(range(66)),e),(list(range(33)),list(range(33)),w[:33]),(list(range(33,66)),list(range(33)),w[34:])]
    return [(list(range(66)),list(range(66)),e),(list(range(66)),list(range(33))+list(range(34,67)),w[:33]+w[34:])]

def plant(word,rng,lengths):
    deck=list(range(83));rng.shuffle(deck);move=[0]*83;start=0
    for length in lengths:
        part=deck[start:start+length];start+=length
        for i,k in enumerate(part):move[k]=part[(i+1)%length]
    slots=rng.sample(range(83),int(word.max())+1)
    def encrypt(chars):
        entry=rng.sample(range(83),83);out=[]
        for c in chars:
            out.append(entry[slots[c]])
            entry=[entry[move[h]] for h in range(83)]
        return out
    seq=list(word)
    return encrypt(seq),encrypt(seq[:33]+[rng.choice(seq)]+seq[33:])

def hunt(fields,rows):
    first=constraints(rows,50);full=constraints(rows,66)
    n=passed=0;words={}
    for key,text in fields:
        if len(text)<66:continue
        offsets=np.arange(len(text)-65)
        hits=scan(text,*first,50,offsets);tail=scan(text,*full,66,hits)
        n+=len(offsets);passed+=len(hits)
        for t in tail:
            word=text[t:t+66].tobytes().hex()
            words.setdefault(word,[]).append([key,int(t)])
    return dict(offsets=n,prefix=passed,words=words)

def main():
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'book_source/resources/common.csv',here/'lumikki_rank_source/fi_space.normalized.txt',Path(__file__)]
    panels=json.loads(files[0].read_bytes())['full']
    e=panels['E5'][33:99];w=panels['W4'][34:101]
    with files[1].open(encoding='utf-8-sig',newline='') as f:
        reader=csv.reader(f);en=next(reader).index('en')
        english=[(str(k),r[en].lower().replace(r'\n',' ')) for k,r in enumerate(reader) if len(r)>en]
    fi=files[2].read_text(encoding='utf-8')
    results={}
    for language,source in [('en_game',english),('fi_prose',[('book',fi)])]:
        for spaces in (True,False):
            fields=[];alphabet=' abcdefghijklmnopqrstuvwxyzåäö'
            for key,raw in source:
                norm=' '.join(re.findall('[a-zåäö]+',raw.lower()))
                if not spaces:norm=norm.replace(' ','')
                if len(norm)>=66:fields.append((key,np.array([alphabet.index(c) for c in norm],dtype=np.uint8)))
            rng=random.Random(20270+spaces)
            controls=[]
            for lengths in [(83,),(37,23,23)]:
                key,text=rng.choice(fields);p=rng.randrange(len(text)-65);word=text[p:p+66]
                a,b=plant(word,rng,lengths)
                h=hunt(fields,make_rows(a,b,True))
                assert [key,p] in h['words'][word.tobytes().hex()]
                controls.append(dict(key=key,offset=p,cycles=lengths,distinct=len(h['words']),prefix=h['prefix'],ct_hash=sha256(bytes(a+b)).hexdigest()))
            gate=all(c['distinct']==1 for c in controls)
            result=dict(controls=controls,gate=gate)
            if gate:
                for name,weak in [('free_west_reset',True),('ordinary_insertion',False)]:
                    result[name]=hunt(fields,make_rows(e,w,weak))
                    result[name+'_reverse']=hunt([(k,v[::-1]) for k,v in fields],make_rows(e,w,weak))
            results[str((language,spaces))]=result
            print(language,spaces,controls,[(k,v['offsets'],v['prefix'],len(v['words'])) for k,v in result.items() if isinstance(v,dict)],flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,coords='Retrospective E5 raw[33:99) against W4 raw[34:67) and [68:101). First50 screen and last16 extension. Arbitrary static injective character heads, one arbitrary 83-slot ordinary permutation, private panel roots; weakest arm permits arbitrary private reset at inserted cell. Necessary independent orbit-length conditions; survivors do not imply a common physical key. Entire target exposed.',hashes={str(p.relative_to(here.parent)):sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))

if __name__=='__main__':main()
