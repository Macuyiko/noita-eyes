"""Earliest short prefix conflict even allowing a fresh update after every read."""
from hashlib import sha256
import json
from pathlib import Path
from block_tree import prefix_tree,ROOT


def admits(rows,deck,heads):
    tree = prefix_tree(rows)
    def can(v,state):
        swapped = None
        ordinary = state[1:]+state[:1]
        for value,w in tree[v].items():
            if state.index(value) not in heads:
                return False
            if not tree[w] or can(w,ordinary):
                continue
            if swapped is None:
                s = state.copy()
                s[0],s[7] = s[7],s[0]
                swapped = s[1:]+s[:1]
            if not can(w,swapped):
                return False
        return True
    return can(0,deck)


source = ROOT/'data/corpus.json'
prior = Path(__file__).with_name('irregular_tree_physical.json')
fit = json.loads(prior.read_bytes())['nine_panel']
deck = sorted(range(83),key=fit['root'].__getitem__)
panels = {k:v[1:] for k,v in json.loads(source.read_bytes())['full'].items()}
def first_failure(rows):
    return next((t for t in range(1,17) if not admits([r[:t] for r in rows],deck,fit['heads'])),None)
out = dict(joint=first_failure(list(panels.values())),
           panels={k:first_failure([v]) for k,v in panels.items()},
           coordinates='number of reads starting raw1; null means passes through raw16',
           hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (prior,source,Path(__file__))})
def head_four(name,guard):
    states = [(deck,{})]
    for value in panels[name][:9]:
        next_states = []
        for state,tags in states:
            h = state.index(value)
            if h not in fit['heads']:
                continue
            for bit in (0,1):
                if bit!=tags.get(h,bit):
                    continue
                dest = (7-h if bit and h in (0,7) else h)-1
                if guard and dest%83 in fit['heads']:
                    continue
                s = state.copy()
                if bit:
                    s[0],s[7] = s[7],s[0]
                next_states.append((s[1:]+s[:1],tags|{h:bit}))
        states = next_states
    return dict(count=len(states),values=sorted({str(tags.get(4)) for _,tags in states}))
out['head4'] = {name:[head_four(name,g) for g in (False,True)] for name in ('E3','W3')}
Path(__file__).with_suffix('.json').write_text(json.dumps(out))
print(out['joint'],out['panels'],out['head4'])
