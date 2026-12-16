"""Group candidate return sites using context only, with both endpoints hidden."""
from collections import defaultdict, Counter
from pathlib import Path
import hashlib
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from eyes import load_corpus, pattern, parse_transcription


def group_sites(rows,gap):
    parent={}
    labels={}
    def root(x):
        while x!=parent[x]:
            parent[x]=parent[parent[x]]
            x=parent[x]
        return x
    seen={}
    for panel,row in rows.items():
        for i in range(len(row)-gap):
            site=panel,i
            parent[site]=site
            labels[site]=row[i]==row[i+gap]
            for left in (0,10,20):
                start=i-left
                end=i+gap+1+20-left
                if start<0 or end>len(row):
                    continue
                flank=tuple(row[start:i]+row[i+1:i+gap]+row[i+gap+1:end])
                signature=pattern(flank)
                key=(left,signature) if len(flank)-len(set(flank))>=3 else (left,'literal',flank)
                if key in seen:
                    parent[root(site)]=root(seen[key])
                else:
                    seen[key]=site
    groups=defaultdict(list)
    for site,flag in labels.items():
        groups[root(site)].append((site,flag))
    positive=[g for g in groups.values() if any(f for _,f in g)]
    return dict(raw=sum(labels.values()),groups=len(groups),positive_groups=len(positive),
                mixed=sum(any(not f for _,f in g) for g in positive),
                positive_groups_with_peer=sum(len(g)>1 for g in positive),
                sites=[[s for s,f in g if f] for g in positive])


def run():
    source=ROOT/'data/corpus.json'
    controls=Path(__file__).with_name('short_lag_resync_audit')/'controls.json'
    rows=load_corpus()
    reparsed,coords=parse_transcription()
    assert reparsed==rows
    lengths={k:[min(x[0] for x in point)//2 for point in c] for k,c in coords.items()}
    gaps=range(1,9)
    sample=[2,1,4,0,2,5,3,4,6,1,3,8,6,2,4,1,6,3,7,1,4,2,0,5,4,7,2,8,4,9,1,4,8,9,3]
    replica=[x+10 for x in sample]
    assert group_sites({'a':sample,'b':replica},4)['positive_groups_with_peer']
    replica[4]=25
    assert group_sites({'a':sample,'b':replica},4)['mixed']
    target=[group_sites(rows,k) for k in gaps]
    null=[]
    for case in json.loads(controls.read_bytes()):
        null.append([{k:v for k,v in group_sites(case['full'],g).items() if k!='sites'} for g in gaps])
    boundary={}
    for gap in gaps:
        counts=Counter()
        for k,row in rows.items():
            for i in range(len(row)-gap):
                counts[str(lengths[k][i]!=lengths[k][i+gap]),row[i]==row[i+gap]]+=1
        boundary[gap]={str(k):v for k,v in counts.items()}
    return dict(target=target,controls=null,boundary=boundary,coords='raw0 header-inclusive all nine, retrospective',
                hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (source,controls,Path(__file__))})


if __name__=='__main__':
    data=run()
    Path(__file__).with_suffix('.json').write_text(json.dumps(data))
    for i,t in enumerate(data['target']):
        v=[n[i]['positive_groups'] for n in data['controls']]
        print(i+1,t['raw'],t['positive_groups'],t['mixed'],t['positive_groups_with_peer'],min(v),max(v),sum(n>=t['positive_groups'] for n in v))
