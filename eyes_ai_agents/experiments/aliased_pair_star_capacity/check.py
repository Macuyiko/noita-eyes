import hashlib
import itertools
import json
import math
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def degrees(rows,offset):
    labels=set(c for r in rows for c in r[offset:]);out={}
    for c in labels:
        adjacent=set()
        for row in rows:
            for j in range(offset,len(row)):
                if row[j]!=c:continue
                if j>offset:adjacent.add(row[j-1])
                if j+1<len(row):adjacent.add(row[j+1])
        adjacent.discard(c);out[c]=len(adjacent)
    return out

def audit_census(rows,record):
    offset=record['offset'];dg=degrees(rows,offset)
    assert record['degrees']=={str(c):d for c,d in sorted(dg.items())}
    assert record['alphabet']==len(dg)
    for n,b in zip(range(3,21),record['bounds']):
        need=sum(max(1,(d+2*n-5)//(2*n-4))for d in dg.values())
        assert b==dict(cards=n,required_pairs=need,available_pairs=n*(n-1)//2,passes=need<=n*(n-1)//2)
    assert record['high_degree_labels']==sorted(c for c,d in dg.items()if d>24)
    assert set(map(int,record['first_occurrences']))==set(dg)
    for c,where in record['first_occurrences'].items():
        panel,j=where;assert j>=offset and rows[panel][j]==int(c)
    for c,neighbors in record['nine_high_certificates'].items():
        assert len(neighbors)==25 and len({v[0]for v in neighbors})==25
        for other,panel,j in neighbors:
            assert j>=offset and set(rows[panel][j:j+2])=={int(c),other}
    return dg

def advance(pos,j):
    return {card:j if slot==0 else 0 if slot==1 else 1 if slot==j else slot for card,slot in pos.items()}

def evaluate(word,key,chart):
    pos={c:i for i,c in enumerate(key)};ct=[]
    for symbol in word:
        j=symbol+2;assert 2<=j<len(key)
        a=next(c for c,x in pos.items()if x==1);b=next(c for c,x in pos.items()if x==j)
        ct.append(chart[tuple(sorted((a,b)))]);pos=advance(pos,j)
    return ct,[next(c for c,x in pos.items()if x==j)for j in range(len(key))]

def pattern(row):
    return [next(j for j,v in enumerate(row)if v==c)for c in row]

def main():
    r=json.loads((HERE/'result.json').read_bytes())
    for path,h in r['hashes'].items():assert sha(ROOT/path)==h
    x=json.loads((ROOT/'data/corpus.json').read_bytes());rows=[x['full'][n]for n in x['names']];assert sum(map(len,rows))==1036
    for record in r['actual']:
        dg=audit_census(rows,record);assert len(dg)==83 and len(record['nine_high_certificates'])==9
        assert 83+len(record['nine_high_certificates'])>91
        assert next(b['cards']for b in record['bounds']if b['passes'])==15
    for control in r['renamings']:
        mapping=random.Random(control['seed']).sample(range(83),83);renamed=[[mapping[c]for c in row]for row in rows]
        for rec,original in zip(control['cases'],r['actual']):
            audit_census(renamed,rec);assert rec['bounds']==original['bounds']
    source=json.loads((HERE/'sources.json').read_bytes());charts={};cells=0
    for s in source:
        n=s['cards'];chart={tuple(edge):v for edge,v in s['chart']};charts[n]=chart
        assert set(chart)==set(itertools.combinations(range(n),2)) and len(set(chart.values()))==83
        fibers={c:[e for e,v in chart.items()if v==c]for c in set(chart.values())}
        assert all(len(set().union(*(set(e)for e in es)))==2*len(es)for es in fibers.values())
        rng=random.Random(s['seed']);key=rng.sample(range(n),n);assert key==s['key']and digest(key)==s['key_hash']
        assert s['inputs']==[[rng.randrange(n-2)for _ in row]for row in rows]
        for hh,ct in zip(s['inputs'],s['rows']):
            assert evaluate(hh,key,chart)[0]==ct and all(a!=b for a,b in zip(ct,ct[1:]))
            pos={c:i for i,c in enumerate(key)};decoded=[]
            for color in ct:
                anchor=next(c for c,i in pos.items()if i==1)
                choices=[e for e in fibers[color]if anchor in e]
                assert len(choices)==1
                other=next(c for c in choices[0]if c!=anchor);j=pos[other];assert j>=2
                decoded.append(j-2);pos=advance(pos,j);cells+=1
            assert decoded==hh
        audit_census(s['rows'],s['census']);assert s['census']['bounds'][n-3]['passes']
    assert charts[14]=={edge:i%83 for i,edge in enumerate(itertools.combinations(range(14),2))}
    counter=0
    for case in r['counterexamples']:
        assert case['fixed_word']==[0,1,2]and case['histories']==8192 and case['length']==64
        n=case['cards'];assert len(case['found'])==2
        outputs=[]
        for found in case['found']:
            assert len(found['history'])==64
            entry=evaluate(found['history'],list(range(n)),charts[n])[1];assert entry==found['entry']
            ct=evaluate(case['fixed_word'],entry,charts[n])[0];assert ct==found['output']and pattern(ct)==found['pattern']
            outputs.append(pattern(ct));counter+=1
        assert sorted(outputs)==[[0,1,0],[0,1,2]]
    # Independent exhaustive mechanics; known-key card names may be relabeled.
    count=0
    for n in range(3,7):
        for word in itertools.product(range(n-2),repeat=5):
            pos={c:c for c in range(n)};old=None
            for h in word:
                edge={c for c,i in pos.items()if i in [1,h+2]}
                if old is not None:assert len(old&edge)==1 and old!=edge
                old=edge;pos=advance(pos,h+2)
            count+=1
    assert count==r['small']['input_words']==1300
    edges=list(itertools.combinations(range(4),2));chartcases=0
    for colors in itertools.product(range(3),repeat=6):
        for color in set(colors):
            fiber=[e for e,c in zip(edges,colors)if c==color]
            neighbors={colors[j]for e in fiber for j,f in enumerate(edges)if e!=f and set(e)&set(f)}-{color}
            assert len(neighbors)<=4*len(fiber)
        chartcases+=1
    assert chartcases==r['small']['all_four_card_three_color_charts']==729
    audit=dict(status='PASS',actual_certificate_frames=3,physical_codec_cells=cells,
        reachable_isomorphism_counterexamples=counter,exhaustive_words=count,all_small_charts=chartcases,
        result_hash=sha(HERE/'result.json'),checker_hash=sha(Path(__file__)))
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit,indent=2))

if __name__=='__main__':main()
