"""Same-time, same-multiplicity controls for the actual H3 mapping under N2071."""
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
from paperclip_header_shift import CORPUS, run, ties

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    e=ties(data)
    groups=defaultdict(list)
    for (left,i),(right,j) in e['H3']:
        assert left=='E4' and right=='W4' and j-i==3
        groups[data[right][j]].append(j)
    symbols=sorted(k for k,v in groups.items() if len(v)==2)
    assert sorted(map(len,groups.values()))==[2,2,2,2,2,3]
    path=Path(__file__)
    perms=list(permutations(symbols))
    out=[]
    with path.with_suffix('.log').open('w',encoding='utf8') as log:
        for i,p in enumerate(perms):
            raw=list(data['W4'])
            for src,dst in zip(symbols,p):
                for j in groups[src]:raw[j]=dst
            assert Counter(raw)==Counter(data['W4'])
            ds=dict(data,W4=raw)
            assert ties(ds)==e
            row={'permutation':p,'real':list(p)==symbols}
            if any(x==y for x,y in zip(raw,raw[1:])):
                row['status']='out of control set: adjacent repeat'
            else:
                log.write('\nTEST '+str(p)+'\n')
                row.update(run(ds,e,'E2',22,1,list(e),log,8))
            out.append(row)
            if (i+1)%20==0:print(i+1,dict(Counter(z['status'] for z in out)),flush=True)
    files=[path,CORPUS,path.with_name('paperclip_header_shift.py'),path.with_name('paperclip_hidden_predecessor.py'),path.with_name('paperclip_three_distances.py')]
    path.with_suffix('.json').write_text(json.dumps(dict(results=out,h3_w4_groups=groups,source_order=symbols,coordinates='raw zero-based header-inclusive',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in files}),indent=1))

if __name__=='__main__':main()
