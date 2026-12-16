import hashlib
import itertools
import json
from pathlib import Path
import random
import time
import cipher

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def taboo(panels,blocks):
    card = {x:b for b,block in enumerate(blocks[:-1]) for x in block}
    auxiliary = set(blocks[-1])
    violations = []; pairs = 0
    for name,row in panels.items():
        previous = None
        for position,value in enumerate(row[1:],1):
            if value in auxiliary:
                continue
            if previous is not None:
                oldpos,oldvalue = previous
                pairs += 1
                if card[oldvalue] == card[value]:
                    violations.append({'panel':name,'start':oldpos,'end':position+1,
                                       'first':oldvalue,'second':value,'block':card[value],
                                       'auxiliary_gap':row[oldpos+1:position],
                                       'immediate':position == oldpos+1})
            previous = position,value
    return {'normal_pairs':pairs,'violations':violations}


def preflight():
    digest = hashlib.sha256(); cases = steps = equivariance = 0
    for n in (2,3):
        states = [list(zip(cards,faces)) for cards in itertools.permutations(range(n))
                  for faces in itertools.product(range(3),repeat=n)]
        selectors = range(3*(n-1)+2)
        for state in states:
            for word in itertools.product(selectors,repeat=3):
                output,final = cipher.encrypt(word,state)
                decoded,again = cipher.decrypt(output,state)
                assert decoded == list(word) and again == final
                restored = final[:]
                for selector in reversed(word):
                    cipher.reverse_step(restored,selector)
                assert restored == state
                normal = [value//3 for value in output if value < 3*n]
                assert all(x != y for x,y in zip(normal,normal[1:]))
                record = [n]+[v for pair in state for v in pair]+list(word)+output+[v for pair in final for v in pair]
                digest.update(bytes(record)); cases += 1; steps += 3
        for a in states:
            for b in states:
                rename = list(range(3*n+2))
                for (ca,oa),(cb,ob) in zip(a,b):
                    for f in range(3):
                        rename[3*ca+f] = 3*cb+(f-oa+ob)%3
                for selector in selectors:
                    outa,_ = cipher.encrypt([selector],a)
                    outb,_ = cipher.encrypt([selector],b)
                    assert rename[outa[0]] == outb[0]
                    equivariance += 1
    return {'cases':cases,'steps':steps,'equivariance':equivariance,'receipt_sha256':digest.hexdigest()}


def main():
    start = time.monotonic()
    checks = preflight()
    corpus = json.loads((ROOT/'data/corpus.json').read_text())
    panels = corpus['full']; assert sum(map(len,panels.values())) == 1036
    controls = []
    blocks = [[3*j+k for k in range(3)] for j in range(27)]+[[81,82]]
    for seed in range(702000,702016):
        rng = random.Random(seed)
        source = {}; inputs = {}; initials = {}
        for name,row in panels.items():
            state = list(zip(rng.sample(range(27),27),[rng.randrange(3) for _ in range(27)]))
            word = [rng.randrange(80) for _ in row]
            output,_ = cipher.encrypt(word,state)
            source[name] = output; inputs[name] = word; initials[name] = state
        good = taboo(source,blocks); assert not good['violations']
        mutated = {name:row[:] for name,row in source.items()}
        name,p = next((name,p) for name,row in source.items() for p in range(1,len(row)-1)
                      if row[p] < 81 and row[p+1] < 81)
        old = source[name][p]
        choices = [3*(old//3)+(old%3+d)%3 for d in (1,2)]
        following = source[name][p+2] if p+2 < len(source[name]) else None
        replacement = next(x for x in choices if x != following)
        mutated[name][p+1] = replacement
        doubles = lambda rows:sum(x == y for row in rows.values() for x,y in zip(row,row[1:]))
        assert doubles(mutated) == doubles(source)
        bad = taboo(mutated,blocks); assert bad['violations']
        controls.append({'seed':seed,'panels':source,'inputs':inputs,'initials':initials,
                         'positive':good,'mutation':[name,p+1,replacement],'negative':bad,
                         'literal_double_count':doubles(source)})
    prior = json.loads((ROOT/'experiments/uniform81_blocks/result.json').read_text())
    key = prior['outcomes']['27x3']['actual_fit']
    actual = taboo(panels,key['blocks'])
    result = {'preflight':checks,'controls':controls,'actual':actual,
              'status':'FROZEN_CHART_REJECTED' if actual['violations'] else 'NO_TABOO_OBSTRUCTION',
              'frozen_witness_sha256':key['witness_sha256'],'seconds':time.monotonic()-start,
              'hashes':{str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest()
                        for p in (ROOT/'data/corpus.json',ROOT/'experiments/uniform81_blocks/result.json',
                                  ROOT/'experiments/triple_rotations/result.json',HERE/'PLAN.md',HERE/'cipher.py',HERE/'run.py')}}
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'status':result['status'],'violations':len(actual['violations']),
                      'immediate':sum(v['immediate'] for v in actual['violations']),
                      'first':actual['violations'][:2],'preflight':checks,'seconds':result['seconds']}))


if __name__ == '__main__':
    main()
