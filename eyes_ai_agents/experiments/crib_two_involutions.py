"""Return constraints for two involutions on arbitrary deck positions."""
from collections import Counter, defaultdict
from pathlib import Path
import hashlib, itertools, json, random
import z3

ROOT = Path(__file__).resolve().parents[1]
MEAD = 'ThereisnoGoodthatcanbegotfromobjectsintheworld.Forallthethingsthatfallbeneaththeeyeareimage-thingsandpicturesasitwere;'
WAITE = 'Sublime that which is the lowest, and make that which is the highest, the lowest.'
raw = (ROOT / 'data/corpus.json').read_bytes()
full = json.loads(raw)['full']
panels = [(MEAD, full['E4'][1:]), (WAITE.replace(' ', ''), full['E1'][32:])]
assert all(len(p)==len(c) for p,c in panels)

def equations(panels,width):
    letters = sorted(set(''.join(p for p,c in panels)))
    obs = defaultdict(lambda: [set(),set()])
    for a,b in itertools.product(letters,repeat=2):
        obs[a,b,1][a==b].add(())
    for p,c in panels:
        for i in range(len(p)):
            counts = Counter()
            for j in range(i+1,min(i+width+1,len(p))):
                # Compose the next reflection x -> -x + bit(letter).
                counts = Counter({k:-v for k,v in counts.items() if v})
                counts[p[j-1]] += 1
                sign = (-1)**(j-i)
                w = tuple(sorted((k,v) for k,v in counts.items() if v))
                same = int(c[i]==c[j])
                obs[p[i],p[j],sign][same].add(w)
                obs[p[j],p[i],sign][same].add(tuple((k,-sign*v) for k,v in w))
    neq = set()
    for no,yes in obs.values():
        for u,v in itertools.product(no,yes):
            d = Counter(dict(u))
            d.subtract(dict(v))
            t = tuple(sorted((k,x) for k,x in d.items() if x))
            if t and t[0][1]<0:
                t = tuple((k,-x) for k,x in t)
            neq.add(t)
    return letters,sorted(neq,key=lambda w:(len(w),w))

def run(data):
    attempts=[]
    for width in [2,4,8,16,32,64,128]:
        letters,neq=equations(data,width)
        bits={k:z3.Int('b'+str(ord(k))) for k in letters}
        s=z3.Solver()
        s.set(timeout=45000)
        s.add(*[z3.Or(x==0,x==1) for x in bits.values()])
        # Class names are interchangeable.
        s.add(bits[letters[0]]==0)
        for i,t in enumerate(neq):
            s.assert_and_track(sum((v*bits[k] for k,v in t),z3.IntVal(0))!=0,'q'+str(i))
        status=s.check()
        row={'width':width,'constraints':len(neq),'status':str(status)}
        attempts.append(row)
        if status==z3.unsat:
            core=[neq[int(str(q)[1:])] for q in s.unsat_core()]
            active=sorted({k for t in core for k,v in t})
            row.update(core=core,support=len(active))
            if len(active)<=21:
                for values in itertools.product((0,1),repeat=len(active)):
                    b=dict(zip(active,values))
                    assert not all(sum(v*b[k] for k,v in t)!=0 for t in core)
                row['enumerated']=2**len(active)
            break
        if status==z3.sat:
            row['class1']=''.join(k for k in bits if s.model()[bits[k]].as_long())
    return attempts

rng=random.Random(1472)
moves=[]
for _ in range(2):
    order=list(range(83)); rng.shuffle(order)
    move=list(range(83))
    for a,b in zip(order[::2],order[1::2]):move[a],move[b]=b,a
    moves.append(move)
letters=sorted(set(''.join(p for p,c in panels)))
heads=dict(zip(letters,rng.sample(range(83),len(letters))))
bits={k:rng.randrange(2) for k in letters}
plant=[]
for p,_ in panels:
    deck=list(range(83));rng.shuffle(deck)
    ct=[]
    for k in p:
        ct.append(deck[heads[k]])
        deck=[deck[i] for i in moves[bits[k]]]
    plant.append((p,ct))
_,checks=equations(plant,128)
assert all(sum(bits[k]*v for k,v in t)!=0 for t in checks)
result={'corpus_sha256':hashlib.sha256(raw).hexdigest(),'code_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'plant_key_sha256':hashlib.sha256(repr((heads,bits,moves,plant)).encode()).hexdigest(),'plant_full_checks':len(checks),'raw':{'E4':[1,119],'E1':[32,99]}}
for name,data in [('Mead',[panels[0]]),('Waite',[panels[1]]),('joint',panels),('rotate17',[(p[17:]+p[:17],c) for p,c in panels])]:
    result[name]=run(data)
    print(name,[(a['width'],a['status'],a.get('support')) for a in result[name]],flush=True)
(ROOT/'experiments/crib_two_involutions.json').write_text(json.dumps(result,indent=2))

