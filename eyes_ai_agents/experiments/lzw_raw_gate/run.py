from collections import Counter
import hashlib,itertools,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]

def encode(text,k):
    d={(i,):i for i in range(k)};w=();out=[]
    for c in text:
        v=w+(c,)
        if v in d:w=v
        else:
            out.append(d[w]);d[v]=len(d);w=(c,)
    if w:out.append(d[w])
    return out

def decode(code,k):
    if not code:return []
    d=[(i,) for i in range(k)];w=d[code[0]];out=list(w)
    for c in code[1:]:
        v=d[c] if c<len(d) else w+(w[0],)
        assert c<=len(d)
        out.extend(v);d.append(w+(v[0],));w=v
    return out

def inspect(rows,start):
    panels=[]
    for n,row in rows.items():
        positions={}
        for i in range(start,len(row)-1):
            pair=tuple(row[i:i+2]);positions.setdefault(pair,[]).append(i)
        repeated=[dict(pair=list(p),positions=pos) for p,pos in positions.items() if len(pos)>1]
        panels.append(dict(name=n,repeated_bigrams=repeated,
            distinct_repeated=len(repeated),extra_occurrences=sum(len(x['positions'])-1 for x in repeated)))
    prefixes=[]
    for t in range(max(map(len,rows.values()))-start):
        union=set(c for row in rows.values() for c in row[start:start+t+1])
        prefixes.append(dict(last_relative_position=t,distinct=len(union),K_bound=len(union)-t))
    return dict(start_raw=start,panels=panels,
        max_initial_alphabet_bound=max(p['K_bound'] for p in prefixes),
        strongest_prefix=max(prefixes,key=lambda p:p['K_bound']),prefixes=prefixes)

def main():
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    calibration=[]
    for k,limit in [(2,14),(3,9)]:
        count=0
        for length in range(limit+1):
            for text in itertools.product(range(k),repeat=length):
                codes=encode(text,k)
                assert decode(codes,k)==list(text)
                assert len(set(zip(codes,codes[1:])))==max(0,len(codes)-1)
                assert all(c<=k+i-1 for i,c in enumerate(codes) if i>0)
                count+=1
        calibration.append(dict(alphabet=k,max_length=limit,texts=count))
    out=dict(hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in
        ['data/corpus.json','experiments/lzw_raw_gate/PLAN.md','experiments/lzw_raw_gate/run.py']},
        calibration=calibration,cases=[inspect(rows,s) for s in [0,1]])
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(dict(calibration=calibration,cases=[dict(start_raw=c['start_raw'],
        max_K_bound=c['max_initial_alphabet_bound'],strongest_prefix=c['strongest_prefix'],
        repeats=[(p['name'],p['distinct_repeated'],p['extra_occurrences']) for p in c['panels']])
        for c in out['cases']]),indent=2))

if __name__=='__main__':main()
