import itertools
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / 'three_slot_common_opening'
ORIGIN = HERE.parent / 'three_slot_origin_extension'
sys.path.insert(0,str(PRIOR))
from audit import load, read, transports


def play(word, cycles):
    deck=tuple(range(len(cycles[0])))
    emitted=[]
    for actor in word:
        emitted.append(deck[2*actor+1])
        deck=tuple(deck[i] for i in cycles[actor])
    return deck,emitted


def enumerate_small(chart):
    k=len(chart)
    inverse=[sorted(range(2*k+1),key=move.__getitem__) for move in transports(chart)]
    groups=defaultdict(list)
    for word in itertools.product(range(k),repeat=4):
        end,emitted=play(word,inverse)
        groups[end].append(set(emitted))
    pairs=0
    for paths in groups.values():
        for a,b in itertools.combinations(paths,2):
            assert a&b
            pairs+=1
    return pairs


def check_leaf():
    # A has private head and tail. B may touch the third slot or miss it.
    # Enumerate all positive occurrence counts up to four on eight slots.
    counts=[]
    for b in ((2,3,4),(3,4,5)):
        def sim(word):
            state=list(range(8))
            seen=[]
            for u in word:
                h,t,z=(0,1,2) if u=='A' else b
                seen.append(state[h])
                state[h],state[t],state[z]=state[z],state[h],state[t]
            return state,seen
        checks=0
        for length in range(1,5):
            for word in itertools.product('AB',repeat=length):
                if 'A' not in word:
                    continue
                end,reads=sim(word)
                if end[:2]==[0,1]:
                    assert word.count('A')==3
                    reduced=[u for u in word if u!='A']
                    assert end==sim(reduced)[0]
                    if reduced:
                        assert reads[word.index('B')]==b[0]
                checks+=1
        counts.append(checks)
    return counts


def main():
    result, digest=load(HERE/'result.json')
    corp, corp_sha=load(HERE.parents[1]/'data/corpus.json')
    first, first_sha=load(PRIOR/'result.json')
    fit, fit_sha=load(ORIGIN/'common.json')
    assert (corp_sha,first_sha,fit_sha)==(result['corpus_sha256'],result['prior_sha256'],result['fit_sha256'])
    from audit import digest as sha
    assert sha((HERE/'enumerate_reunion.py').read_bytes())==result['code_sha256']
    chart=first['chart']
    moves=transports(chart)
    assert sha(bytes(chart))==result['chart_sha256']
    n=len(moves[0])
    # Every actor's parent chain reaches the spare slot.
    for actor in range(len(chart)):
        visited={actor}
        while chart[actor]:
            actor=(chart[actor]-1)//2
            assert actor not in visited
            visited.add(actor)
    rows=[corp['full'][name] for name in ('E1','W1')]
    assert sum(map(len,corp['full'].values()))==1036 and rows[0][1:25]==rows[1][1:25]
    masks=[]
    for record in result['burst_patterns']:
        lo,hi=record['raw']
        a,b=[row[lo:hi] for row in rows]
        assert [a,b]==[record['left'],record['right']]
        masks.append(sum(1<<(4*i+j) for i,x in enumerate(a) for j,y in enumerate(b) if x==y))
    assert masks==result['patterns'][:2]==[0,8192]
    inverse=[sorted(range(n),key=move.__getitem__) for move in moves]
    for expected, examples in zip(result['patterns'],result['census']['examples']):
        for witness in examples:
            a,b=[play(word,inverse) for word in witness['words']]
            assert a[0]==b[0]==tuple(witness['terminal'])
            assert [a[1],b[1]]==witness['read_origins'] and all(len(set(x[1]))==4 for x in (a,b))
            assert sum(1<<(4*i+j) for i,x in enumerate(a[1]) for j,y in enumerate(b[1]) if x==y)==expected
    assert result['census']['tally'][0]==0 and result['census']['tally'][1]>0
    charts=list(itertools.product(*(range(2*j+1) for j in range(4))))
    tiny_pairs=sum(enumerate_small(small) for small in charts)
    fit_deck=next(c['deck'] for c in fit['cases'] if c['kind']=='eyes' and c['depth']==52)
    agreements=[]
    for entry in result['fitted_agreements']:
        cut=entry['raw_before']
        a,b=[read(row[1:cut],fit_deck,moves) for row in rows]
        agree=sum(x==y for x,y in zip(a[1],b[1]))
        assert agree==entry['agreeing_slots']
        agreements.append(agree)
    words=[read(row[1:53],fit_deck,moves)[0] for row in rows]
    differing_on_literal={}
    for lo,hi in ((29,33),(37,50)):
        assert rows[0][lo:hi]==rows[1][lo:hi]
        differing_on_literal[f'{lo}:{hi}']=[i for i in range(lo,hi) if words[0][i-1]!=words[1][i-1]]
    report=dict(corpus_sha256=corp_sha,result_sha256=digest,fitted_root_sha256=sha(bytes(fit_deck)),
                leaf_checks=check_leaf(),tiny_charts=len(charts),tiny_pairs=tiny_pairs,
                replays=sum(map(len,result['census']['examples'])),agreeing_slots=agreements,
                different_ops_at_matching_ciphertext=differing_on_literal)
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report))


if __name__=='__main__':
    main()
