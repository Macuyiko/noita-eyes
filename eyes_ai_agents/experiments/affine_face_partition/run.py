from collections import Counter
import hashlib
import json
from pathlib import Path
import random
import time
import codec

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WINDOWS = [('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def first_conflict(panels,a,b,skip_aux):
    mapping = [(a*x+b)%83 for x in range(83)]
    for name,row in panels.items():
        previous = None
        for t in range(1,len(row)):
            value = mapping[row[t]]
            if value >= 81:
                if not skip_aux:
                    previous = None
                continue
            if previous is not None:
                p,old = previous
                if value//3 == old//3:
                    return {'panel':name,'positions':[p,t],'raw':[row[p],row[t]],
                            'codes':[old,value],'card':value//3}
            previous = t,value
    return None


def decode(panels,a,b):
    words = {}; initial = [(c,0) for c in range(27)]
    for name,row in panels.items():
        codes = [(a*x+b)%83 for x in row]
        try:
            word,state = codec.decrypt(codes,initial)
        except ValueError:
            return {'status':'C_PIVOT_CONFLICT','panel':name}
        outputs,again = codec.encrypt(word,initial)
        assert outputs == codes and state == again
        words[name] = word
    for a_name,s,e,b_name,t in WINDOWS:
        if words[a_name][s:e] != words[b_name][t:t+e-s]:
            return {'status':'C_WORD_CONFLICT','window':[a_name,s,e,b_name,t]}
    return {'status':'C_COMPATIBLE','selectors':words}


def census(panels):
    started = time.monotonic(); records = []
    for a in range(1,83):
        for b in range(83):
            first = first_conflict(panels,a,b,False)
            if first:
                record = {'a':a,'b':b,'status':'A_IMMEDIATE_CARD_CONFLICT','witness':first}
            else:
                second = first_conflict(panels,a,b,True)
                if second:
                    record = {'a':a,'b':b,'status':'B_AUX_GAP_CARD_CONFLICT','witness':second}
                else:
                    record = {'a':a,'b':b,**decode(panels,a,b)}
            records.append(record)
    return {'records':records,'counts':dict(Counter(r['status'] for r in records)),
            'seconds':time.monotonic()-started}


def plant(seed,corpus):
    headers = [row[0] for row in corpus.values()]
    allowed = []
    for a in range(1,83):
        for b in range(83):
            values = [(a*x+b)%83 for x in headers]
            u,v = (a*66+b)%83,(a*5+b)%83
            if not(3 <= u < 81 and 3 <= v < 81 and u//3 != v//3):
                continue
            if all(w >= 81 or (w//3 != 0 and w//3 not in (u//3,v//3)) for w in values):
                allowed.append((a,b))
    rng = random.Random(seed); a,b = rng.choice(allowed)
    parent = {(name,t):(name,t) for name,row in corpus.items() for t in range(len(row))}
    def root(x):
        while parent[x] != x:
            x = parent[x]
        return x
    for first,s,e,second,t in WINDOWS:
        for k in range(e-s):
            x,y = root((first,s+k)),root((second,t+k))
            if x != y:
                parent[max(x,y)] = min(x,y)
    values = {r:rng.randrange(80) for r in sorted({root(x) for x in parent})}
    inputs = {name:[values[root((name,t))] for t in range(len(row))] for name,row in corpus.items()}
    for name,word in inputs.items():
        word[:3] = [(a*corpus[name][0]+b)%83-3,(a*66+b)%83-3,(a*5+b)%83-3]
    inverse_a = pow(a,-1,83)
    chart = [(inverse_a*(v-b))%83 for v in range(83)]
    panels = {name:[chart[v] for v in codec.encrypt(word,[(c,0) for c in range(27)])[0]] for name,word in inputs.items()}
    assert all(row[:3] == [corpus[name][0],66,5] for name,row in panels.items())
    assert all(inputs[x][s:e] == inputs[y][t:t+e-s] for x,s,e,y,t in WINDOWS)
    return {'seed':seed,'a':a,'b':b,'allowed_profile_keys':len(allowed),'chart':chart,'inputs':inputs,'panels':panels}


def main():
    corpus = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,corpus.values())) == 1036
    sources = [plant(seed,corpus) for seed in (716000,716001)]
    (HERE/'sources.json').write_text(json.dumps(sources,indent=2)+'\n')
    controls = []
    for s in sources:
        result = census(s['panels'])
        planted = next(r for r in result['records'] if (r['a'],r['b']) == (s['a'],s['b']))
        assert planted['status'] == 'C_COMPATIBLE' and planted['selectors'] == s['inputs']
        controls.append(result)
    actual = census(corpus)
    paths = [ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'run.py',HERE/'codec.py',HERE/'sources.json']
    result = {'controls':controls,'actual':actual,'hashes':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths}}
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'controls':[{'counts':r['counts'],'seconds':r['seconds']} for r in controls],
                      'actual':{'counts':actual['counts'],'seconds':actual['seconds']},
                      'planted_keys':[[s['a'],s['b']] for s in sources]}))


if __name__ == '__main__':
    main()
