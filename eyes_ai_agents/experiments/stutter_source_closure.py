"""Simultaneous fixed-head reads and invertible class transitions for paired local cribs."""
from collections import Counter,defaultdict,deque
from pathlib import Path
import csv
import hashlib
import json
import random
import re

HERE=Path(__file__).resolve().parent


def closure(pt,ct):
    n=len(pt[0]);cards=sorted(set(ct[0]+ct[1]));m=len(cards)
    alphabet=set(pt[0]+pt[1]);group={x:{x} for x in alphabet}
    for a,b in zip(*pt):
        merged=group[a]|group[b]
        for x in merged:group[x]=merged
    cls=[min(group[x]) for x in pt[0]]
    parent=list(range(m*n));members=[[i] for i in parent]
    labels=[None]*len(parent);previous={};todo=deque()
    for word,row in zip(pt,ct):
        for t,(a,c) in enumerate(zip(word,row)):
            node=t*m+cards.index(c)
            if labels[node] not in (None,a):return False
            labels[node]=a
            if a in previous:todo.append((node,previous[a]))
            previous[a]=node
    def find(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]];i=parent[i]
        return i
    while todo:
        a,b=map(find,todo.popleft())
        if a==b:continue
        if labels[a] is not None and labels[b] not in (None,labels[a]):return False
        for i in members[a]:
            for j in members[b]:
                t,s=i//m,j//m
                if t==s:return False
                if t+1<n and s+1<n and cls[t]==cls[s]:todo.append((i+m,j+m))
                if t and s and cls[t-1]==cls[s-1]:todo.append((i-m,j-m))
        parent[b]=a;labels[a]=labels[a] if labels[a] is not None else labels[b];members[a]+=members[b]
    return True


def main():
    source=HERE.parent/'data/corpus.json';data=json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    ct=[data[k][25:50] for k in ('E1','W1')]
    prior=HERE/'stutter_source_pairs.json';loc=HERE/'book_source/resources/common.csv'
    with loc.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.reader(f);en=next(reader).index('en')
        raw={f'{i}/{r[0]}':r[en] for i,r in enumerate(reader,2) if len(r)>en}
    results=[];files=[source,loc,prior,Path(__file__)]
    for rec in json.loads(prior.read_bytes())['records']:
        profile=rec['profile']
        if rec['source']=='game':
            pattern='[^a-z]' if profile=='letters' else '[^a-z]+'
            fields={k:re.sub(pattern,'' if profile=='letters' else ' ',v.replace(r'\n',' ').lower()).strip() for k,v in raw.items()}
        else:
            g=HERE/'english_grimm_source'/('en_'+profile+'.txt');fields={'grimm':g.read_text(encoding='utf-8').strip()};files.append(g)
        pairs=[]
        for a,t,b,u,left in rec['results'][3]['examples']:
            pt=[fields[a][t:t+25],fields[b][u:u+25]]
            pair=[closure(pt,ct),closure(pt[::-1],ct)]
            caps=[i for i in range(25) if pt[0][i].isspace()!=pt[1][i].isspace()]
            pairs.append(dict(source_positions=[a,t,b,u],orientations=pair,space_changes=caps))
        results.append(dict(source=rec['source'],profile=profile,pairs=pairs))
        print(rec['source'],profile,len(pairs),sum(any(x['orientations']) for x in pairs),sum(not x['space_changes'] and any(x['orientations']) for x in pairs),flush=True)
    rng=random.Random(1668)
    for _ in range(50):
        size=17;moves=[rng.sample(range(size),size) for k in range(3)]
        groups=rng.choices(range(3),k=size);deck=rng.sample(range(size),size)
        pts=[[],[]];cts=[[],[]]
        for t in range(25):
            h=rng.randrange(size);k=groups[h];j=rng.choice([i for i in range(size) if groups[i]==k])
            for s,x in enumerate((h,j)):
                pts[s].append(chr(65+x));cts[s].append(deck[x])
            deck=[deck[i] for i in moves[k]]
        assert closure([''.join(x) for x in pts],cts)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=results,coords='raw25:50 two simultaneous reads, source snippets from prior N1668 scan, all preexposed',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))


if __name__=='__main__':main()
