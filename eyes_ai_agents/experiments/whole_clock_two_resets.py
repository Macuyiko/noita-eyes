import json,itertools
from pathlib import Path
from hashlib import sha256
from west_clock_pack import solve
if __name__=='__main__':
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'west_clock_pack.py',Path(__file__)]
    panels=json.loads(files[0].read_bytes())['full']
    rows={p:w for p,w in panels.items() if p not in ('E3','W3')}
    for p in ('E3','W3'):
        rows[p+'a']=panels[p][:61]
        rows[p+'b']=panels[p][61:]
    ties=[('E5',t,'W4',t+1+(t>=66)) for t in range(33,99)]
    assert sum(map(len,rows.values()))==1036
    target=solve(rows,ties,41,90,here/'whole_clock_two_resets.log')
    print({k:v for k,v in target.items() if k not in ('heads','roots')})
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(target=target,coords='Complete nine raw[0:end) panels, cut E3 and W3 immediately before raw61. Private deck per initial panel and per reset. Common guarded 83-cycle, max41 readable, E5/W4 66 aligned heads. Resets arbitrary, outside ordinary guard. 16 workers 90 seconds, all target exposed.',hashes={str(p.relative_to(here.parent)):sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))
