"""Independent complete-key replay; no producer or OR-Tools import."""
import hashlib,itertools,json,re
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]

def check_key(rows,key,codes=None):
    read=key['readout'];moves=key['permutations']
    assert len(read)==3 and all(len(r)==len(set(r))==37 for r in read)
    assert all(0<=c<83 for r in read for c in r)
    assert len(moves)==37 and all(sorted(p)==[0,1,2] for p in moves)
    inverses=[[p.index(s) for s in range(3)] for p in moves]
    total=0
    for name,row in rows.items():
        state=0;path=[state];decoded=[]
        # Unique next input is checked by direct table scanning.
        for c in row:
            candidates=[p for p in range(37) if read[state][p]==c]
            assert len(candidates)==1
            p=candidates[0];decoded.append(p);state=moves[p][state];path.append(state)
        if codes is not None:assert decoded==codes[name]
        # Backward physical replay checks each transition and readout using
        # independently inverted permutations from the final state.
        backward=[]
        for c,p in reversed(list(zip(row,decoded))):
            state=inverses[p][state]
            assert read[state][p]==c
            backward.append(state)
        assert state==0 and list(reversed(backward))+[path[-1]]==path
        total+=len(row)
    return total

def main():
    inp=json.loads((HERE/'inputs.json').read_bytes())
    corpus=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert corpus==inp['actual']['full'] and sum(map(len,corpus.values()))==1036
    old=json.loads((ROOT/'experiments/anchor_conditioned_isomorphs/controls.json').read_bytes())[0]
    assert old['seed']==759000 and old['full']==inp['control']['full']
    for n,row in corpus.items():
        control=old['full'][n]
        assert Counter(row)==Counter(control)
        assert Counter(zip(row,row[1:]))==Counter(zip(control,control[1:]))
        assert row[:4]==control[:4] and row[-1]==control[-1]
    plant=inp['plant'];assert check_key(plant['full'],plant,plant['plaintext_codes'])==1036
    assert set(c for row in plant['full'].values() for c in row)==set(range(83))
    assert all(all(a!=b for a,b in zip(row,row[1:])) for row in plant['full'].values())
    r=json.loads((HERE/'result.json').read_bytes())
    for p,h in r['hashes'].items():
        assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h,p
    receipts=[]
    for rec in r['records']:
        name=rec['name'];text=(HERE/(name+'.log')).read_text(encoding='utf-8')
        search=re.search(r'Starting search at ([0-9.]+)s with 16 workers',text)
        assert search
        assert 'num_search_workers: 16' in text
        sat=rec['status'] in ('OPTIMAL','FEASIBLE')
        if sat:
            assert check_key(inp[name]['full'],rec['key'],rec['codes'])==1036
            edges=rec['edges'];assert len(set(map(tuple,edges)))==len(edges)
            assert all(sum(e[0]==s for e in edges)<=37 and
                       sum(e[2]==s for e in edges)<=37 for s in range(3))
            assert len({(s,c) for s,c,t in edges})==len(edges)
            for s,c,t in edges:
                p=rec['key']['readout'][s].index(c)
                assert rec['key']['permutations'][p][s]==t
        receipts.append(dict(name=name,status=rec['status'],
            search_started_seconds=float(search[1]),
            complete_key_cells=1036 if sat else 0,
            branches=rec['branches'],conflicts=rec['conflicts']))
    out=dict(result_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
        checker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        receipts=receipts,native_infeasibility_independently_certified=False)
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))
    nd=json.loads((HERE/'no_double.json').read_bytes())
    for p,h in nd['hashes'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h
    assert len(set(nd['clique']))==4
    expected={frozenset(e) for e in itertools.combinations(nd['clique'],2)}
    found=set()
    for w in nd['pair_witnesses']:
        n,i,a,b=w['occurrence']
        assert corpus[n][i:i+2]==[a,b]
        assert set(w['pair'])=={a,b}
        found.add(frozenset([a,b]))
    assert found==expected and len(found)==6
    counts={}
    # Independent enumeration: -1 marks unavailable, rather than enumerate
    # domains and their complements as the producer does.
    for h in range(1,5):
        valid=[]
        for table in itertools.product(range(-1,h),repeat=h):
            if all(t==-1 for t in table):continue
            if any(t>=0 and table[t]!=-1 for t in table):continue
            images={t for t in table if t>=0}
            if h<=3:assert len(images)==1
            valid.append(table)
        counts[str(h)]=len(valid)
    assert counts==nd['allowed_partial_function_counts']
    example=nd['H4_nonconstant_example']
    assert len(set(example['images']))>1 and not set(example['images'])&set(example['domain'])
    (HERE/'no_double_audit.json').write_text(json.dumps(dict(
        no_double_sha256=hashlib.sha256((HERE/'no_double.json').read_bytes()).hexdigest(),
        checker_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        clique_pair_witnesses=6,partial_function_counts=counts,status='PASS'),indent=2)+'\n')
    print('PASS: six raw four-clique edges and independent exhaustive partial-function lemma')

if __name__=='__main__':main()
