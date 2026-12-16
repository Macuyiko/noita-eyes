import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from eyes import parse_transcription

rows = json.loads((ROOT/'data/corpus.json').read_bytes())['full']
raw, coords = parse_transcription()
assert rows == raw and sum(map(len, rows.values())) == 1036

def mapping(a,b):
    f,g={},{}
    for x,y in zip(a,b,strict=True):
        if x in f and f[x]!=y or y in g and g[y]!=x:
            return None
        f[x],g[y]=y,x
    return f

def distances(a):
    prev={}; out=[]
    for i,x in enumerate(a):
        out.append(i-prev[x] if x in prev else 0)
        prev[x]=i
    return out

a,b=rows['W1'][29:57],rows['E2'][34:62]
f=mapping(a,b)
assert f is not None and len(f)==21 and distances(a)==distances(b)
core=mapping(a[5:21],b[5:21])
assert core is not None
back={v:k for k,v in core.items()}
cells=[]
seen={}
for k,(x,y) in enumerate(zip(a,b)):
    state='core' if 5<=k<21 else ('hit' if core.get(x)==y else
            'conflict' if x in core or y in back else 'new')
    cells.append(dict(offset=k,W1=29+k,E2=34+k,values=[x,y],
        classification=state,previous_offset=seen.get(x),
        W1_glyphs=coords['W1'][29+k],E2_glyphs=coords['E2'][34+k]))
    seen[x]=k

def compare(n,i,m,j,length):
    x,y=rows[n][i:i+length],rows[m][j:j+length]
    assert len(x)==len(y)==length
    first=next((k for k in range(length) if mapping(x[:k+1],y[:k+1]) is None),None)
    return dict(left=[n,i,i+length],right=[m,j,j+length],
        first_conflict_offset=first,distances_left=distances(x),distances_right=distances(y))

out=dict(coordinates='zero-based header-inclusive half-open',
    hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in
        ['data/corpus.json','data/raw/messages.txt','eyes.py',
         'experiments/w1_e2_overlap/PLAN.md','experiments/w1_e2_overlap/run.py']},
    map=sorted(f.items()),core_map=sorted(core.items()),cells=cells,
    boundary_tests=[compare('W1',28,'E2',33,29),compare('W1',29,'E2',34,29)],
    copied_comparisons=[compare('W1',29,'E2',69,40),
        compare('W1',59,'E2',69,40),compare('W1',29,'W1',59,40),
        compare('E2',34,'E2',69,40)],
    core_flanks={s:sum(c['classification']==s for c in cells)
                 for s in ['core','hit','new','conflict']})
(HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:out[k] for k in ['map','core_flanks','boundary_tests','copied_comparisons']},indent=2))
