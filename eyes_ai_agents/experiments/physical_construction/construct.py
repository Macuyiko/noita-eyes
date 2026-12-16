import hashlib
import json
from pathlib import Path
import codec
import face_history

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WINDOWS = face_history.WINDOWS


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def construct(panels,blocks,actions):
    face = face_history.face_case(panels,blocks,actions)
    if face['status'] != 'FACE_COMPATIBLE':
        return {'status':'FACE_HISTORY_REJECTED','face':face}
    n = len(blocks)-1
    oriented = [sorted(block) if not sign else [min(block),sorted(block)[2],sorted(block)[1]]
                for block,sign in zip(blocks[:-1],face['signs'],strict=True)]
    chart = [x for block in oriented for x in block]+sorted(blocks[-1])
    inverse = {x:i for i,x in enumerate(chart)}
    codes = {name:[inverse[x] for x in row[1:]] for name,row in panels.items()}
    def pivot(name):
        first = next(c//3 for c in codes[name] if c < 3*n)
        return next(c for c in range(n) if c != first)
    def arbitrary(name,phases=None):
        phases = [0]*n if phases is None else phases
        h = pivot(name)
        return [(c,phases[c]) for c in [h]+[c for c in range(n) if c != h]]
    initials = {name:arbitrary(name) for name in panels}
    initials['E2'] = arbitrary('E2',face['initial_body_phases'])
    relative = []
    for m,q in zip(face['raw_maps'],actions,strict=True):
        p = list(range(3*n+2))
        for b,block in enumerate(oriented):
            target = oriented[q[b]]
            shifts = {(target.index(y)-block.index(x))%3 for x,y in m.items() if x in block}
            assert len(shifts) <= 1
            shift = next(iter(shifts),0)
            for f,x in enumerate(block):
                p[inverse[x]] = inverse[target[(f+shift)%3]]
        assert sorted(p) == list(range(3*n+2))
        assert all(p[inverse[x]] == inverse[y] for x,y in m.items())
        relative.append(p)
    def before(name,start):
        return codec.decrypt(codes[name][:start-1],initials[name])[1]
    def pull_prefix(name,start,desired):
        prefix = codes[name][:start-1]
        h = pivot(name); heads = []
        for code in prefix:
            heads.append(h)
            if code < 3*n:
                h = code//3
        assert desired[0][0] == h
        state = desired[:]
        for code,old_head in reversed(list(zip(prefix,heads,strict=True))):
            if code >= 3*n:
                continue
            assert state[0][0] == code//3
            slot = next(j for j,(c,o) in enumerate(state) if c == old_head)
            assert slot > 0
            selected,phase = state[0]
            state[0],state[slot] = state[slot],(selected,(phase-1)%3)
        assert state[0][0] == pivot(name)
        assert codec.decrypt(prefix,state)[1] == desired
        return state
    # The cross-panel relation graph is a forest. Its parents are roots E1/E4.
    for j,(a,start,end,b,offset) in enumerate(WINDOWS):
        if a == b:
            continue
        entry = before(a,start)
        desired = [divmod(relative[j][3*c+o],3) for c,o in entry]
        initials[b] = pull_prefix(b,offset,desired)
    selectors = {}; finals = {}
    for name,outputs in codes.items():
        word,state = codec.decrypt(outputs,initials[name])
        replay,again = codec.encrypt(word,initials[name])
        assert replay == outputs and state == again
        selectors[name],finals[name] = word,state
    checks = []
    for a,s,e,b,t in WINDOWS:
        left = selectors[a][s-1:e-1]
        right = selectors[b][t-1:t+e-s-1]
        if left != right:
            return {'status':'PHYSICAL_WORD_CONFLICT','window':[a,s,e,b,t],
                    'first_mismatch':next(k for k,(x,y) in enumerate(zip(left,right)) if x != y),'face':face}
        checks.append([a,s,e,b,t])
    key = {'chart':chart,'initials':initials}
    return {'status':'PHYSICAL_BODY_COMPATIBLE','key':key,'key_sha256':digest(key),
            'selectors':selectors,'finals':finals,'body_cells':sum(map(len,selectors.values())),
            'equal_word_checks':checks,'face':face}


def main():
    result = json.loads((HERE/'result.json').read_text())
    sources = json.loads((HERE/'sources.json').read_text())
    panels = json.loads((ROOT/'data/corpus.json').read_text())['full']
    constructed = []
    for record in result['phases']:
        phase = record['phase']; name = record['name']
        if phase['status'] != 'COMPATIBLE':
            constructed.append({'name':name,'status':'NO_CONSTRUCTION_FOUND','native_status':phase['status']})
            continue
        rows = panels if name == 'actual' else sources[int(name[-1])]['panels']
        f = phase['trace'][-1]['fit']
        constructed.append({'name':name,'frozen_candidate_sha256':f['witness_sha256'],
                            **construct(rows,f['blocks'],f['block_actions'])})
    receipt = {'cases':constructed,'search_result_sha256':hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
               'constructor_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               'face_helper_sha256':hashlib.sha256((HERE/'face_history.py').read_bytes()).hexdigest()}
    (HERE/'constructions.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps([{'name':c['name'],'status':c['status'],'body_cells':c.get('body_cells')} for c in constructed]))


if __name__ == '__main__':
    main()
