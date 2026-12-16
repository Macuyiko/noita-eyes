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


def epsilon(d):
    return 1-2*((d//2)%2)


def physical(word,board,direction):
    n = len(board); original = list(board)
    positions = {tile:p for p,tile in enumerate(board) if tile != -1}
    blank = board.index(-1); outputs = []
    for d in word:
        target = (blank+direction*d)%n
        tile = next(tile for tile,p in positions.items() if p == target)
        outputs.append(tile)
        assert (target-blank)%2 == d%2
        positions[tile],blank = blank,target
        direction *= epsilon(d)
    final = [-1]*n
    for tile,p in positions.items():
        final[p] = tile
    return outputs,final,blank,direction


def inverse_check(word,initial,sign,outputs,final,blank,last_sign,alphabet=None):
    positions = {tile:p for p,tile in enumerate(initial) if tile != -1}
    head = initial.index(-1); direction = sign; decoded = []
    for tile in outputs:
        target = positions[tile]
        d = direction*(target-head)%len(initial)
        assert d and (alphabet is None or d in alphabet)
        decoded.append(d)
        positions[tile],head = head,target
        direction *= epsilon(d)
    assert decoded == list(word) and (head,direction) == (blank,last_sign)
    assert all(final[p] == tile for tile,p in positions.items())
    for d in reversed(word):
        direction *= epsilon(d)
        old_head = (head-direction*d)%len(initial)
        tile = next(tile for tile,p in positions.items() if p == old_head)
        positions[tile],head = head,old_head
    assert head == initial.index(-1) and direction == sign
    assert all(original == -1 or positions[original] == p for p,original in enumerate(initial))


def tiny_audit(expected):
    states = [(list(board),sign) for board in itertools.permutations([-1,0,1,2]) for sign in (-1,1)]
    words = list(itertools.product(range(1,4),repeat=2)); cache = {}
    for i,(board,sign) in enumerate(states):
        for word in words:
            result = physical(word,board,sign)
            inverse_check(word,board,sign,*result)
            cache[i,word] = result
    receipt = hashlib.sha256(); cases = 0
    for i,(a,sa) in enumerate(states):
        for j,(b,sb) in enumerate(states):
            ratio = sa*sb; shift = (b.index(-1)-ratio*a.index(-1))%4
            mapping = {tile:b[(ratio*p+shift)%4] for p,tile in enumerate(a) if tile != -1}
            for word in words:
                oa,fa,ba,da = cache[i,word]; ob,fb,bb,db = cache[j,word]
                assert [mapping[tile] for tile in oa] == ob
                data = [x+1 for x in a]+[int(sa==1)]+[x+1 for x in b]+[int(sb==1)]+list(word)+oa+ob
                data += [x+1 for x in fa]+[ba,int(da==1)]+[x+1 for x in fb]+[bb,int(db==1)]
                receipt.update(bytes(data)); cases += 1
    assert expected == {'states':48,'inverse_state_word_cases':len(cache),'covariance_cases':cases,'receipt_sha256':receipt.hexdigest()}


def matrix(rows,h,count):
    trajectories = {}
    for name,row in rows.items():
        # Literal swapping of initial-slot tokens rather than producer's
        # tile->token dictionary update.
        slot_tokens = list(range(84)); tile_at_slot = [-1]+list(range(83))
        location = {tile:p for p,tile in enumerate(tile_at_slot)}; head = 0; out = []
        for tile in row[h:]:
            target = location[tile]
            out.append((slot_tokens[head],slot_tokens[target]))
            tile_at_slot[head],tile_at_slot[target] = tile_at_slot[target],tile_at_slot[head]
            location[tile],location[-1] = head,target; head = target
        trajectories[name] = out
    M = [1]; coordinates = [{'kind':'blank_colour_origin'}]
    for a,s,e,b,t in WINDOWS[:count]:
        for k in range(e-s):
            points = trajectories[a][s+k-h]+trajectories[b][t+k-h]
            bits = [0]*84
            for p in points:
                bits[p] ^= 1
            M.append(sum(bit<<p for p,bit in enumerate(bits)))
            coordinates.append({'cells':[[a,s+k],[b,t+k]]})
    return M,coordinates


def nullspace_groups(M):
    rows = [[(row>>j)&1 for j in range(84)] for row in M]; pivot = 0; pivots = []
    for c in range(84):
        found = next((r for r in range(pivot,len(rows)) if rows[r][c]),None)
        if found is None:
            continue
        rows[pivot],rows[found] = rows[found],rows[pivot]
        for r in range(len(rows)):
            if r != pivot and rows[r][c]:
                rows[r] = [x^y for x,y in zip(rows[r],rows[pivot])]
        pivots.append(c); pivot += 1
    free = [c for c in range(84) if c not in pivots]
    vectors = []
    for f in free:
        v = [0]*84; v[f] = 1
        for r,c in enumerate(pivots):
            v[c] = rows[r][f]
        assert all(sum(v[j] for j in range(84) if row>>j&1)%2 == 0 for row in M)
        vectors.append(v)
    groups = {}
    for j in range(84):
        groups.setdefault(tuple(v[j] for v in vectors),[]).append(j)
    return len(pivots),sorted(groups.values(),key=lambda g:(-len(g),g))


def main():
    result = json.loads((HERE/'result.json').read_text())
    for path,h in result['hashes'].items():
        assert sha(ROOT/path) == h
    tiny_audit(result['calibration'])
    heads = {(0,1)}
    while True:
        extended = heads|{((b+s*d)%84,s*epsilon(d)) for b,s in heads for d in (1,3)}
        if extended == heads:
            break
        heads = extended
    assert len(heads) == result['head_states']['reachable'] == 168
    corpus = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,corpus.values())) == 1036
    old = json.loads((ROOT/'experiments/blank_group_offsets/result.json').read_text())
    certificates = 0; actual = []
    for case in result['results']:
        h,count = case['payload_offset'],case['word_count']
        M,coordinates = matrix(corpus,h,count)
        assert M == case['rows'] and coordinates == case['coordinates']
        prior = next(c for c in old['results'] if c['payload_raw_offset']==h and c['window_count']==count)
        assert M == [sum((x%2)<<j for j,x in enumerate(row)) for row in prior['matrix']]
        rank,groups = nullspace_groups(M)
        a = case['analysis']
        assert a['rank'] == rank and a['classes'] == groups and a['largest_class'] == len(groups[0]) > 42
        assert len(set(a['chosen_tokens'])) == 43 and set(a['chosen_tokens']) <= set(groups[0])
        assert len(a['certificates']) == 42
        for cert in a['certificates']:
            assert cert['token'] in a['chosen_tokens'] and cert['anchor'] == a['chosen_tokens'][0]
            vector = 0
            for row in cert['row_indices']:
                vector ^= M[row]
            assert vector == (1<<cert['token'])^(1<<cert['anchor'])
            certificates += 1
        actual.append([h,count,rank,len(groups[0])])
    sources = json.loads((HERE/'sources.json').read_text()); cells = 0
    for source in sources:
        h = source['payload_offset']; board = source['initial']
        assert sorted(board) == list(range(-1,83)) and board[0] == -1
        assert len(set(source['alphabet'])) == 37 and {1,3} <= set(source['alphabet']) <= set(range(1,84))
        colours = [0]+[board.index(tile)%2 for tile in range(83)]
        assert colours == source['colours'] and sum(colours) == 42
        assert source['key_sha256'] == hashlib.sha256(json.dumps([board,source['directions'],source['alphabet']],sort_keys=True,separators=(',',':')).encode()).hexdigest()
        for name,row in source['panels'].items():
            assert len(row) == len(corpus[name]) and row[:3] == corpus[name][:3]
            assert all(x != y for x,y in zip(row,row[1:]))
            outputs,final,blank,direction = physical(source['inputs'][name],board,source['directions'][name])
            assert outputs == row[h:]
            inverse_check(source['inputs'][name],board,source['directions'][name],outputs,final,blank,direction,source['alphabet'])
            cells += len(outputs)
        for a,s,e,b,t in WINDOWS:
            assert source['inputs'][a][s-h:e-h] == source['inputs'][b][t-h:t+e-s-h]
        M,_ = matrix(source['panels'],h,4)
        assert all(sum(colours[j] for j in range(84) if row>>j&1)%2 == 0 for row in M)
        rank,groups = nullspace_groups(M)
        assert len(groups[0]) == source['largest_forced_colour_class'] <= 42
    out = {'status':'PASS','actual_cases':actual,'row_combination_certificates':certificates,
           'source_payload_cells':cells,'source_count':len(sources),'nonregular_head_states':len(heads),
           'result_sha256':sha(HERE/'result.json'),'auditor_sha256':sha(Path(__file__))}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))


if __name__ == '__main__':
    main()
