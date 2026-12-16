import hashlib
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
CORPUS=HERE.parents[1]/'data/corpus.json'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pattern(a,b):
    return len(set(zip(a,b)))==len(set(a))==len(set(b))


def run(word):
    deck=list(range(83))
    previous=None
    output=[]
    slots=[]
    skipped=[]
    stages=[]
    for p in word:
        stages.append(deck.copy())
        q=83 if previous is None else deck.index(previous)
        slot=p+int(p>=q)
        previous=deck[slot]
        skipped.append(q)
        slots.append(slot)
        output.append(previous)
        deck=deck[1:]+deck[:1] if p else [deck[0],*deck[:0:-1]]
    return dict(cipher=output,slots=slots,omits=skipped,decks=stages)


def decrypt(row):
    positions=list(range(83))
    word=[]
    prev=None
    for label in row:
        slot=positions[label]
        avoid=83 if prev is None else positions[prev]
        assert slot!=avoid
        p=slot-int(slot>avoid)
        assert 0<=p<37
        word.append(p)
        if p:
            positions=[(i-1)%83 for i in positions]
        else:
            positions=[(-i)%83 for i in positions]
        prev=label
    return word


def fixtures():
    rng=random.Random(1214001)
    selected={}
    for i in range(4096):
        # Rank 2 vs 3 shares the same step, with distinct omitted slots
        # at the start of the common rank word. Subsequent zero ranks
        # exercise the trigger as well as the ordinary step.
        common=[1]+[rng.randrange(8) for _ in range(15)]
        a,b=[run([start,*common]) for start in (2,3)]
        assert a['decks'][1:]==b['decks'][1:]
        differences=[t for t,(x,y) in enumerate(zip(a['slots'][1:],b['slots'][1:])) if x!=y]
        assert differences==list(range(len(differences))) and differences
        assert all(abs(a['slots'][t+1]-b['slots'][t+1])==1 for t in differences)
        left,right=a['cipher'][1:],b['cipher'][1:]
        matching=pattern(left,right)
        name='isomorphic' if matching else 'different_repeat_pattern'
        if name not in selected and len(set(left))<len(left):
            assert [decrypt(r['cipher']) for r in (a,b)]==[[2,*common],[3,*common]]
            selected[name]=dict(trial=i,common_ranks=common,left=left,right=right,
                                left_slots=a['slots'][1:],right_slots=b['slots'][1:],
                                initial_omitted_slots=[a['omits'][1],b['omits'][1]],
                                mismatch_prefix=differences,isomorph=matching)
        if len(selected)==2:
            return selected
    raise RuntimeError('Expected both fixtures within the fixed budget')


def main():
    raw=CORPUS.read_bytes()
    full=json.loads(raw)['full']
    assert sum(map(len,full.values()))==1036
    source={}
    for file in ('c1omit.cpp','part2.py','part1_result.json','part2_result.json','audit.json'):
        body=(BASE/'omit_prev_r3'/file).read_bytes()
        source[file]=sha(body)
        if file=='c1omit.cpp':
            text=body.decode()
            assert 'fh.init(C, h5Map, d0)' in text
            assert 'ch.init(C.h5Edges, h5Map, C.w1sEdges, hW1, d, C.active)' in text
            assert 'hW1[fh.pos[u][s]] == fh.pos[v][s]' in text
            assert 'int p = (sl < q) ? sl : sl - 1;' in text
        if file=='part2.py':
            text=body.decode()
            assert 'pe[8] = pw[3]' in text and 'gap[5] = h5[3]' in text
    observations=[]
    for a,i,b,j,n in (('W1',29,'E2',34,28),('W1',33,'W1',63,33)):
        x,y=full[a][i:i+n],full[b][j:j+n]
        assert pattern(x,y)
        prev=(full[a][i-1],full[b][j-1])
        edges=dict(zip(x,y))
        reverse=dict(zip(y,x))
        assert prev[0] not in edges and prev[1] in reverse and reverse[prev[1]]!=prev[0]
        observations.append(dict(left=[a,i,i+n],right=[b,j,j+n],predecessors=prev,
                                 left_partner_of_right_predecessor=reverse[prev[1]],
                                 predecessor_pair_conflicts_with_full_slot_map=True,first_pair=[x[0],y[0]],
                                 first_pair_left_repeats=x.count(x[0]),first_pair_right_repeats=y.count(y[0])))
    report=dict(corpus_sha256=sha(raw),code_sha256=sha(Path(__file__).read_bytes()),
                source=source,examples=fixtures(),eyes=observations)
    (HERE/'result.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print({key:value['mismatch_prefix'] for key,value in report['examples'].items()},observations)


if __name__=='__main__':
    main()
