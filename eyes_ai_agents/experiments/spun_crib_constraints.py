"""Root-free crib filters for the common post-rotation of the read banks."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import random
import re

from spun_joint_fit import ROOT,advance,physical_rows,spin


def support_tables(rows,n):
    # Landing after an emission depends solely on the within-bank rank.
    assert all(rows[h//20][h]==60+h%20 for h in range(60))
    tables=[None]
    landing=[{60+r} for r in range(20)]
    for gap in range(1,n):
        rank=[sum(1<<r for r in {s%20 for s in slots if s<60}) for slots in landing]
        tables.append(rank)
        landing=[{row[s] for s in slots for row in rows} for slots in landing]
    return tables


def rank_test(text,ct,tables):
    full=(1<<20)-1
    spots={}
    for t,x in enumerate(ct):
        spots.setdefault(x,[]).append(t)
    graph={}
    for times in spots.values():
        for i,t in enumerate(times):
            for u in times[i+1:]:
                a,b=text[t],text[u]
                table=tables[u-t]
                if all(m==full for m in table):
                    continue
                if a==b and not any(m & (1<<r) for r,m in enumerate(table)):
                    return False
                prev=graph.get((a,b))
                graph[a,b]=table if prev is None else [x&y for x,y in zip(prev,table)]
    domains=dict.fromkeys(text,full)
    while True:
        changed=False
        for (a,b),rows in graph.items():
            la=lb=0
            for r,opts in enumerate(rows):
                bit=1<<r
                if not domains[a]&bit:
                    continue
                opts &= domains[b] if a!=b else bit
                if opts:
                    la|=bit;lb|=opts
            if not la:
                return False
            if la!=domains[a] or lb!=domains[b]:
                domains[a]=la;domains[b]=lb;changed=True
        if not changed:
            return True


def isomorph_ok(text,ct):
    # Equal input substrings induce the same ciphertext repetition pattern.
    # Only a positive card return needs searching; every contradiction
    # includes a repeated pair on at least one of the two occurrences.
    for t,x in enumerate(ct):
        for u in range(t+1,len(ct)):
            if ct[u]!=x:
                continue
            seg=text[t:u+1]
            i=text.find(seg)
            while i!=-1:
                if ct[i]!=ct[i+u-t]:
                    return False
                i=text.find(seg,i+1)
    return True


def inputs():
    raw=(ROOT/'data/corpus.json').read_bytes()
    panels=json.loads(raw)['full']
    fit=Path(__file__).with_name('packet_class_returns.json')
    r=spin(physical_rows(*json.loads(fit.read_bytes())['selected_rules']),1)
    q=Path(__file__).with_name('naugam_transcribing_scan.json')
    text=json.loads(q.read_bytes())['quote']
    sources={'literal':text.replace('\n',' '),'letters':re.sub('[^a-z]','',text.lower())}
    return raw,panels,r,q,sources


def plant(text,rows,seed):
    rng=random.Random(seed)
    alphabet=sorted(set(text))
    heads=dict(zip(alphabet,rng.sample(range(60),len(alphabet))))
    deck=rng.sample(range(83),83)
    ct=[]
    for c in text:
        h=heads[c]
        ct.append(deck[h]);deck=advance(deck,rows[h//20])
    return ct


def main():
    raw,panels,rows,q,sources=inputs()
    tables=support_tables(rows,max(map(len,panels.values())))
    for i,text in enumerate(sources.values()):
        p=text[3:106]
        ct=plant(p,rows,1841+i)
        assert rank_test(p,ct,tables) and isomorph_ok(p,ct)
    results={}
    for mode,source in sources.items():
        for name,p in panels.items():
            body=p[1:]
            for control,ct in [('actual',body),('rotated',body[len(body)//2:]+body[:len(body)//2])]:
                count=Counter();passed=[]
                for off in range(len(source)-len(ct)+1):
                    word=source[off:off+len(ct)]
                    count['tested']+=1
                    if not rank_test(word,ct,tables):
                        continue
                    count['rank']+=1
                    if isomorph_ok(word,ct):
                        passed.append(off)
                results[f'{mode}/{name}/{control}']=dict(counts=count,survivors=passed)
    return dict(corpus_sha256=sha256(raw).hexdigest(),source_sha256=sha256(q.read_bytes()).hexdigest(),
                rows_sha256=sha256(bytes(x for r in rows for x in r)).hexdigest(),
                code_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                coordinates='raw[1:end) full panel body, offsets in normalized quote',results=results)


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
