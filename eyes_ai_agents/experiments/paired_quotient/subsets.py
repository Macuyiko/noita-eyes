import importlib.util
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('quotient_core',HERE/'run.py')
core=importlib.util.module_from_spec(spec);spec.loader.exec_module(core)

def main():
    source=core.ROOT/'data/corpus.json'
    rows=json.loads(source.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    results=[]
    for trim in (0,1):
        maps=[dict(zip(rows[a][s+trim:s+n],rows[b][t+trim:t+n],strict=True))
              for a,s,b,t,n in core.WINDOWS]
        for mask in range(8):
            selected=[j for j in range(3) if mask>>j&1]+[3]
            ops=[maps[j] for j in selected]
            paths=core.component_paths(ops,51)
            fixed=sorted(i for i,v in maps[3].items() if i==v and i in paths)
            assert maps[3][51]==26 and maps[3][26]==20
            record=dict(trim=trim,windows=selected,component=sorted(paths),fixed=fixed,
                        block_fixed_lower=(len(fixed)+1)//2,
                        cyclic_excluded=bool(fixed),dihedral_excluded=len(fixed)>=5,
                        paths={str(x):paths[x] for x in fixed})
            # Independent edge-set closure, not the stored path traversal.
            reached={51}
            while True:
                expanded=reached|{x for op in ops for a,b in op.items()
                                  if a in reached or b in reached for x in (a,b)}
                if expanded==reached:
                    break
                reached=expanded
            assert reached==set(paths)
            for label,path in record['paths'].items():
                current=51
                for a,b,j,sign in path:
                    assert current==a
                    assert ops[j].get(a)==b if sign==1 else ops[j].get(b)==a
                    current=b
                assert current==int(label)
            results.append(record)
            print(trim,selected,len(paths),len(fixed),record['cyclic_excluded'],record['dihedral_excluded'])
    paths=[source,HERE/'run.py',HERE/'SUBSET_PLAN.md',Path(__file__)]
    output=dict(hashes={str(p.relative_to(core.ROOT)):core.digest(p) for p in paths},
                results=results,independent_membership_and_path_checks=True)
    (HERE/'subsets.json').write_text(json.dumps(output,indent=2)+'\n')

if __name__=='__main__':
    main()
