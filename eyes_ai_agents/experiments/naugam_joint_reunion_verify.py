"""Verify the stored two-panel construction using a moving pointer instead of rotations."""
import hashlib
import json
from pathlib import Path

here=Path(__file__).parent
source=here.parent/'data/corpus.json'
artifact=here/'naugam_joint_reunion_repair.json'
key=json.loads(artifact.read_bytes())['result']
rows=json.loads(source.read_bytes())['full']
assert sorted(key['key'])==list(range(83))
report={}
for n,row in rows.items():
    cards=key['key'].copy()
    tape=key['replay'].get(n,{}).get('heads')
    if tape is not None:
        assert len(tape)==len(row)-1
    states={}
    report[n]=dict(admitted=0)
    for t,eye in enumerate(row[1:],1):
        if t in (25,29,33,37):
            states[t]=cards.copy()
        origin=(-8*(t-1))%83
        h=tape[t-1] if tape is not None else (cards.index(eye)-origin)%83
        if h>=41:
            assert tape is None
            report[n]['first_failure']=[t,eye,h]
            break
        assert 0<=h<41
        i=(origin+h)%83
        j=(i+33)%83
        assert cards[i]==eye
        cards[i],cards[j]=cards[j],cards[i]
        report[n]['admitted']+=1
    if tape is not None:
        assert states[25]==states[29] and states[33]==states[37]
assert [report[n]['admitted'] for n in ('E1','W1')]==[98,102]
Path(__file__).with_suffix('.json').write_text(json.dumps(dict(report=report,
    coordinates='Raw[1,end), external first eye, common reset all panels. Other seven were outside the two-panel fit; previously exposed corpus.',
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,artifact,Path(__file__))}),indent=1))
print(report)
