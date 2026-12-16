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


def generic(word,initial,head,positions,inputs,k):
    board = list(initial); head = list(head); outputs = []
    for command in word:
        before = positions.index(tuple(sorted(head[:k])))
        p = inputs[command]
        head = codec.extract(head,p)
        after = positions.index(tuple(sorted(head[:k])))
        assert board[after] != -1
        outputs.append(board[after]); board[before],board[after] = board[after],board[before]
    return outputs,board,head


def small():
    positions,inputs,forbidden = codec.geometry(5,3)
    states = []
    for head in itertools.permutations(range(5)):
        hole = positions.index(tuple(sorted(head[:3])))
        board = [None]*10; board[hole] = -1
        for p,tile in zip([p for p in range(10) if p != hole],range(9),strict=True):
            board[p] = tile
        states.append((list(head),board))
    words = list(itertools.product(range(len(inputs)),repeat=2)); cache = {}
    for i,(head,board) in enumerate(states):
        for word in words:
            result = generic(word,board,head,positions,inputs,3)
            output,final,last = result
            # Generic inverse of each known stable-extraction permutation.
            undo = final[:]; current = last[:]
            for command in reversed(word):
                order = list(inputs[command])+[j for j in range(5) if j not in inputs[command]]
                previous = [None]*5
                for new,old in enumerate(order):
                    previous[old] = current[new]
                a = positions.index(tuple(sorted(current[:3]))); b = positions.index(tuple(sorted(previous[:3])))
                undo[a],undo[b] = undo[b],undo[a]; current = previous
            assert undo == board and current == head
            cache[i,word] = output
    digest = hashlib.sha256(); cases = 0
    for i,(a,board_a) in enumerate(states):
        for j,(b,board_b) in enumerate(states):
            rename = {a[p]:b[p] for p in range(5)}
            tile_map = {tile:board_b[positions.index(tuple(sorted(rename[c] for c in positions[p])))]
                        for p,tile in enumerate(board_a) if tile != -1}
            for word in words:
                first,second = cache[i,word],cache[j,word]
                assert [tile_map[x] for x in first] == second
                digest.update(bytes([i,j,*word,*first,*second])); cases += 1
    return {'head_states':len(states),'input_count':len(inputs),'inverse_cases':len(cache),
            'covariance_cases':cases,'receipt_sha256':digest.hexdigest()}


def head_group():
    permutations = []
    for p in ((1,2,3),(0,1,8)):
        assert p in codec.INPUTS
        order = tuple(p)+tuple(i for i in range(9) if i not in p)
        inverse = tuple(order.index(i) for i in range(9))
        permutations.extend([order,inverse])
    identity = tuple(range(9)); wanted = set()
    for i in range(8):
        p = list(identity); p[i],p[i+1] = p[i+1],p[i]; wanted.add(tuple(p))
    parents = {identity:None}; queue = deque([identity]); found = {}
    while queue and len(found)<8:
        current = queue.popleft()
        if current in wanted:
            word = []; previous = current
            while parents[previous] is not None:
                previous,g = parents[previous]; word.append(g)
            found[current.index(next(i for i in range(9) if current[i] != i))] = list(reversed(word))
        for g,p in enumerate(permutations):
            after = tuple(current[p[i]] for i in range(9))
            if after not in parents:
                parents[after] = current,g; queue.append(after)
    assert len(found) == 8
    certs = []
    for target in sorted(wanted):
        previous = target; word = []
        while parents[previous] is not None:
            previous,g = parents[previous]; word.append(g)
        certs.append({'target':list(target),'word':list(reversed(word))})
    return {'generators':[list(p) for p in permutations],'adjacent_transpositions':certs,
            'visited':len(parents),'head_group_order':362880}


def no_doubles():
    assert len(codec.POSITIONS)==84 and len(codec.INPUTS)==80
    assert codec.FORBIDDEN == {(3,4,5),(0,3,4),(0,1,3)}
    for first,second in itertools.product(range(80),repeat=2):
        out,_,_ = codec.encrypt([first,second],[-1]+list(range(83)))
        assert out[0] != out[1]
    return 6400


def component(rows):
    graph = {x:set() for x in range(83)}
    for a,s,e,b,t in WINDOWS:
        pairs = list(zip(rows[a][s:e],rows[b][t:t+e-s])); m = dict(pairs)
        assert all(m[x] == y for x,y in pairs) and len(set(m.values())) == len(m)
        for x,y in pairs:
            graph[x].add(y); graph[y].add(x)
    remaining = set(graph); sizes = []
    while remaining:
        seen = {min(remaining)}; todo = list(seen)
        while todo:
            x = todo.pop()
            for y in graph[x]-seen:
                seen.add(y); todo.append(y)
        sizes.append(len(seen)); remaining -= seen
    return max(sizes)


