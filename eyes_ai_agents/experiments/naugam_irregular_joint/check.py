from collections import Counter
from audit_formula import audit
from build import HERE,ROOT,sha,json,plant,masks
def main():
    data=json.loads((ROOT/'data/corpus.json').read_text())
    rows=[data['full'][k] for k in data['names']]
    key,words,plantrows=plant(masks(),list(map(len,rows)))
    with (HERE/'control.log').open() as f:
        model=[int(x) for line in f if line.startswith('v ') for x in line[2:].split()]
    assigned={i for i in model if i>0}
    recovered=[sum(1<<i for i in range(7) if 1+p*7+i in assigned) for p in range(83)]
    assert sorted(recovered)==list(range(83))
    used=set();decoded=[]
    for row in plantrows:
        deck=recovered.copy();word=[]
        for c in row:
            h=deck.index(c);used.add(h);word.append(h)
            j=(h+33)%83;deck[h],deck[j]=deck[j],deck[h];deck=deck[-8:]+deck[:-8]
        decoded.append(word)
        assert word[1:3]==[0,8]
    assert any(used<=set(m) for m in masks())
    # Consume the retained clauses in their original order, assigning the earliest
    # identical original clause when duplicate byte-identical clauses exist.
    with (HERE/'core.cnf').open() as f:
        total=int(next(f).split()[3]);lines=iter(f);target=[None]
        def advance():
            row=next(lines,None);target[0]=tuple(map(int,row.split()[:-1])) if row else None
        advance();groups=Counter()
        def see(stage,lits):
            if lits==target[0]:
                groups[stage]+=1
                advance()
        audit(see)
        assert target[0] is None and sum(groups.values())==total
    longest={n:max((i+1 for n2,i in groups if n2==n),default=0) for n in data['names']}
    proof=(HERE/'proof.log').read_text(encoding='utf-16' if (HERE/'proof.log').read_bytes()[:2]==b'\xff\xfe' else 'utf8')
    assert proof.count('s VERIFIED')==2
    check=(HERE/'coreverified.log').read_bytes()
    assert 's VERIFIED' in check.decode('utf-16' if check[:2]==b'\xff\xfe' else 'utf8')
    report=dict(core_original_clauses=total,core_shape_clauses=groups['shape',-1],prefix_lengths=longest,
        planted_exact_root=recovered==key,planted_exact_words=words==decoded,planted_replayed=sum(map(len,decoded)),
        corpus_sha256=sha(ROOT/'data/corpus.json'),hashes={f:sha(HERE/f) for f in ['build.py','audit_formula.py','check.py','inputs.json','actual_status.json','control_status.json','actual.lrat','core.cnf','core_new.lrat','coreverified.log']})
    (HERE/'audit.json').write_text(json.dumps(report,indent=2));print(report['prefix_lengths'],report['core_shape_clauses'],report['planted_exact_root'],report['planted_exact_words'])
if __name__=='__main__':main()
