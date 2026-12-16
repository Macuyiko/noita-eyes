import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WINDOWS = [('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def canonical(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def decode(rows,key):
    inverse = {x:i for i,x in enumerate(key['chart'])}
    result = {}
    for name,row in rows.items():
        state = [list(pair) for pair in key['initials'][name]]
        word = []
        for raw in row[1:]:
            code = inverse[raw]
            if code >= 81:
                word.append(code-3); continue
            card,face = divmod(code,3)
            slot = next(p for p,(c,o) in enumerate(state) if c == card)
            assert slot > 0
            word.append(3*(slot-1)+(face-state[slot][1])%3)
            selected = [card,(state[slot][1]+1)%3]
            state[slot],state[0] = state[0],selected
        result[name] = word
    return result


def main():
    preflight_path = ROOT/'experiments/physical_construction/construction_preflight.json'
    source_path = ROOT/'experiments/physical_construction/sources.json'
    fit_path = ROOT/'experiments/rank_recurrence/result.json'
    original = json.loads(preflight_path.read_text())[2]
    source = json.loads(source_path.read_text())[0]
    assert original['name'] == 'N709_source0_fit'
    old = original['key']; rows = source['panels']
    assert canonical(old) == original['key_sha256']
    old_inputs = decode(rows,old)
    assert old_inputs == original['selectors']
    changed = json.loads(json.dumps(old))
    changed['initials']['E2'][1],changed['initials']['E2'][2] = changed['initials']['E2'][2],changed['initials']['E2'][1]
    new_inputs = decode(rows,changed)
    def rename(s):
        return s+3 if s < 3 else s-3 if s < 6 else s
    assert new_inputs['E2'] == [rename(s) for s in old_inputs['E2']]
    assert all(new_inputs[name] == word for name,word in old_inputs.items() if name != 'E2')
    for a,s,e,b,t in WINDOWS:
        assert new_inputs[a][s-1:e-1] == new_inputs[b][t-1:t+e-s-1]
    obstruction = None
    for p,x in enumerate(old_inputs['E2'],1):
        if x >= 6:
            continue
        for name,word in old_inputs.items():
            if name != 'E2' and x in word:
                q = word.index(x)+1
                obstruction = {'coordinates':[['E2',p],[name,q]],'old_selectors':[x,x],
                               'new_selectors':[new_inputs['E2'][p-1],new_inputs[name][q-1]]}
                break
        if obstruction:
            break
    # Structural count of frame orbits under only one common position rename.
    names = set(rows); components = []
    while names:
        part = {min(names)}
        while True:
            extended = part|{v for a,s,e,b,t in WINDOWS for u,v in ((a,b),(b,a)) if u in part}
            if extended == part:
                break
            part = extended
        components.append(sorted(part)); names -= part
    assert len(components) == 6
    paths = [preflight_path,source_path,fit_path,HERE/'PLAN.md',HERE/'run.py']
    result = {'status':'NON_GLOBAL_RENAMING_DEMONSTRATED' if obstruction else 'NO_OBSERVED_OBSTRUCTION',
              'components':components,'old_key':old,'new_key':changed,
              'old_key_sha256':canonical(old),'new_key_sha256':canonical(changed),
              'old_selectors':old_inputs,'new_selectors':new_inputs,'obstruction':obstruction,
              'body_cells':sum(map(len,new_inputs.values())),
              'position_frame_classes_mod_common_frame':str(math.factorial(26)**5),
              'frame_classes_log2':5*math.log2(math.factorial(26)),
              'hashes':{str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','components','obstruction','frame_classes_log2','body_cells')}))


if __name__ == '__main__':
    main()
