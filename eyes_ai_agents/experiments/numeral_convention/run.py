import hashlib
import itertools
import json
import sys
from pathlib import Path

P=Path(__file__).resolve().parent
ROOT=P.parent.parent
sys.path.insert(0,str(ROOT))
import eyes
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
PERMS=list(itertools.permutations(range(3)))
DIGITS=list(itertools.permutations(range(5)))

def candidates():
    return ((d,u,v) for d in DIGITS for u in PERMS for v in PERMS)

def value(record,key):
    _,_,digits,o=record
    d,u,v=key
    a=u if o==0 else v
    return 25*d[digits[a[0]]]+5*d[digits[a[1]]]+d[digits[a[2]]]

def compatible(records,key):
    return all(value(x,key)<83 for x in records)

def solve(train,test):
    frozen=[k for k in candidates() if compatible(train,k)]
    return frozen,[k for k in frozen if compatible(test,k)]

def main():
    cp=ROOT/'data/corpus.json'
    assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    c=json.loads(cp.read_text())['full'];raw,coords=eyes.parse_transcription()
    assert c==raw and sum(map(len,c.values()))==1036
    records=[]
    for name in eyes.NAMES:
        for i,n in enumerate(c[name]):
            xyz=coords[name][i]
            o=int(xyz[0][0]>xyz[2][0])
            records.append((name,i,(n//25,(n//5)%5,n%5),o))
    train=[x for x in records if x[0] in eyes.NAMES[:3]]
    test=[x for x in records if x[0] not in eyes.NAMES[:3]]
    frozen,passed=solve(train,test)
    failures=[]
    for k in frozen:
        fail=next((dict(panel=x[0],position=x[1],value=value(x,k)) for x in test if value(x,k)>=83),None)
        failures.append(dict(key=k,first_failure=fail))
    # Global raw-glyph renaming, retaining every coordinate/repetition.
    g=(2,4,1,0,3)
    renamed=[(a,i,tuple(g[z] for z in d),o) for a,i,d,o in records]
    rf,rp=solve(renamed[:len(train)],renamed[len(train):])
    def transport(key):
        d,u,v=key
        moved=[None]*5
        for i in range(5):moved[g[i]]=d[i]
        return tuple(moved),u,v
    assert set(rf)==set(map(transport,frozen)) and set(rp)==set(map(transport,passed))
    # Full alphabets in each orientation; create hidden raw inputs by inverse key.
    planted=((3,0,4,1,2),(2,0,1),(1,2,0))
    inv={z:i for i,z in enumerate(planted[0])}
    plant=[]
    for o in (0,1):
        for n in range(83):
            observed=[None]*3
            for j,z in enumerate((n//25,n//5%5,n%5)):observed[planted[1+o][j]]=inv[z]
            plant.append(('plant',n,tuple(observed),o))
    pf,pp=solve(plant,[])
    assert pp==[planted]
    negative=[('negative',n,(n//25,n//5%5,n%5),0) for n in range(84)]
    nf,np=solve(negative,[])
    assert nf==np==[]
    result=dict(input_sha256=sha(cp),code_sha256=sha(Path(__file__)),plan_sha256=sha(P/'PLAN.md'),
                coordinate_code_sha256=sha(ROOT/'eyes.py'),coordinate_raw_sha256=sha(ROOT/'data/raw/messages.txt'),
                candidates=4320,train_count=len(train),test_count=len(test),
                frozen=frozen,passed=passed,failures=failures,
                outputs=[dict(key=k,values=[value(x,k) for x in records]) for k in passed],
                invariance='PASS',planted=planted,plant_survivors=pp,negative_survivors=np,
                orientations={name:[x[3] for x in records if x[0]==name] for name in eyes.NAMES})
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(train=len(train),test=len(test),frozen=frozen,passed=passed,plant=pp)))

if __name__=='__main__':main()
