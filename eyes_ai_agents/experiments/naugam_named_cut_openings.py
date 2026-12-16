"""Necessary plaintext structure when identical CT is read under distinct cuts."""
from collections import defaultdict
import csv
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import random
import re
import numpy as np

here=Path(__file__).parent


def translated(u,v):
    # Caller already established equal shapes. The partial action of a
    # nonzero translation on Z/83 cannot contain a shorter directed cycle.
    mapping=dict(zip(u,v))
    for c in mapping:
        seen=set()
        while c in mapping:
            if c in seen:return False
            seen.add(c)
            c=mapping[c]
    return True


def consistent_triple(words):
    a,b,c=words
    for step in range(2,83):
        adj=defaultdict(list)
        for w,delta in ((b,1),(c,step)):
            for x,y in set(zip(a,w)):
                adj[x].append((y,delta)); adj[y].append((x,-delta))
        done=set()
        for start in adj:
            if start in done: continue
            pos={start:0}
            stack=[start]
            contradiction=False
            while stack and not contradiction:
                x=stack.pop()
                for y,delta in adj[x]:
                    want=(pos[x]+delta)%83
                    if y in pos:
                        if pos[y]!=want:
                            contradiction=True
                            break
                    else:
                        pos[y]=want
                        stack.append(y)
            if contradiction or len(set(pos.values()))!=len(pos):break
            done.update(pos)
        else:
            return True # free components may still require a packing test
    return False


def collect(fields,L):
    buckets=defaultdict(set)
    starts=0
    # Encode equality shape by previous distance, or zero at first use.
    for text in fields:
        if len(text)<L:continue
        starts+=len(text)-L+1
        prev={}
        dist=np.zeros(len(text),dtype=np.uint8)
        for i,c in enumerate(text):
            dist[i]=min(i-prev.get(c,i-L),L)
            prev[c]=i
        view=np.lib.stride_tricks.sliding_window_view(dist,L)
        keys=np.ascontiguousarray(np.where(view<=np.arange(L),view,0),dtype=np.uint8)
        for i,key in enumerate(keys):
            buckets[key.tobytes()].add(text[i:i+L])
    pairs=triples=survivors=0
    sample=None
    for group in buckets.values():
        if len(group)<2:continue
        neighbors=defaultdict(set)
        for a,b in combinations(sorted(group),2):
            if translated(a,b):
                pairs+=1
                neighbors[a].add(b)
        for a in list(neighbors):
            for b in neighbors[a]:
                for c in neighbors[a]&neighbors.get(b,set()):
                    triples+=1
                    if consistent_triple((a,b,c)):
                        survivors+=1
                        if sample is None:sample=[a,b,c]
    return dict(starts=starts,unique_pairs=pairs,unique_triples=triples,triple_pass=survivors,sample=sample)


if __name__=='__main__':
    rng=random.Random(1975001)
    word=''.join(chr(65+rng.randrange(10)) for _ in range(24))
    positive=[word,''.join(chr(ord(c)+3) for c in word),''.join(chr(ord(c)+6) for c in word)]
    assert collect(positive,24)['triple_pass']==1
    assert collect([w[::-1] for w in positive],24)['triple_pass']==1
    assert not translated('abca','bcab')
    src=here.parent/'data/corpus.json'
    full=json.loads(src.read_bytes())['full']
    assert full['E1'][1:25]==full['W1'][1:25]==full['E2'][1:25]
    assert full['E4'][1:21]==full['W4'][1:21]==full['E5'][1:21]
    files={'Finnish Grimm letters':here/'lumikki_rank_source/fi_letters.normalized.txt',
           'Finnish Grimm spaces':here/'lumikki_rank_source/fi_space.normalized.txt',
           'English Grimm letters':here/'english_grimm_source/en_letters.txt',
           'English Grimm spaces':here/'english_grimm_source/en_space.txt',
           'Crawford':here/'kalevala_source/resources/text.bin',
           'Game English':here/'book_source/resources/common.csv'}
    reports={}
    for group,path in files.items():
        if group=='Game English':
            with path.open(encoding='utf-8-sig',newline='') as f:
                fields=[re.sub('[^a-z]','',r[1].lower().replace(r'\n',' ')) for i,r in enumerate(csv.reader(f)) if i and len(r)>1]
        elif group=='Crawford':
            fields=[re.sub('[^a-z]','',path.read_bytes().decode('utf-8-sig').lower())]
        else:
            fields=[path.read_text(encoding='utf-8').strip()]
        reports[group]={L:collect(fields,L) for L in (20,24)}
        print(group,[(r['unique_pairs'],r['unique_triples'],r['triple_pass']) for r in reports[group].values()],flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=reports,
        coordinates='All within-field or normalized-book starts of length20/24; target E4/W4/E5 raw[1,21) and E1/W1/E2 raw[1,25). Previously exposed. Counts of distinct strings, not occurrences.',
        hashes={str(p.relative_to(here.parent)):sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__),*files.values())}),indent=1))
