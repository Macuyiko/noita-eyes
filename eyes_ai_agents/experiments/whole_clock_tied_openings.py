import json
from hashlib import sha256
from pathlib import Path
from whole_clock_tied_trigger import solve
here=Path(__file__).parent
files=[here.parent/'data/corpus.json',here/'west_clock_drop_ties.json',here/'whole_clock_tied_trigger.py',Path(__file__)]
p=json.loads(files[0].read_bytes())['full']
omit,=json.loads(files[1].read_bytes())['survivors']
ties=[('E5',i,'W4',i+1+(i>=66)) for i in range(33,99)]+[('E4',i,'W4',i+3) for i in range(68,102) if i not in omit]+[('E2',i,'E2',i+35) for i in range(39,71)]
openings=[(a,i,b,i) for a,b,n in [('E1','W1',24),('E1','E2',24),('E4','E5',20),('E4','W4',20)] for i in range(1,n+1)]
assert all(p[a][i]==p[b][j] for a,i,b,j in openings)
r=solve(p,ties+openings,{'E3':[44],'W3':[80]},6,60,here/'two_cut_openings.log')
print(r['status'],len(r.get('readable',[])))
Path(__file__).with_suffix('.json').write_text(json.dumps(dict(result=r,coords='All nine full panels raw0. Same 127 ties and known two +6 events as whole_clock_tied_trigger plus 88 shared opening input ties, 60s/16 workers.',hashes={str(f.relative_to(here.parent)):sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
