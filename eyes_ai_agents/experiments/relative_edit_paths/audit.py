from hashlib import sha256
import json
from pathlib import Path

from run import Graph, PROFILES, PAIRS, distance, DISTANCE_SOURCE

HERE = Path(__file__).resolve().parent


def digest(x):
    return sha256(x).hexdigest()


def load(name):
    payload = (HERE/name).read_bytes()
    return json.loads(payload),digest(payload)


def positional_match(a,b,i,j,k):
    first,second = a[i:i+k],b[j:j+k]
    assert len(first)==len(second)==k
    forward,back = dict(zip(first,second)),dict(zip(second,first))
    assert all(forward[x]==y and back[y]==x for x,y in zip(first,second))
    return forward,back


def path_check(rows,profile,states):
    a,b = rows
    assert states[0][:2] == [0,0]
    end = None
    last = None
    for i,j,k in states:
        current = positional_match(a,b,i,j,k)
        if end:
            delta = i-end[0],j-end[1]
            assert delta in ((1,1),(0,1),(1,0))
            assert distance(last,current)<=profile[delta[0]!=delta[1]]
        end = i+k,j+k
        last = current
    assert end==(len(a),len(b))


def all_path_counts(a,b,budget):
    """Compute counts by exact edit count using previous occurrence distances."""
    def previous(row):
        seen = {}
        result = []
        for i,label in enumerate(row):
            result.append(i-seen[label] if label in seen else len(row)+1)
            seen[label] = i
        return result

    x,y = previous(a),previous(b)
    n,m = len(a),len(b)
    max_run = [[0]*(m+1) for _ in range(n+1)]
    for i in range(n):
        for j in range(m):
            k = 0
            while i+k<n and j+k<m and min(x[i+k],k+1)==min(y[j+k],k+1):
                k += 1
            max_run[i][j] = k
    prev = [[int(n-i==m-j==max_run[i][j]) for j in range(m+1)] for i in range(n+1)]
    totals = [prev[0][0]]
    for _ in range(budget):
        following = [[0]*(m+1) for _ in range(n+1)]
        for i in range(n+1):
            for j in range(m+1):
                total = 0
                for length in range(max_run[i][j]+1):
                    I,J = i+length,j+length
                    if I<n:
                        total += prev[I+1][J]
                    if J<m:
                        total += prev[I][J+1]
                    if I<n and J<m:
                        total += prev[I+1][J+1]
                following[i][j] = total
        prev = following
        totals.append(prev[0][0])
    return totals


def replay_lift(record, corpus):
    for case in record['trials']:
        if case['status'] not in ('FEASIBLE','OPTIMAL'):
            continue
        charts,words = case['charts'],case['heads']
        assert [sorted(chart) for chart in charts]==[list(range(83))]*2
        assert case['chart_sha256']==digest(json.dumps(charts).encode())
        assert len(set(words[0]+words[1]))==case['support']<=case['cap']
        for chart,word,row in zip(charts,words,(corpus['E1'],corpus['W1'])):
            labels = {x:c for c,x in enumerate(chart)}
            assert [labels[(head+t)%83] for t,head in enumerate(word)]==row
        p=q=0
        for i,j,dx,dy in [*record['edits'],[len(words[0]),len(words[1]),0,0]]:
            assert words[0][p:i]==words[1][q:j]
            p,q = i+dx,j+dy
        prev = list(range(len(words[1])+1))
        for i,head in enumerate(words[0],1):
            current = [i]
            for j,other in enumerate(words[1],1):
                current.append(min(prev[j]+1,current[-1]+1,prev[j-1]+(head!=other)))
            prev = current
        assert prev[-1] == len(record['edits']) == 7


def main():
    blob = (HERE.parent.parent/'data'/'corpus.json').read_bytes()
    rows = json.loads(blob)['full']
    result,r_hash = load('result.json')
    clock,c_hash = load('clock.json')
    proof,p_hash = load('proof.json')
    slack,s_hash = load('slack.json')
    lift,l_hash = load('lift.json')
    assert all(v['corpus_sha256']==digest(blob) for v in [result,proof,clock,slack,lift])
    assert all(v['code_sha256']==digest((HERE/name).read_bytes()) for v,name in [
        (result,'run.py'),(clock,'clock_paths.py'),(proof,'clock_proof.py'),(slack,'slack.py'),(lift,'lift.py')])
    assert result['distance_source_sha256']==digest(DISTANCE_SOURCE.read_bytes())
    assert slack['previous_sha256']==p_hash and lift['slack_sha256']==s_hash
    assert [(tuple(r['pair']),r['offset'],(r['sub'],r['indel'])) for r in result['trials']]==[
        (p,start,profile) for p in PAIRS for start in (0,1) for profile in PROFILES]
    for r in result['trials']:
        a,b = [rows[p][r['offset']:] for p in r['pair']]
        path_check((a,b),(r['sub'],r['indel']),r['path'])
        reversed_trial = Graph(a[::-1],b[::-1]).shortest(r['sub'],r['indel'])
        assert reversed_trial['minimum']==r['minimum']
    counts = []
    for raw,forward,extended in zip(clock['trials'],proof['trials'],slack['trials'],strict=True):
        pair,offset = forward['pair'],forward['offset']
        assert raw['pair']==pair==extended['pair'] and raw['offset']==offset==extended['offset']
        a,b = [rows[p][offset:] for p in pair]
        expected = all_path_counts(a,b,extended['edit_budget'])
        minimum = next(i for i,x in enumerate(expected) if x)
        assert forward['minimum'] == raw['minimum'] == minimum
        assert forward['covered']==forward['total_paths']==expected[minimum]
        assert extended['covered']==extended['paths']==expected[minimum+1]
        if not raw['cap']:
            assert forward['covered']==raw['paths']
            assert forward['arbitrary_survivors']==raw['unspecified']
            assert forward['cycle_survivors']==raw['full_cycle']
        counts.append(dict(pair=pair,offset=offset,minimum=minimum,
                           paths=[expected[minimum],expected[minimum+1]],
                           survivors=[forward['arbitrary_survivors'],extended['any_clock']]))
    replay_lift(lift,rows)
    for control in result['calibration']['plants']:
        p = control['physical']
        assert digest(json.dumps((p['perms'],p['heads'],p['roots'])).encode())==control['key_sha256']
        for deck,word,cipher in zip(p['roots'],p['words'],control['rows']):
            inverse = [deck.index(c) for c in range(83)]
            for code,wanted in zip(word,cipher):
                assert inverse[wanted]==p['heads'][code]
                move = [p['perms'][code].index(t) for t in range(83)]
                inverse = [move[position] for position in inverse]
    audit = dict(receipts=[r_hash,c_hash,p_hash,s_hash,l_hash],cycle_counts=counts,
                 minimum_path_rechecks=len(result['trials']),
                 lift=[{k:v for k,v in r.items() if k in ('status','cap','support')}
                       for r in lift['trials']])
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(audit,indent=2))


if __name__=='__main__':
    main()
