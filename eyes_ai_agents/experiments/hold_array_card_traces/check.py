import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = ROOT/'experiments/hold_array_all_sizes'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def digest(o):
    return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def forward_origins(pattern,n,m):
    L=n-m
    # At each current position, bitset of initial positions that can reach it.
    origins=[1 << r for r in range(n)]
    for emitted in pattern:
        nxt=[0]*n
        if emitted:
            for p in range(m):
                nxt[L+p] |= origins[p]
        else:
            for r in range(L):
                if m > 1 or r != 0:
                    nxt[(r-1)%L] |= origins[r]
            for p in range(m):
                if m > 1:
                    nxt[L+p] |= origins[L+p]
                nxt[(p-1)%L] |= origins[L+p]
        origins=nxt
    mask=0
    for r in origins:
        mask |= r
    return mask


def physical(key,m,word):
    n,L=len(key),len(key)-m
    positions=[key.index(x) for x in range(n)]
    out=[]
    for p in word:
        out.append(positions.index(p))
        swap={p:L+p,L+p:p}
        positions=[swap.get(r,r) for r in positions]
        positions=[(r-1)%L if r<L else r for r in positions]
    return out


def audit_certificate(domains,cert):
    if cert['status']=='REJECT_HALL':
        left=cert['left']
        assert len(set(left))==len(left)
        neighbors=sorted({r for x in left for r in domains[x]})
        assert neighbors==cert['neighbors'] and len(neighbors)<len(left)
    else:
        assert cert['status']=='RELAXATION_MATCHING'
        slots=cert['positions']
        assert sorted(slots)==list(range(len(domains)))
        assert all(r in domains[x] for x,r in enumerate(slots))


def main():
    saved=json.loads((HERE/'result.json').read_text(encoding='utf-8'))
    corpus=json.loads((ROOT/'data/corpus.json').read_text(encoding='utf-8'))
    prior=json.loads((PRIOR/'result.json').read_text(encoding='utf-8'))
    for path,field in [(ROOT/'data/corpus.json','corpus_sha256'),(PRIOR/'result.json','prior_result_sha256'),(PRIOR/'run.py','helper_sha256'),(HERE/'PLAN.md','plan_sha256'),(HERE/'run.py','producer_sha256')]:
        assert saved[field]==sha(path)
    checked=negative=0
    for n in range(2,8):
        for m in range(1,n//2+1):
            for length in range(7):
                possible={}
                # Concrete whole-deck replay for each distinguished card's
                # initial position; labels of other cards are immaterial.
                for word in itertools.product(range(m),repeat=length):
                    row=physical(list(range(n)),m,word)
                    for start in range(n):
                        bits=tuple(value==start for value in row)
                        possible[bits]=possible.get(bits,0)|(1<<start)
                for bits in itertools.product((False,True),repeat=length):
                    mask=forward_origins(bits,n,m)
                    assert mask==possible.get(bits,0)
                    checked+=1
                    negative+=not mask
    assert {'patterns':checked,'empty_patterns':negative}==saved['oracle']
    cases=[(c['h'],c['m']) for c in prior['cases'] if c['decision']['status']=='RELAXATION_MATCHING']
    assert [(c['h'],c['m']) for c in saved['cases']]==cases
    assert [(f['h'],f['m']) for f in saved['fixtures']]==cases
    fixture_cells=0
    for f in saved['fixtures']:
        key,m=f['key'],f['m']
        assert sorted(key)==list(range(83)) and digest(key)==f['key_sha256']
        for word,row in zip(f['words'],f['rows'],strict=True):
            assert physical(key,m,word)==row
            fixture_cells+=len(row)
            for x in range(83):
                assert forward_origins([v==x for v in row],83,m) >> key.index(x) & 1
    raw=[corpus['full'][name] for name in corpus['names']]
    assert sum(map(len,raw))==1036
    narrowed=[]
    for case in saved['cases']:
        h,m=case['h'],case['m']
        tables=[]
        for row in raw:
            tables.append([forward_origins([v==x for v in row[h:]],83,m) for x in range(83)])
        assert tables==case['panel_initial_masks']
        domains=[]
        for x in range(83):
            allowed=set(range(83))
            for panel in tables:
                allowed &= {r for r in range(83) if panel[x] >> r & 1}
            domains.append(sorted(allowed))
        assert domains==case['domains']
        audit_certificate(domains,case['decision'])
        old=next(c for c in prior['cases'] if c['h']==h and c['m']==m)
        assert all(set(new)<=set(old['domains'][x]) for x,new in enumerate(domains))
        narrowed.append({'h':h,'m':m,'removed_slots':sum(len(a)-len(b) for a,b in zip(old['domains'],domains)),'narrowed_cards':sum(a!=b for a,b in zip(old['domains'],domains))})
    assert len(saved['controls'])==16
    for control in saved['controls']:
        key=control['key']
        assert sorted(key)==list(range(83)) and digest(key)==control['key_sha256']
        mapped=[[key[x] for x in row] for row in raw]
        # Every corresponding binary input is literally identical, so forward
        # domains above transport exactly. Producer also recomputes all16cases.
        for case in saved['cases']:
            h=case['h']
            for original,renamed in zip(raw,mapped,strict=True):
                for x in range(83):
                    assert [v==x for v in original[h:]]==[v==key[x] for v in renamed[h:]]
            d=[None]*83
            for x in range(83):
                d[key[x]]=case['domains'][x]
            cert=dict(case['decision'])
            if cert['status']=='RELAXATION_MATCHING':
                slots=[None]*83
                for x in range(83):
                    slots[key[x]]=cert['positions'][x]
                cert['positions']=slots
            else:
                cert['left']=[key[x] for x in cert['left']]
            audit_certificate(d,cert)
    receipt={'status':'PASS','result_sha256':sha(HERE/'result.json'),'checker_sha256':sha(Path(__file__)),
             'tiny_patterns':checked,'tiny_empty_patterns':negative,'fixture_cells':fixture_cells,
             'narrowed':narrowed,'remaining_cases':len(saved['cases'])}
    (HERE/'check.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(receipt))


if __name__=='__main__':
    main()
