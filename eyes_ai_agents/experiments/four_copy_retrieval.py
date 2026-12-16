"""Retrieve a fourth or additional 27-cell window by cross-copy recurrence."""
from itertools import combinations
from pathlib import Path
import hashlib,json,random
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]
CORPUS=ROOT/'data/corpus.json'
WIDTH=27
COPIES=[('W1',30),('E2',35),('W1',60),('E2',70)]

def edges(row):
    return {(i,j) for i,j in combinations(range(len(row)),2) if row[i]==row[j]}

def run(data,training):
    patterns=[edges(data[k][start:start+WIDTH]) for k,start in training]
    required=set.intersection(*patterns)
    allowed=set.union(*patterns)
    hits=[]
    counts=Counter()
    for k,row in data.items():
        for start in range(len(row)-WIDTH+1):
            if any(k==n and abs(start-s)<WIDTH for n,s in training):continue
            e=edges(row[start:start+WIDTH])
            missing=len(required-e)
            extra=len(e-allowed)
            counts[missing,extra]+=1
            if missing<=1:hits.append(dict(panel=k,start=start,missing=missing,extra=extra))
    return dict(required=sorted(required),allowed=sorted(allowed),candidates=sum(counts.values()),
                scores={str(k):v for k,v in sorted(counts.items())},hits=hits)

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    out=[]
    for i,held in enumerate(COPIES):
        r=run(data,COPIES[:i]+COPIES[i+1:])
        e=edges(data[held[0]][held[1]:held[1]+WIDTH])
        missing=len(set(r['required'])-e)
        extra=len(e-set(r['allowed']))
        print(held,len(r['required']),missing,extra,r['scores'].get(str((0,0)),0),r['candidates'])
        out.append(dict(held=held,result=r,held_score=[missing,extra]))
    r=run(data,COPIES)
    print('fifth',len(r['required']),r['scores'].get(str((0,0)),0),'of',r['candidates'],r['hits'][:8])
    # Smallest positive-only signature retrieving exactly the four raw starts,
    # including windows overlapping those starts in the competing locations.
    candidates={(k,s):edges(row[s:s+WIDTH]) for k,row in data.items() for s in range(len(row)-WIDTH+1)}
    required=r['required']
    hist={}
    shortest=[]
    for size in range(1,len(required)+1):
        for subset in combinations(required,size):
            found={loc for loc,pattern in candidates.items() if set(subset)<=pattern}
            hist.setdefault(size,[]).append(len(found))
            if found==set(COPIES) and (not shortest or len(shortest[0])==size):shortest.append(subset)
    print('positive-only',len(candidates),hist,shortest)
    def gapped(d):
        matches=[]
        for delta in (-1,1):
            width=WIDTH+delta
            for gap in range(1,min(width,WIDTH)):
                if delta<0 and any(gap in pair for pair in required):continue
                mapped=[tuple(i+delta*(i>=gap) for i in pair) for pair in required]
                for k,row in d.items():
                    for start in range(len(row)-width+1):
                        if any(k==n and start<s+WIDTH and s<start+width for n,s in COPIES):continue
                        if all(row[start+i]==row[start+j] for i,j in mapped):
                            matches.append((k,start,delta,gap))
        return matches
    gapped_hits=gapped(data)
    for delta in (-1,1):
        planted_gap={k:v.copy() for k,v in data.items()}
        body=data['W1'][30:57].copy()
        if delta<0:del body[7]
        else:body.insert(7,22)
        planted_gap['W2'][50:50+len(body)]=body
        assert ('W2',50,delta,7) in gapped(planted_gap)
    print('gapped',gapped_hits)
    rp=random.Random(2049)
    relabel=rp.sample(range(83),83)
    planted={k:v.copy() for k,v in data.items()}
    planted['W2'][50:77]=[relabel[v] for v in data['W1'][30:57]]
    check=run(planted,COPIES)
    assert any(h['panel']=='W2' and h['start']==50 and h['missing']==h['extra']==0 for h in check['hits'])
    files=[CORPUS,Path(__file__)]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(width=WIDTH,copies=COPIES,leave_one=out,
        fifth=r,gapped_fifth=gapped_hits,all_windows=len(candidates),subset_counts=hist,shortest_exact_positive_signatures=shortest,plant='Independent alphabet relabel W1[30:57) into W2[50:77), recovered exact.',
        scope='Every nonoverlapping same-direction contiguous window of length 27 in full nine raw header-inclusive panels; exposed historical locations. No key or PT assumption.',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
if __name__=='__main__':main()


