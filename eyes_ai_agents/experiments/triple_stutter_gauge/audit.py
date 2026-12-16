from collections import defaultdict
import hashlib
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def necklace(p):
    moved=[i for i,x in enumerate(p) if i!=x]; assert len(moved) in (3,4)
    current=min(moved); cycle=[]
    while current not in cycle: cycle.append(current); current=p[current]
    assert set(cycle)==set(moved) and current==cycle[0]
    bits=tuple(int(c<3) for c in cycle)
    return len(moved),min(bits[i:]+bits[:i] for i in range(len(bits)))


def main():
    result=json.loads((HERE/'result.json').read_text()); assert result['status']=='COMPLETE'
    for path,digest in result['hashes'].items(): assert sha(ROOT/path)==digest
    classes=defaultdict(set)
    # Enumerate by all9! permutations, independently of support/cycle generation.
    for p in itertools.permutations(range(9)):
        moved=[i for i,x in enumerate(p) if i!=x]
        if len(moved) not in (3,4): continue
        x=moved[0]; cycle=[]
        while x not in cycle: cycle.append(x); x=p[x]
        if len(cycle)==len(moved): classes[necklace(p)].add(p)
    assert len(classes)==9 and sum(map(len,classes.values()))==924
    seen=set(); checks=[]
    for orbit in result['orbits']:
        p=tuple(orbit['representative']); members={tuple(m) for m in orbit['members']}
        key=necklace(p); assert members==classes[key] and p==min(members)
        assert not seen&members; seen|=members
        conjugates=set(); stabilizers=0
        for front in itertools.permutations(range(3)):
            for tail in itertools.permutations(range(3,9)):
                h=front+tail; q=[None]*9
                for c in range(9): q[h[c]]=h[p[c]]
                q=tuple(q); conjugates.add(q); stabilizers+=q==p
        assert conjugates==members and len(members)==orbit['size'] and stabilizers==orbit['stabilizer_size']
        assert len(members)*stabilizers==4320
        checks.append({'moved_cards':key[0],'root_necklace':key[1],'orbit_size':len(members),'stabilizer':stabilizers})
    assert len(seen)==result['actions']==924
    out={'status':'PASS','all_actions':924,'canonical_relative_actions':9,'checks':checks,
         'result_sha256':sha(HERE/'result.json'),'auditor_sha256':sha(Path(__file__))}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))


if __name__=='__main__': main()
