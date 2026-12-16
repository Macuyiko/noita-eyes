from collections import Counter
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WINDOWS = [('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def move(packet,selector):
    slot = selector+3; output = packet[slot]
    if slot < 81:
        p = slot-slot%3
        chosen,pivot = packet[p:p+3],packet[:3]
        packet[:3],packet[p:p+3] = chosen[1:]+chosen[:1],pivot
    return output


def decode(rows,a,b):
    words = {}
    for name,row in rows.items():
        packet = list(range(83)); word = []
        for p,raw in enumerate(row):
            slot = packet.index((a*raw+b)%83)
            if slot < 3:
                return None,[name,p]
            selector = slot-3
            assert move(packet,selector) == (a*raw+b)%83
            word.append(selector)
        words[name] = word
        initial = list(range(83))
        for selector,raw in zip(word,row,strict=True):
            assert move(initial,selector) == (a*raw+b)%83
        assert initial == packet
        for selector in reversed(word):
            if selector >= 78:
                continue
            p = 3*(1+selector//3)
            chosen,pivot = packet[:3],packet[p:p+3]
            packet[:3],packet[p:p+3] = pivot,chosen[-1:]+chosen[:-1]
        assert packet == list(range(83))
    return words,None


def certificate(rows,a,b,record):
    w = record['witness']; name = w['panel']; p,t = w['positions']
    assert 1 <= p < t < len(rows[name])
    raw = [rows[name][p],rows[name][t]]
    values = [(a*x+b)%83 for x in raw]
    assert w['raw'] == raw and w['codes'] == values
    assert max(values) < 81 and values[0]//3 == values[1]//3 == w['card']
    if record['status'].startswith('A_'):
        assert t == p+1
    else:
        assert record['status'] == 'B_AUX_GAP_CARD_CONFLICT' and t > p+1
        assert all((a*x+b)%83 >= 81 for x in rows[name][p+1:t])


def first_immediate(rows,a,b):
    for name,row in rows.items():
        for p in range(1,len(row)-1):
            x,y = (a*row[p]+b)%83,(a*row[p+1]+b)%83
            if x < 81 and y < 81 and x//3 == y//3:
                return name,p,p+1
    return None


def census(rows,saved):
    assert len(saved['records']) == 6806
    assert {(r['a'],r['b']) for r in saved['records']} == {(a,b) for a in range(1,83) for b in range(83)}
    counts = Counter(); compatible = []
    for r in saved['records']:
        a,b = r['a'],r['b']; status = r['status']; counts[status] += 1
        if status == 'A_IMMEDIATE_CARD_CONFLICT':
            certificate(rows,a,b,r)
            assert first_immediate(rows,a,b) == (r['witness']['panel'],*r['witness']['positions'])
            continue
        assert first_immediate(rows,a,b) is None
        if status == 'B_AUX_GAP_CARD_CONFLICT':
            certificate(rows,a,b,r); continue
        # A/B admitted C: independently check the whole normal subsequence,
        # using all pair comparisons and absence of intervening normal output.
        for row in rows.values():
            normal = [((a*x+b)%83)//3 for x in row[1:] if (a*x+b)%83 < 81]
            assert all(x != y for x,y in zip(normal,normal[1:]))
        words,error = decode(rows,a,b)
        if error is not None:
            assert status == 'C_PIVOT_CONFLICT' and r['panel'] == error[0]
            continue
        failed = next(([x,s,e,y,t] for x,s,e,y,t in WINDOWS if words[x][s:e] != words[y][t:t+e-s]),None)
        if failed is not None:
            assert status == 'C_WORD_CONFLICT' and r['window'] == failed
        else:
            assert status == 'C_COMPATIBLE' and r['selectors'] == words
            compatible.append([a,b])
    assert dict(counts) == saved['counts']
    return {'counts':dict(counts),'compatible_keys':compatible}


def main():
    result = json.loads((HERE/'result.json').read_text())
    for path,digest in result['hashes'].items():
        assert sha(ROOT/path) == digest
    corpus = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,corpus.values())) == 1036
    sources = json.loads((HERE/'sources.json').read_text())
    controls = []
    for source,saved in zip(sources,result['controls'],strict=True):
        a,b = source['a'],source['b']
        assert all((a*x+b)%83 == code for code,x in enumerate(source['chart']))
        assert {name:len(row) for name,row in source['panels'].items()} == {name:len(row) for name,row in corpus.items()}
        assert all(row[:3] == [corpus[name][0],66,5] for name,row in source['panels'].items())
        words,error = decode(source['panels'],a,b)
        assert error is None and words == source['inputs']
        assert all(words[x][s:e] == words[y][t:t+e-s] for x,s,e,y,t in WINDOWS)
        checked = census(source['panels'],saved)
        assert [a,b] in checked['compatible_keys']
        controls.append(checked)
    actual = census(corpus,result['actual'])
    assert actual['counts'] == {'A_IMMEDIATE_CARD_CONFLICT':6806}
    out = {'status':'PASS','complete_parameter_cases':3*6806,'controls':controls,'actual':actual,
           'actual_certificate_scope':'AFFINE_27_TRIPLE_PARTITIONS_SELECTED_CARD_TO_UNREAD_PIVOT; NO RESET/PHASE/PT/HEADER/AUX_UPDATE PREMISES',
           'result_sha256':sha(HERE/'result.json'),'auditor_sha256':sha(Path(__file__))}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))


if __name__ == '__main__':
    main()
