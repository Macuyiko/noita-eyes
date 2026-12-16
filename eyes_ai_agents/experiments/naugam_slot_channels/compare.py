import importlib.util
import json
from encode import HERE,ROOT,build,sha

def main():
    path=ROOT/'experiments/naugam_slot_bits/encode.py'
    spec=importlib.util.spec_from_file_location('frozen_N855_encoder',path); old=importlib.util.module_from_spec(spec); spec.loader.exec_module(old)
    pre=json.loads((HERE/'preflight.json').read_bytes()); previous=json.loads((ROOT/'experiments/naugam_slot_bits/preflight.json').read_bytes())
    assert [c['valid_keys']for c in pre['cases']]==[c['valid_keys']for c in previous['cases']]
    cases=[('tiny'+str(c['case']),c['fixture']['rows'],c['fixture']['parameter'])for c in pre['cases']]
    sources=json.loads((ROOT/'experiments/naugam_flow29/controls.json').read_bytes())
    cases += [('source'+str(i),source['train'],[29,12,2,14])for i,source in enumerate(sources)]
    reports=[]
    for name,rows,param in cases:
        base,bs=old.build(rows,param); current,cs=build(rows,param); added=cs['channel_clause_indices']; select=set(added)
        assert added==sorted(select) and [c for i,c in enumerate(current.clauses)if i not in select]==base.clauses
        for key in ['root','heads','states','edges','paths','operations','variables','rows','parameter','width']:assert cs[key]==bs[key],(name,key)
        p,d,s,k=param; expected=[]
        for e,(parent,c,child) in enumerate(cs['edges']):
            for state,shift,include_forward in [(cs['states'][parent],0,False),(cs['states'][child],(d+s)%p,True)]:
                positions={((h+shift)%p):v for h,v in enumerate(cs['heads'][e])}
                for pos in range(p):
                    code_not_equal=tuple(-v if c>>j&1 else v for j,v in enumerate(state[pos]))
                    if pos in positions:
                        h=positions[pos]; expected.append((h,*code_not_equal))
                        if include_forward:
                            expected.extend((-h,v if c>>j&1 else -v)for j,v in enumerate(state[pos]))
                    else:expected.append(code_not_equal)
        assert expected==[current.clauses[i]for i in added]
        assert len(added)==len(cs['edges'])*(2*p+k*cs['width'])
        reports.append(dict(name=name,base_clauses=len(base.clauses),extra_clauses=len(added),clauses=len(current.clauses),variables=current.n,base_exactly_unchanged=True))
    result=dict(status='PASS',cases=reports,hashes={str(p.relative_to(ROOT)):sha(p)for p in [HERE/'encode.py',HERE/'compare.py',path,HERE/'preflight.json']})
    (HERE/'comparison.json').write_text(json.dumps(result,indent=2)+'\n'); print(result,flush=True)

if __name__=='__main__':main()
