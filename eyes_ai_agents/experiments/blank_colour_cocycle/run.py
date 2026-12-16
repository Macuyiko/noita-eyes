from collections import deque
import hashlib
import itertools
import json
from pathlib import Path
import random
import time
import codec

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WINDOWS = [('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def edges(panels,h):
    result = {}
    for name,row in panels.items():
        positions = list(range(1,84)); blank = 0; out = []
        for tile in row[h:]:
            destination = positions[tile]
            out.append([blank,destination])
            positions[tile],blank = blank,destination
        result[name] = out
    return result


def matrix(panels,h,count):
    observed = edges(panels,h)
    rows = [1]; coordinates = [{'kind':'blank_colour_origin'}]
    for a,s,e,b,t in WINDOWS[:count]:
        for k in range(e-s):
            x,y = observed[a][s+k-h]; u,v = observed[b][t+k-h]
            rows.append((1<<x)^(1<<y)^(1<<u)^(1<<v))
            coordinates.append({'cells':[[a,s+k],[b,t+k]]})
    return rows,coordinates


def analysis(rows):
    basis = {}
    for j,row in enumerate(rows):
        value = row; weights = 1<<j
        for p,(old,proof) in sorted(basis.items()):
            if value>>p&1:
                value ^= old; weights ^= proof
        if value:
            pivot = (value&-value).bit_length()-1
            basis[pivot] = value,weights
    classes = {}; proofs = []
    for token in range(84):
        value = 1<<token; weights = 0
        for p,(row,proof) in sorted(basis.items()):
            if value>>p&1:
                value ^= row; weights ^= proof
        classes.setdefault(value,[]).append(token); proofs.append(weights)
    groups = sorted(classes.values(),key=lambda g:(-len(g),g))
    chosen = groups[0][:43] if len(groups[0])>42 else []
    certificates = []
    if chosen:
        anchor = chosen[0]
        for token in chosen[1:]:
            weights = proofs[token]^proofs[anchor]
            indices = [j for j in range(len(rows)) if weights>>j&1]
            check = 0
            for j in indices:
                check ^= rows[j]
            assert check == (1<<token)^(1<<anchor)
            certificates.append({'token':token,'anchor':anchor,'row_indices':indices})
    return {'rank':len(basis),'classes':groups,'largest_class':len(groups[0]),
            'capacity':42,'chosen_tokens':chosen,'certificates':certificates,
            'status':'COLOUR_CAPACITY_CONTRADICTION' if chosen else 'UNRESOLVED'}


def head_states():
    seen = {(0,1)}; queue = deque(seen)
    while queue:
        b,s = queue.popleft()
        for d in (1,3):
            following = ((b+s*d)%84,s*codec.epsilon(d))
            if following not in seen:
                seen.add(following); queue.append(following)
    assert len(seen) == 168
    return {'reachable':len(seen),'commands':[1,3]}


def tiny():
    states = [(list(board),sign) for board in itertools.permutations([-1,0,1,2]) for sign in (-1,1)]
    words = list(itertools.product(range(1,4),repeat=2))
    cache = {}
    for j,(board,sign) in enumerate(states):
        for word in words:
            out,final,blank,last_sign = codec.encrypt(word,board,sign)
            decoded,again,again_blank,again_sign = codec.decrypt(out,board,sign)
            assert decoded == list(word) and (again,again_blank,again_sign) == (final,blank,last_sign)
            assert codec.reverse(word,final,blank,last_sign) == (board,board.index(-1),sign)
            cache[j,word] = out,final,blank,last_sign
    receipt = hashlib.sha256(); cases = 0
    for i,(first,first_sign) in enumerate(states):
        for j,(second,second_sign) in enumerate(states):
            multiplier = second_sign*first_sign
            shift = (second.index(-1)-multiplier*first.index(-1))%4
            rename = {tile:second[(multiplier*p+shift)%4] for p,tile in enumerate(first) if tile != -1}
            assert sorted(rename.values()) == [0,1,2]
            for word in words:
                a,af,ab,ads = cache[i,word]; b,bf,bb,bds = cache[j,word]
                assert [rename[x] for x in a] == b
                record = [x+1 for x in first]+[int(first_sign==1)]+[x+1 for x in second]+[int(second_sign==1)]+list(word)+a+b
                record += [x+1 for x in af]+[ab,int(ads==1)]+[x+1 for x in bf]+[bb,int(bds==1)]
                receipt.update(bytes(record)); cases += 1
    return {'states':len(states),'inverse_state_word_cases':len(cache),'covariance_cases':cases,
            'receipt_sha256':receipt.hexdigest()}


def plant(seed,corpus,h):
    rng = random.Random(seed)
    initial = [-1]+rng.sample(range(83),83)
    directions = {name:rng.choice((-1,1)) for name in corpus}
    parent = {(name,t):(name,t) for name,row in corpus.items() for t in range(h,len(row))}
    def root(x):
        while parent[x] != x:
            x = parent[x]
        return x
    for a,s,e,b,t in WINDOWS:
        for k in range(e-s):
            x,y = root((a,s+k)),root((b,t+k))
            if x != y:
                parent[max(x,y)] = min(x,y)
    assigned = {}
    for name,row in corpus.items():
        board = initial[:]; blank = 0; direction = directions[name]
        for t in range(h,3):
            target = board.index(row[t]); d = direction*(target-blank)%84
            assert d
            variable = root((name,t)); assert variable not in assigned or assigned[variable] == d
            assigned[variable] = d
            output,blank,direction = codec.step(board,blank,direction,d)
            assert output == row[t]
    required = set(assigned.values())|{1,3}
    assert len(required) <= 37
    alphabet = sorted(required|set(rng.sample(sorted(set(range(1,84))-required),37-len(required))))
    outgoing = {r:set() for r in {root(x) for x in parent}}
    incoming = {r:set() for r in outgoing}
    for name,row in corpus.items():
        for t in range(h,len(row)-1):
            a,b = root((name,t)),root((name,t+1))
            outgoing[a].add(b); incoming[b].add(a)
    def allowed(variable,d):
        for before in incoming[variable]:
            if before == variable:
                if (d+codec.epsilon(d)*d)%84 == 0:
                    return False
            elif before in assigned and (assigned[before]+codec.epsilon(assigned[before])*d)%84 == 0:
                return False
        for after in outgoing[variable]:
            if after != variable and after in assigned and (d+codec.epsilon(d)*assigned[after])%84 == 0:
                return False
        return True
    assert all(allowed(variable,d) for variable,d in assigned.items())
    for variable in sorted(outgoing):
        if variable not in assigned:
            options = [d for d in alphabet if allowed(variable,d)]
            assert options
            assigned[variable] = rng.choice(options)
    inputs = {name:[assigned[root((name,t))] for t in range(h,len(row))] for name,row in corpus.items()}
    panels = {}
    for name,word in inputs.items():
        outputs,final,blank,direction = codec.encrypt(word,initial,directions[name])
        decoded,again,ab,ads = codec.decrypt(outputs,initial,directions[name],alphabet)
        assert decoded == word and (again,ab,ads) == (final,blank,direction)
        assert codec.reverse(word,final,blank,direction) == (initial,0,directions[name])
        panels[name] = corpus[name][:h]+outputs
        assert panels[name][:3] == corpus[name][:3]
        assert all(a != b for a,b in zip(panels[name],panels[name][1:]))
    assert all(inputs[a][s-h:e-h] == inputs[b][t-h:t+e-s-h] for a,s,e,b,t in WINDOWS)
    colours = [0]+[initial.index(tile)%2 for tile in range(83)]
    vector = sum(bit<<i for i,bit in enumerate(colours))
    assert sum(colours) == 42
    M,_ = matrix(panels,h,4)
    assert all((row&vector).bit_count()%2 == 0 for row in M)
    a = analysis(M)
    assert a['status'] == 'UNRESOLVED'
    return {'seed':seed,'payload_offset':h,'initial':initial,'directions':directions,
            'alphabet':alphabet,'inputs':inputs,'panels':panels,'colours':colours,
            'largest_forced_colour_class':a['largest_class'],'key_sha256':digest([initial,directions,alphabet])}


def main():
    started = time.monotonic(); calibration = tiny(); heads = head_states()
    corpus = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,corpus.values())) == 1036
    controls = [plant(717000+2*h+j,corpus,h) for h in (0,1,2) for j in range(2)]
    (HERE/'sources.json').write_text(json.dumps(controls,indent=2)+'\n')
    old_path = ROOT/'experiments/blank_group_offsets/result.json'
    old = json.loads(old_path.read_text())
    results = []
    for h in (0,1,2):
        for count in (3,4):
            M,coordinates = matrix(corpus,h,count)
            previous = next(r for r in old['results'] if r['payload_raw_offset'] == h and r['window_count'] == count)
            old_mod2 = [sum((v%2)<<i for i,v in enumerate(row)) for row in previous['matrix']]
            assert M == old_mod2
            a = analysis(M)
            assert a['status'] == 'COLOUR_CAPACITY_CONTRADICTION'
            results.append({'payload_offset':h,'word_count':count,'rows':M,'coordinates':coordinates,
                            'analysis':a,'matches_N632_mod2_matrix':True})
    paths = [ROOT/'data/corpus.json',old_path,HERE/'PLAN.md',HERE/'run.py',HERE/'codec.py',HERE/'sources.json']
    result = {'calibration':calibration,'head_states':heads,'results':results,'seconds':time.monotonic()-started,
              'hashes':{str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'tiny':calibration,'head_states':heads,'controls':len(controls),
          'results':[[r['payload_offset'],r['word_count'],r['analysis']['rank'],r['analysis']['largest_class']] for r in results],
          'seconds':result['seconds']}))


if __name__ == '__main__':
    main()