def colour_diagnostic(rows):
    all_edges = {}
    for name,row in rows.items():
        locations = list(range(1,84)); blank = 0; observed = []
        for c in row:
            target = locations[c]; observed.append((blank,target))
            locations[c],blank = blank,target
        all_edges[name] = observed
    matrix = [1]
    for a,s,e,b,t in WINDOWS:
        for k in range(e-s):
            x,y = all_edges[a][s+k]; u,v = all_edges[b][t+k]
            matrix.append((1<<x)^(1<<y)^(1<<u)^(1<<v))
    basis = {}
    for value in matrix:
        for pivot,row in sorted(basis.items()):
            if value>>pivot&1:
                value ^= row
        if value:
            basis[(value&-value).bit_length()-1] = value
    signatures = {}
    for token in range(84):
        value = 1<<token
        for pivot,row in sorted(basis.items()):
            if value>>pivot&1:
                value ^= row
        signatures.setdefault(value,[]).append(token)
    return {'rank':len(basis),'largest_class':max(map(len,signatures.values())),
            'warning':'COLOUR_COCYCLE_PREMISE_NOT_VALID_FOR_THIS_CIPHER'}


def plant(seed,corpus):
    rng = random.Random(seed); first = tuple(range(3)); head0 = list(range(9))
    header_positions = rng.sample(codec.INPUTS,9)
    heads = [codec.extract(head0,p) for p in header_positions]
    def exclusions(states):
        return {tuple(sorted(head[i] for i in p)) for head in states for p in codec.FORBIDDEN}
    used = set(header_positions)|{first}
    choices = sorted(set(codec.POSITIONS)-used-exclusions(heads))
    sixty_six = rng.choice(choices); used.add(sixty_six)
    after_first = [codec.extract(head,tuple(sorted(head.index(c) for c in sixty_six))) for head in heads]
    five = rng.choice(sorted(set(codec.POSITIONS)-used-exclusions(after_first)))
    board = [None]*84; board[0] = -1
    for p,(name,row) in zip(header_positions,corpus.items(),strict=True):
        board[codec.INDEX[p]] = row[0]
    board[codec.INDEX[sixty_six]],board[codec.INDEX[five]] = 66,5
    rest = rng.sample(sorted(set(range(83))-{x for x in board if x is not None and x != -1}),72)
    for p,tile in zip([p for p,x in enumerate(board) if x is None],rest,strict=True):
        board[p] = tile
    parent = {(name,t):(name,t) for name,row in corpus.items() for t in range(len(row))}
    def root(x):
        while parent[x] != x:
            x = parent[x]
        return x
    for a,s,e,b,t in WINDOWS:
        for k in range(e-s):
            x,y = root((a,s+k)),root((b,t+k))
            if x != y:
                parent[max(x,y)] = min(x,y)
    values = {r:rng.randrange(80) for r in sorted({root(x) for x in parent})}
    inputs = {name:[values[root((name,t))] for t in range(len(row))] for name,row in corpus.items()}
    for j,(name,word) in enumerate(inputs.items()):
        word[0] = codec.INPUTS.index(header_positions[j])
        word[1] = codec.INPUTS.index(tuple(sorted(heads[j].index(c) for c in sixty_six)))
        word[2] = codec.INPUTS.index(tuple(sorted(after_first[j].index(c) for c in five)))
    rows = {}
    for name,word in inputs.items():
        output,final,last_head = codec.encrypt(word,board)
        decoded,again,again_head = codec.decrypt(output,board)
        assert decoded == word and (again,again_head)==(final,last_head)
        assert codec.reverse(word,final,last_head) == (board,head0)
        assert output[:3] == corpus[name][:3]
        assert all(x != y for x,y in zip(output,output[1:]))
        rows[name] = output
    assert all(inputs[a][s:e] == inputs[b][t:t+e-s] for a,s,e,b,t in WINDOWS)
    return {'seed':seed,'initial_board':board,'inputs':inputs,'panels':rows,
            'largest_isomorph_component':component(rows),'colour_diagnostic':colour_diagnostic(rows),
            'observed_alphabet':len({x for row in rows.values() for x in row})}


def main():
    started = time.monotonic(); calibration = small(); pairs = no_doubles(); group = head_group()
    corpus = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,corpus.values())) == 1036
    sources = [plant(seed,corpus) for seed in (718000,718001)]
    (HERE/'sources.json').write_text(json.dumps(sources,indent=2)+'\n')
    paths = [ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'codec.py',HERE/'run.py',HERE/'sources.json']
    result = {'small':calibration,'no_double_pairs':pairs,'head_group':group,
              'controls':[{'seed':s['seed'],'component':s['largest_isomorph_component'],'colour':s['colour_diagnostic'],
                           'alphabet':s['observed_alphabet']} for s in sources],
              'seconds':time.monotonic()-started,
              'hashes':{str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'small':calibration,'no_double_pairs':pairs,'group_visited':group['visited'],
                      'controls':result['controls'],'seconds':result['seconds']}))


if __name__ == '__main__':
    main()
