import hashlib
import itertools
import json
from pathlib import Path
import random
import time
import codec
import master

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WINDOWS = [('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]
TRIPLES = list(itertools.combinations(range(9),3))
MASKS = [sum(1<<c for c in p) for p in TRIPLES]
INPUT_INDEX = {p:i for i,p in enumerate(codec.INPUTS)}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def token_maps(panels):
    edges = {}
    for name,row in panels.items():
        location = list(range(1,84)); blank = 0; observed = []
        for c in row:
            target = location[c]; observed.append([blank,target])
            location[c],blank = blank,target
        edges[name] = observed
    maps = []
    for a,s,e,b,t in WINDOWS:
        pairs = [pair for k in range(e-s) for pair in zip(edges[a][s+k],edges[b][t+k])]
        m = dict(pairs)
        assert all(m[x]==y for x,y in pairs) and len(set(m.values()))==len(m)
        maps.append(m)
    return maps,edges


def decode(masks,panels,head0):
    words = {}
    for name,row in panels.items():
        locations = masks[1:]; head = list(head0); word = []
        for t,c in enumerate(row):
            target = locations[c]
            p = tuple(i for i,card in enumerate(head) if target>>card&1)
            if p not in INPUT_INDEX:
                return None,{'kind':'EXCLUDED_INPUT','panel':name,'position':t,'input_positions':list(p)}
            word.append(INPUT_INDEX[p]); old = sum(1<<card for card in head[:3])
            head = [head[i] for i in list(p)+[i for i in range(9) if i not in p]]
            locations[c] = old
        words[name] = word
    for j,(a,s,e,b,t) in enumerate(WINDOWS):
        left,right = words[a][s:e],words[b][t:t+e-s]
        if left != right:
            k = next(k for k,(x,y) in enumerate(zip(left,right)) if x != y)
            return None,{'kind':'WORD_MISMATCH','window':j,'offset':k}
    return words,None


def physical_frames(masks,panels,deadline):
    records = []
    for front in itertools.permutations(range(3)):
        for tail in itertools.permutations(range(3,9)):
            if time.monotonic() >= deadline:
                return {'status':'UNKNOWN_VALIDATION_BUDGET','frames':records}
            head = list(front+tail); word,error = decode(masks,panels,head)
            if error is not None:
                records.append(error); continue
            rename = {card:head.index(card) for card in range(9)}
            normalized = [sum(1<<rename[c] for c in range(9) if mask>>c&1) for mask in masks]
            board = [-1]*84
            for tile,mask in enumerate(normalized[1:]):
                board[MASKS.index(mask)] = tile
            for name,row in panels.items():
                decoded,final,last = codec.decrypt(row,board)
                assert decoded == word[name] and codec.encrypt(decoded,board)==(row,final,last)
            key = {'initial_board':board,'initial_head':list(range(9))}
            return {'status':'PHYSICAL_KEY_FOUND','frames':records,'successful_frame':head,
                    'key':key,'key_sha256':hashlib.sha256(json.dumps(key,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
                    'inputs':word}
    assert len(records)==4320
    return {'status':'ALL_FRAMES_REJECTED','frames':records}


def phase(name,panels,maps,budget=180):
    started = time.monotonic(); blocked = []; trace = []; status = 'UNKNOWN_CHART_CAP'
    for iteration in range(8):
        remaining = budget-(time.monotonic()-started)
        if remaining <= .01:
            status = 'UNKNOWN_BUDGET'; break
        fit = master.fit(maps,9,f'{name}_{iteration:02}',remaining,blocked)
        record = {'fit':fit}; trace.append(record)
        if fit['status'] not in ('OPTIMAL','FEASIBLE'):
            status = 'NATIVE_INFEASIBLE' if fit['status']=='INFEASIBLE' else 'UNKNOWN_NATIVE'
            break
        validation = physical_frames(fit['masks'],panels,started+budget)
        record['validation'] = validation
        print(name,'chart',iteration,validation['status'],'frames',len(validation['frames']),flush=True)
        if validation['status']=='PHYSICAL_KEY_FOUND':
            status = 'PHYSICAL_KEY_FOUND'; break
        if validation['status']=='UNKNOWN_VALIDATION_BUDGET':
            status = 'UNKNOWN_VALIDATION_BUDGET'; break
        blocked.append(fit['masks'])
    result = {'status':status,'seconds':time.monotonic()-started,'budget':budget,'trace':trace,'blocked_charts':blocked}
    (HERE/f'{name}.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


def signature(p):
    unseen = set(range(len(p))); lengths = []; marked = None
    while unseen:
        current = min(unseen); cycle = []
        while current not in cycle:
            cycle.append(current); current = p[current]
        assert current == cycle[0]
        unseen -= set(cycle); lengths.append(len(cycle))
        if 0 in cycle:
            marked = len(cycle)
    return sorted(lengths),marked


def tiny():
    triples = list(itertools.combinations(range(5),3)); nmask = [sum(1<<c for c in p) for p in triples]
    admissible = set()
    for p in itertools.permutations(range(5)):
        action = [triples.index(tuple(sorted(p[c] for c in t))) for t in triples]
        admissible.add(json.dumps(signature(action)))
    rng = random.Random(721); cases = []
    for j in range(8):
        chart = [0]+rng.sample(range(1,10),9)
        p = rng.sample(range(5),5)
        action = [triples.index(tuple(sorted(p[c] for c in t))) for t in triples]
        mapping = {i:chart.index(action[chart[i]]) for i in range(10)}
        for negative in (False,True):
            m = {i:(i+1)%10 for i in range(10)} if negative else mapping
            expected = json.dumps(signature([m[i] for i in range(10)])) in admissible
            assert expected != negative
            fit = master.fit([m],5,f'tiny_{len(cases)}',10,workers=1)
            assert fit['status']==('OPTIMAL' if expected else 'INFEASIBLE')
            cases.append({'mapping':m,'expected':expected,'fit':fit})
    return cases


def main():
    started = time.monotonic(); print('canonical tables',master.gauge.save(),flush=True)
    table_audit=json.loads((HERE/'table_audit.json').read_text())
    assert table_audit['status']=='PASS' and table_audit['table_sha256']==sha(HERE/'canonical_tables.json')
    small = tiny()
    (HERE/'tiny.json').write_text(json.dumps(small,indent=2)+'\n')
    cycle_bindings=[]
    for j,part in enumerate(master.cycle.partitions(9)):
        permutation=master.cycle.permutation(part)
        mapping={i:TRIPLES.index(tuple(sorted(permutation[c] for c in t))) for i,t in enumerate(TRIPLES)}
        canonical,_=master.gauge.canonicalize(MASKS,permutation)
        fit=master.fit([mapping],9,f'cycle_bind_{j:02}',15,fixed=canonical)
        assert fit['status']=='OPTIMAL' and list(part) in fit['allowed_card_cycle_types'][0]
        assert master.cycle.cycle_type(fit['actions'][0])==part
        cycle_bindings.append({'partition':part,'mapping':mapping,'fit':fit})
    (HERE/'cycle_bindings.json').write_text(json.dumps(cycle_bindings,indent=2)+'\n')
    corpus = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,corpus.values()))==1036
    old = ROOT/'experiments/moving_triple_blank/sources.json'; sources = json.loads(old.read_text())
    (HERE/'sources.json').write_text(json.dumps(sources,indent=2)+'\n')
    bindings = []
    for j,s in enumerate(sources):
        true_masks = [MASKS[0]]+[MASKS[s['initial_board'].index(tile)] for tile in range(83)]
        true_action=master.cycle.true_actions(s)[-1]
        canonical,rename = master.gauge.canonicalize(true_masks,true_action)
        maps,edges = token_maps(s['panels'])
        fit = master.fit(maps,9,f'truth_bind_{j}',15,fixed=canonical)
        assert fit['status']=='OPTIMAL'
        validation = physical_frames(canonical,s['panels'],time.monotonic()+30)
        assert validation['status']=='PHYSICAL_KEY_FOUND'
        bindings.append({'maps':maps,'fit':fit,'validation':validation,'oracle_rename':rename,'oracle_action':true_action})
    paths = [ROOT/'data/corpus.json',old,HERE/'PLAN.md',HERE/'master.py',HERE/'run.py',HERE/'codec.py',HERE/'cycle.py',HERE/'gauge.py',HERE/'canonical_tables.json',HERE/'table_audit.py',HERE/'table_audit.json',HERE/'cycle_bindings.json',HERE/'tiny.json',HERE/'sources.json']
    hashes = {str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths}; phases = []
    for name,panels in [('actual',corpus)]+[(f'source_{j}',s['panels']) for j,s in enumerate(sources)]:
        maps,edges = token_maps(panels); result = phase(name,panels,maps)
        phases.append({'name':name,'maps':maps,'transport_edges':edges,'phase':result})
        assert all(sha(ROOT/path)==digest for path,digest in hashes.items())
        receipt = {'binding':bindings,'phases':phases,'complete':len(phases)==3,'seconds':time.monotonic()-started,'hashes':hashes}
        (HERE/'result.json').write_text(json.dumps(receipt,indent=2)+'\n')


if __name__=='__main__':
    main()
