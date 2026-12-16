"""Independent raw-coordinate checks on the joint 60-slot clock census."""
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
result = json.loads((HERE/'joint_clock_60.json').read_bytes())
raw = (HERE.parent/'data/corpus.json').read_bytes()
assert sha256(raw).hexdigest().upper() == result['corpus_sha256']
corpus = json.loads(raw)['full']
size = 83


def rotation_key(points):
    # Cyclic spacings are a complete rotation invariant. Canonicalize by
    # the longest gap first; equality still compares every gap.
    ordered = sorted(points)
    gaps = tuple((b-a)%size for a,b in zip(ordered,ordered[1:]+ordered[:1]))
    peak = max(gaps)
    return max(gaps[i:]+gaps[:i] for i,v in enumerate(gaps) if v==peak)


shapes = set()
for stride in range(1,size):
    inverse = pow(stride,-1,size)
    # Enumerate BLOCKED intervals, including a single 23-point gap.
    for small_gap in range(12):
        for split in (range(1,60) if small_gap else [0]):
            blocked = list(range(small_gap))+list(range(small_gap+split,23+split))
            shapes.add(rotation_key([p*inverse%size for p in blocked]))
assert len(shapes)==result['normalized_layouts']==26527

plant = result['calibration']
assert sorted(plant['Deck']) == list(range(size))
assert plant['Status']=='SAT'
assert result['remaining']==[]
assert sum(row['Count'] for row in result['verdicts'])==len(shapes)
# Directly evaluate the candidate in physical coordinates. For three
# additional panels the absolute phase of E3 can be fixed to zero.
panels = result['panel_order'][:4]


def options(row,phase):
    slots = [set(range(size)) for _ in range(size)]
    for t,x in enumerate(row):
        if t:
            slots[x].intersection_update((p+7*t+phase)%size for p in range(60))
    return slots


domains = [[options(corpus[name],p) for p in (range(size) if i else [0])]
           for i,name in enumerate(panels)]
nodes = [domains[0][0]]
widths = [len(nodes)]
for next_panel in domains[1:]:
    surviving = []
    for old in nodes:
        for candidate in next_panel:
            joint = [a & b for a,b in zip(old,candidate)]
            if all(joint):
                surviving.append(joint)
    nodes = surviving
    widths.append(len(nodes))
assert widths[-1]==0
assert result['candidate'][0]['States']==1+sum(widths)
print('Independent normalized shapes:',len(shapes),'four-panel phase frontiers:',widths)
