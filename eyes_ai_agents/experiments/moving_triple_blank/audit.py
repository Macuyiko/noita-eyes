from collections import deque
import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WINDOWS = [('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def geometry(n):
    triples = list(itertools.combinations(range(n),3)); first = tuple(range(3)); reverse = set()
    for p in triples[1:]:
        reordered = [i for i in range(n) if i in p]+[i for i in range(n) if i not in p]
        reverse.add(tuple(j for j,card in enumerate(reordered) if card < 3))
    return triples,[p for p in triples if p != first and p not in reverse],reverse


def advance(head,p):
    return [card for i,card in enumerate(head) if i in p]+[card for i,card in enumerate(head) if i not in p]


def physical(word,initial,head,triples,inputs):
    locations = {tile:triples[p] for p,tile in enumerate(initial) if tile != -1}
    head = list(head); out = []
    for command in word:
        old = tuple(sorted(head[:3])); head = advance(head,inputs[command]); target = tuple(sorted(head[:3]))
        assert target != old
        tile = next(tile for tile,p in locations.items() if p == target)
        out.append(tile); locations[tile] = old
    return out,locations,head


def decoder(outputs,initial,head,triples,inputs):
    locations = {tile:triples[p] for p,tile in enumerate(initial) if tile != -1}
    head = list(head); word = []
    for tile in outputs:
        target = set(locations[tile]); p = tuple(i for i,card in enumerate(head) if card in target)
        assert p in inputs
        word.append(inputs.index(p)); old = tuple(sorted(head[:3])); head = advance(head,p)
        assert tuple(sorted(head[:3])) == tuple(sorted(target))
        locations[tile] = old
    return word,locations,head


def reverse(word,locations,head,triples,inputs):
    locations = locations.copy(); current = list(head); n = len(head)
    for command in reversed(word):
        p = inputs[command]; previous = [None]*n
        for card,old in zip(current,list(p)+[i for i in range(n) if i not in p],strict=True):
            previous[old] = card
        old = tuple(sorted(previous[:3])); target = tuple(sorted(current[:3]))
        tile = next(tile for tile,pos in locations.items() if pos == old)
        locations[tile] = target; current = previous
    return locations,current


def small_check(expected):
    triples,inputs,forbidden = geometry(5); states = []
    for head in itertools.permutations(range(5)):
        hole = tuple(sorted(head[:3])); board = []; next_tile = 0
        for triple in triples:
            if triple == hole:
                board.append(-1)
            else:
                board.append(next_tile); next_tile += 1
        states.append((list(head),board))
    words = list(itertools.product(range(len(inputs)),repeat=2)); cache = {}
    for i,(head,board) in enumerate(states):
        for word in words:
            output,locations,last = physical(word,board,head,triples,inputs)
            decoded,again,again_head = decoder(output,board,head,triples,inputs)
            assert decoded == list(word) and again == locations and again_head == last
            inverse,first = reverse(word,locations,last,triples,inputs)
            assert first == head and inverse == {tile:triples[p] for p,tile in enumerate(board) if tile != -1}
            cache[i,word] = output
    receipt = hashlib.sha256(); count = 0
    for i,(a,board_a) in enumerate(states):
        for j,(b,board_b) in enumerate(states):
            rename = dict(zip(a,b))
            mapping = {tile:board_b[triples.index(tuple(sorted(rename[c] for c in triples[p])))]
                       for p,tile in enumerate(board_a) if tile != -1}
            for word in words:
                oa,ob = cache[i,word],cache[j,word]
                assert [mapping[tile] for tile in oa] == ob
                receipt.update(bytes([i,j,*word,*oa,*ob])); count += 1
    assert expected == {'head_states':120,'input_count':7,'inverse_cases':5880,
                        'covariance_cases':count,'receipt_sha256':receipt.hexdigest()}


def colour(rows):
    edges = {}
    for name,row in rows.items():
        board = [-1]+list(range(83)); blank = 0; result = []
        for tile in row:
            p = board.index(tile); result.append((blank,p))
            board[blank],board[p] = board[p],board[blank]; blank = p
        edges[name] = result
    M = [[1]+[0]*83]
    for a,s,e,b,t in WINDOWS:
        for k in range(e-s):
            row = [0]*84
            for p in edges[a][s+k]+edges[b][t+k]:
                row[p] ^= 1
            M.append(row)
    rank = 0; pivots = []
    for c in range(84):
        r = next((r for r in range(rank,len(M)) if M[r][c]),None)
        if r is None:
            continue
        M[r],M[rank] = M[rank],M[r]
        for other in range(len(M)):
            if other != rank and M[other][c]:
                M[other] = [a^b for a,b in zip(M[other],M[rank])]
        pivots.append(c); rank += 1
    free = [c for c in range(84) if c not in pivots]; signatures = [[] for _ in range(84)]
    for f in free:
        vector = [0]*84; vector[f] = 1
        for r,p in enumerate(pivots):
            vector[p] = M[r][f]
        for c,value in enumerate(vector):
            signatures[c].append(value)
    groups = {}
    for c,v in enumerate(signatures):
        groups.setdefault(tuple(v),[]).append(c)
    return rank,max(map(len,groups.values()))


def main():
    r = json.loads((HERE/'result.json').read_text())
    for path,digest in r['hashes'].items():
        assert sha(ROOT/path) == digest
    small_check(r['small'])
    triples,inputs,forbidden = geometry(9)
    assert len(triples)==84 and len(inputs)==80 and forbidden == {(3,4,5),(0,3,4),(0,1,3)}
    pairs = 0
    for p,q in itertools.product(inputs,repeat=2):
        after = advance(advance(list(range(9)),p),q)
        assert set(after[:3]) != {0,1,2}; pairs += 1
    assert pairs == r['no_double_pairs'] == 6400
    group = r['head_group']; generators = group['generators']
    for base,p in zip((0,2),((1,2,3),(0,1,8)),strict=True):
        expected = list(p)+[i for i in range(9) if i not in p]
        assert expected == generators[base]
        assert generators[base+1] == [expected.index(i) for i in range(9)]
    targets = []
    for proof in group['adjacent_transpositions']:
        state = list(range(9))
        for generator in proof['word']:
            state = [state[p] for p in generators[generator]]
        assert state == proof['target']; targets.append(state)
    expected = []
    for i in range(8):
        state = list(range(9)); state[i],state[i+1] = state[i+1],state[i]; expected.append(state)
    assert sorted(targets) == sorted(expected) and group['head_group_order'] == 362880
    # One allowed move P=123 has intersection2with012. Its full S9orbit
    # consists of every directed Johnson-graph edge. Two-way edges and a
    # triangle force any fixed additive increment to0; connectivity then
    # forces every additive position colouring to be constant.
    adjacency = {p:[q for q in triples if len(set(p)&set(q))==2] for p in triples}
    reached = {triples[0]}; todo = list(reached)
    while todo:
        for q in adjacency[todo.pop()]:
            if q not in reached:
                reached.add(q); todo.append(q)
    assert len(reached)==84 and all(len(v)==18 for v in adjacency.values())
    triangle = [(0,1,2),(0,1,3),(0,1,4)]
    assert all(v in adjacency[u] for u,v in itertools.permutations(triangle,2))
    orbit_edges = 0
    for x,neighbors in adjacency.items():
        for y in neighbors:
            common = sorted(set(x)&set(y)); unique_x = next(iter(set(x)-set(y))); unique_y = next(iter(set(y)-set(x)))
            image = [unique_x,*common,unique_y]+sorted(set(range(9))-set(x)-set(y))
            assert sorted(image)==list(range(9))
            assert set(image[:3])==set(x) and {image[i] for i in (1,2,3)}==set(y)
            orbit_edges += 1
    corpus = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,corpus.values()))==1036
    sources = json.loads((HERE/'sources.json').read_text()); cells = entry_pairs = 0
    for source in sources:
        board = source['initial_board']; head0 = list(range(9))
        assert board[0]==-1 and sorted(board)==list(range(-1,83))
        for name,word in source['inputs'].items():
            out,locations,last = physical(word,board,head0,triples,inputs)
            assert out==source['panels'][name] and len(out)==len(corpus[name])
            assert out[:3]==corpus[name][:3] and all(a!=b for a,b in zip(out,out[1:]))
            decoded,again,again_head = decoder(out,board,head0,triples,inputs)
            assert decoded==word and again==locations and again_head==last
            inverse,first = reverse(word,locations,last,triples,inputs)
            assert first==head0 and inverse=={tile:triples[p] for p,tile in enumerate(board) if tile!=-1}
            cells += len(out)
        graph = {tile:set() for tile in range(83)}
        for a,s,e,b,t in WINDOWS:
            assert source['inputs'][a][s:e] == source['inputs'][b][t:t+e-s]
            _,la,ha = physical(source['inputs'][a][:s],board,head0,triples,inputs)
            _,lb,hb = physical(source['inputs'][b][:t],board,head0,triples,inputs)
            rename = dict(zip(ha,hb)); inverse_b = {p:tile for tile,p in lb.items()}
            mapping = {tile:inverse_b[tuple(sorted(rename[c] for c in p))] for tile,p in la.items()}
            assert sorted(mapping.values())==list(range(83))
            assert [mapping[c] for c in source['panels'][a][s:e]]==source['panels'][b][t:t+e-s]
            for x,y in zip(source['panels'][a][s:e],source['panels'][b][t:t+e-s]):
                graph[x].add(y); graph[y].add(x)
            entry_pairs += 1
        remaining = set(graph); sizes = []
        while remaining:
            seen = {min(remaining)}; queue = deque(seen)
            while queue:
                for tile in graph[queue.popleft()]-seen:
                    seen.add(tile); queue.append(tile)
            sizes.append(len(seen)); remaining -= seen
        assert max(sizes)==source['largest_isomorph_component']
        rank,largest = colour(source['panels'])
        assert (rank,largest)==(source['colour_diagnostic']['rank'],source['colour_diagnostic']['largest_class'])
        assert largest>42
        assert len({c for row in source['panels'].values() for c in row})==source['observed_alphabet']==83
    out = {'status':'PASS','full_source_cells':cells,'full_entry_frame_pairs':entry_pairs,
           'no_double_input_pairs':pairs,'head_group_adjacent_transpositions':8,
           'johnson_orbit_directed_edges':orbit_edges,'johnson_vertices':len(reached),
           'result_sha256':sha(HERE/'result.json'),'auditor_sha256':sha(Path(__file__))}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))


if __name__=='__main__':
    main()
