"""Independent complete conjugacy-orbit audit, without necklace grouping."""
import hashlib
import itertools
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    tables=json.loads((HERE/'canonical_tables.json').read_text()); checks=[]
    for n in (5,9):
        generators=[(i,i+1) for i in range(2)]+[(i,i+1) for i in range(3,n-1)]
        covered=set(); representatives=[]; sizes=[]
        for p in itertools.permutations(range(n)):
            if p in covered: continue
            reached={p}; queue=[p]
            for current in queue:
                for a,b in generators:
                    swapped=list(current); swapped[a],swapped[b]=swapped[b],swapped[a]
                    q=tuple(b if x==a else a if x==b else x for x in swapped)
                    if q not in reached: reached.add(q); queue.append(q)
            assert not covered&reached; covered|=reached
            assert p==min(reached); representatives.append(list(p)); sizes.append(len(reached))
        assert representatives==tables[str(n)] and len(covered)==math.factorial(n)
        assert all((6*math.factorial(n-3))%size==0 for size in sizes)
        checks.append({'n':n,'all_actions':len(covered),'orbits':len(representatives),'orbit_sizes':sizes})
    prior=json.loads((ROOT/'experiments/triple_stutter_gauge/result.json').read_text())
    def type_of(p):
        seen=set(); lengths=[]
        for start in range(len(p)):
            if start in seen: continue
            x=start; length=0
            while x not in seen: seen.add(x); length+=1; x=p[x]
            lengths.append(length)
        return sorted(lengths)
    selected=[p for p in tables['9'] if type_of(p) in ([1,1,1,1,1,1,3],[1,1,1,1,1,4])]
    assert selected==[o['representative'] for o in prior['orbits']]
    out={'status':'PASS','checks':checks,'actual_selected_actions':9,'table_sha256':sha(HERE/'canonical_tables.json'),
         'prior_nine_cases_sha256':sha(ROOT/'experiments/triple_stutter_gauge/result.json'),'auditor_sha256':sha(Path(__file__))}
    (HERE/'table_audit.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({'status':'PASS','complete_orbits':[(c['n'],c['orbits'],c['all_actions']) for c in checks],'actual_cases':9}))


if __name__=='__main__': main()
