"""Locate two actual source passages matching the synchronous-stutter equality pattern."""
import csv
import hashlib
from collections import defaultdict
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent


def scan(fields,diff,keep):
    n=len(diff);equal=[i for i in range(n) if not diff[i]]
    different=[i for i in range(n) if diff[i]]
    # Group by the two equality blocks, then compare only distinct differing texts.
    indexes=defaultdict(list)
    spans=[]
    for i in equal:
        if spans and spans[-1][1]==i:spans[-1]=(spans[-1][0],i+1)
        else:spans.append((i,i+1))
    seen=set();hits=[];best=-1;qualified=0
    for label,field in fields:
        for t in range(len(field)-n+1):
            w=field[t:t+n];before=field[max(0,t-24):t]
            if (w,before) in seen:continue
            seen.add((w,before))
            sig=tuple(w[a:b] for a,b in spans)
            bucket=indexes[sig]
            # Repeated occurrences can have distinct preceding contexts.
            for old,oldbefore,oldlabel,oldpos in bucket:
                if all(old[k]!=w[k] for k in different):
                    left=0
                    for a,b in zip(reversed(before),reversed(oldbefore)):
                        if a!=b:break
                        left+=1
                    qualified+=left==24;best=max(left,best)
                    if keep:hits.append([oldlabel,oldpos,label,t,left])
            bucket.append((w,before,label,t))
    # Report unique text/context pairs independently of repeated field names.
    return hits,best,qualified


def main():
    source=HERE.parent/'data/corpus.json';data=json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    e,w=data['E1'],data['W1']
    diff=[a!=b for a,b in zip(e[25:50],w[25:50])]
    assert diff==[True]*4+[False]*4+[True]*4+[False]*13 and e[1:25]==w[1:25]
    loc=HERE/'book_source/resources/common.csv'
    with loc.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.reader(f);en=next(reader).index('en')
        fields=[(f'{i}/{row[0]}',row[en]) for i,row in enumerate(reader,2) if len(row)>en]
    files=[source,loc,Path(__file__)];out=[]
    for profile in ('letters','space'):
        def normalize(s):
            s=s.replace(r'\n',' ').lower()
            return re.sub('[^a-z]','',s) if profile=='letters' else re.sub('[^a-z]+',' ',s).strip()
        grimm=HERE/'english_grimm_source'/('en_'+profile+'.txt')
        files.append(grimm)
        for label,items in [('game',[(k,normalize(s)) for k,s in fields]),('grimm',[('grimm',grimm.read_text(encoding='utf-8').strip())])]:
            result=[]
            for shift in range(1,8):
                pattern=[not(shift<=i<shift+4 or i>=12) for i in range(25)]
                # All placements receive identical evaluation including the left-context test.
                hits,best,full=scan(items,pattern,True)
                result.append(dict(shift=shift,hits=len(hits),left_max=best,full=full,examples=sorted(hits,key=lambda h:-h[-1]) if shift==4 else []))
            out.append(dict(source=label,profile=profile,results=result,windows=sum(max(0,len(s)-24) for _,s in items)))
            print(label,profile,[(r['hits'],r['left_max']) for r in result],flush=True)
    pre='abcdefghijklmnopqrstuvwx'
    a='abcd'+'efgh'+'ijkl'+'mnopqrstuvwxy';b='wxyz'+'efgh'+'abcd'+'mnopqrstuvwxy'
    hits,best,full=scan([('a',pre+a),('b',pre+b)],diff,True)
    assert best==24 and full==1 and ['a',24,'b',24,24] in hits
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=out,coords='raw25:50 target; raw1:25 preceding context scored after selection. Source offsets after normalization, no game-field joins. Exposed corpus.',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))


if __name__=='__main__':main()
