from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, pairwise
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def partial(sequence):
    outgoing, incoming = defaultdict(set), defaultdict(set)
    for a,b in sequence:
        outgoing[a].add(b)
        incoming[b].add(a)
    return all(len(g)==1 for g in (*outgoing.values(),*incoming.values()))


def mismatch_component_sizes(first,second):
    vertices = defaultdict(set)
    for a,b in set(first)|set(second):
        vertices[0,a].add((1,b))
        vertices[1,b].add((0,a))
    counted = set()
    moving = [0,0]
    for initial in vertices:
        if initial in counted:
            continue
        stack,component = [initial], {initial}
        while stack:
            found = stack.pop()
            for neighbour in vertices[found]-component:
                stack.append(neighbour)
                component.add(neighbour)
        counted.update(component)
        if len(component)>2:
            for side,_ in component:
                moving[side] += 1
    return max(moving)


def cut_supports(segment):
    ans = []
    for at in range(1,len(segment)):
        a,b = segment[:at],segment[at:]
        if partial(a) and partial(b):
            ans.append((at,mismatch_component_sizes(a,b)))
    return ans


def main():
    body = (HERE/'result.json').read_bytes()
    rec = json.loads(body)
    corpus = (HERE.parent.parent/'data'/'corpus.json').read_bytes()
    data = json.loads(corpus)
    assert rec['corpus_sha256'] == sha256(corpus).hexdigest()
    assert rec['code_sha256'] == sha256((HERE/'run.py').read_bytes()).hexdigest()
    expected = [(a,b,k) for a,b in combinations(data['names'],2) for k in (0,1)]
    assert [(r['left'],r['right'],r['offset']) for r in rec['trials']] == expected
    edges, cuts = 0, 0
    improved = Counter()
    for row in rec['trials']:
        a,b = row['left'],row['right']
        offset = row['offset']
        aligned = list(zip(data['full'][a],data['full'][b]))[:row['paired']+offset]
        assert row['paired']==min(len(data['full'][a]),len(data['full'][b]))-offset
        assert row['unpaired']==[len(data['full'][n])-len(aligned) for n in (a,b)]
        totals = []
        for side in (0,1):
            subsequences = defaultdict(list)
            for x in aligned[offset:]:
                subsequences[x[side]].append(x[1-side])
            totals.append(sum(a!=b for s in subsequences.values() for a,b in pairwise(s)))
        assert totals == row['partner_switches']
        for cap_s,entry in row['caps'].items():
            cap = int(cap_s)
            prev = offset
            acheived = 0
            for first,last,weight,needed in entry['intervals']:
                assert prev<=first<last<len(aligned)
                prev = last
                data_slice = aligned[first:last+1]
                assert not partial(data_slice)
                possible = cut_supports(data_slice)
                best = min((s for _,s in possible),default=84)
                assert best==needed and weight==1+(best>cap)
                acheived += weight
                edges += 1
                cuts += len(data_slice)-1
            threshold = (max(totals)+cap-1)//cap
            assert (acheived,threshold,max(acheived,threshold)) == (
                entry['packing'],entry['switch_count_bound'],entry['combined'])
            if entry['combined'] > row['caps']['83']['combined']:
                improved[cap] += 1
    e4,w4 = data['full']['E4'],data['full']['W4']
    segment = list(zip(e4[65:91],w4[65:91]))
    cut_checks = [(64+i,s) for i,s in cut_supports(segment)]
    assert min(s for _,s in cut_checks)==9
    report = dict(result_sha256=sha256(body).hexdigest(), certificates=edges,
                  enumerated_cuts=cuts, improved=improved,
                  e4_w4_raw_65_91=dict(valid_cuts_after=cut_checks,min_support=9))
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
