"""A constructive pair-readout example; no target key fitting."""
import hashlib
import itertools
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent
OUTPUT_PAIRS=list(itertools.combinations(range(13),2))
HEADS=list(itertools.combinations(range(1,13),2))


def step(state,code,labels):
    if code>=66:
        return labels[78+code-66],state[:]
    i,j=HEADS[code]
    output=labels[OUTPUT_PAIRS.index(tuple(sorted((state[i],state[j]))))]
    after=state[:];after[0],after[i],after[j]=state[i],state[j],state[0]
    return output,after


def inverse_read(state,eye,labels):
    value=labels.index(eye)
    if value>=78:
        return 66+value-78
    a,b=OUTPUT_PAIRS[value];i,j=sorted((state.index(a),state.index(b)))
    if i==0:
        return None
    return HEADS.index((i,j))


def rewind(after,code):
    before=after[:]
    if code<66:
        i,j=HEADS[code];before[0],before[i],before[j]=after[j],after[0],after[i]
    return before


def pattern(row):
    seen={}
    return [seen.setdefault(x,len(seen)) for x in row]


checked=0;double_aux=0;bindings=[]
for seed in range(635000,635016):
    rng=random.Random(seed);labels=rng.sample(range(83),83)
    starts=[rng.sample(range(13),13) for _ in range(2)]
    codes=[rng.randrange(71) for _ in range(500)];traces=[]
    for initial in starts:
        state=initial[:];output=[]
        for code in codes:
            eye,after=step(state,code,labels)
            assert inverse_read(state,eye,labels)==code and rewind(after,code)==state
            if output and output[-1]==eye:
                assert code>=66
            if code<66:
                # Previous emitted pair has one card at the excluded pivot,
                # so cannot be re-emitted by any next pair input.
                assert eye not in [step(after,next_code,labels)[0] for next_code in range(66)]
            output.append(eye);state=after;checked+=1
        for code in reversed(codes):
            state=rewind(state,code)
        assert state==initial
        traces.append(output)
    assert pattern(traces[0])==pattern(traces[1])
    double_aux+=sum(a==b for a,b in zip(traces[0],traces[0][1:]))
    def digest(x):
        return hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()
    bindings.append(dict(seed=seed,key_sha256=digest(dict(labels=labels,starts=starts)),
                         input_sha256=digest(codes),output_sha256=digest(traces)))
out=dict(scope='Prototype semantics only; no actual Eyes key, label chart or fit',
         pair_inputs=66,static_auxiliary_inputs=5,output_pairs=78,auxiliary_outputs=5,
         checked_steps=checked,unconditioned_equal_aux_outputs=double_aux,
         limitation='Pair outputs cannot immediately repeat; static auxiliary inputs can repeat',
         bindings=bindings,code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
(HERE/'pivot.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print('PASS:',checked,'prototype inverse/rewind/isomorphism steps;auxiliary doubles',double_aux)
