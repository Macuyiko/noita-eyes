"""Character-equality filters from fixed notch meanings; no unequal-letter assumptions."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import json
from static_notch_clock import CORPUS,ties,classes

def repeats(symbols):
    seen={};out=[]
    for i,x in enumerate(symbols):
        if x in seen:out.append((seen[x],i))
        else:seen[x]=i
    return out

def count(text,symbols):
    pairs=repeats(symbols)
    return sum(all(text[t+a]==text[t+b] for a,b in pairs) for t in range(len(text)-len(symbols)+1))

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    e=ties(data)
    weights=Counter(tuple(sorted((data[k][t],data[j][u]))) for group in e.values() for (k,t),(j,u) in group)
    def triples(c):
        return [(k,i) for k,row in data.items() for i in range(1,len(row)-2) if c[row[i]]==c[row[i+1]]==c[row[i+2]]]
    c=classes(weights)
    forced=triples(c)
    keys=sorted(weights)
    # Once any cost-d solution exists, no solution using >d/minweight edges can beat it.
    best=sum(weights.values());repairs=[];n=0
    while n<=len(keys) and n*min(weights.values())<=best:
        for cut in combinations(keys,n):
            cost=sum(weights[x] for x in cut)
            if cost>best:continue
            if triples(classes(set(keys)-set(cut))):continue
            if cost<best:best=cost;repairs=[]
            repairs.append(cut)
        n+=1
    here=Path(__file__).parent
    sources=[here/'english_grimm_source'/('en_'+style+'.txt') for style in ('letters','space')]+[here/'lumikki_rank_source'/('fi_'+style+'.normalized.txt') for style in ('letters','space')]
    scores={}
    for source in sources:
        text=source.read_text(encoding='utf-8-sig').strip()
        result={}
        for tag,i in [('opening',1),('reunion',41)]:
            seq=data['E1'][i:i+10]
            result[tag]=dict(raw_start=i,window_count=len(text)-9,literal_only=count(text,seq),forced=count(text,[c[x] for x in seq]),forced_checks=repeats([c[x] for x in seq]))
        scores[source.name]=result
    path=Path(__file__)
    print(forced,best,len(repairs),scores,flush=True)
    path.with_suffix('.json').write_text(json.dumps(dict(triples=forced,minimum_dropped_occurrences=best,minimum_repairs=repairs,scores=scores,coordinates='raw zero-based header-inclusive',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in [path,CORPUS,here/'static_notch_clock.py',here/'paperclip_hidden_predecessor.py']+sources}),indent=1))

if __name__=='__main__':main()
