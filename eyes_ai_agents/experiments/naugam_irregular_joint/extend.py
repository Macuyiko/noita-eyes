"""Compute the masks covered by the checked core when the opening cancels."""
from build import *
def main():
    ms=masks();universe=sorted(set.union(*map(set,ms)))
    # Variable layout is independently rebuilt by audit_formula.py.
    offset=83*7+83*82//2*7
    selectors=list(range(offset+1,offset+63))
    first_gate=offset+62+61+1
    inputs=list(range(first_gate,first_gate+len(universe)))
    neg=set()
    with (HERE/'core.cnf').open() as f:
        next(f)
        for line in f:
            fields=list(map(int,line.split()))
            if len(fields)==3 and -fields[0] in selectors and -fields[1] in inputs:
                neg.add((-fields[0],-fields[1]))
    allowed=[{p for p,v in zip(universe,inputs) if (s,v) not in neg} for s in selectors]
    assert all(set(m)<=a for m,a in zip(ms,allowed))
    previous=json.loads((ROOT/'experiments/naugam_irregular_openings/actual.json').read_text())
    prior={tuple(s['shape']):s['surviving_second'] for s in previous['results']}
    original={(tuple(s),q) for s,q in json.loads((PREV/'opening.json').read_text())['singleton']}
    covered=[];could_cancel=0
    for s,H in shapes():
        for q in prior[s]:
            transformed={(p-q)%83 for p in range(83) if H>>p&1}
            if 8 not in transformed:continue
            could_cancel+=1
            mask=next((i for i,a in enumerate(allowed) if transformed<=a),None)
            if mask is not None:covered.append((s,q,mask))
    assert original<={(s,q) for s,q,i in covered}
    report=dict(original_cases=len(original),eligible_by_slot8=could_cancel,covered_when_cancelling=covered,largest_superset=max(map(len,allowed)),negative_gate_clauses=len(neg))
    (HERE/'extended.json').write_text(json.dumps(report,separators=(',',':')))
    print(len(covered),could_cancel,report['largest_superset'],len(neg))
if __name__=='__main__':main()
