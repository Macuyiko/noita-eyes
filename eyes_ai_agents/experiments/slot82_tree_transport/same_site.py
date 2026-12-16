import ast
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

here=Path(__file__).resolve().parent
root=here.parents[1]
source=root/"data/corpus.json"
rows=json.loads(source.read_bytes())["full"]
allowed={2}
first=None
for length in range(1,84):
    if 0 in allowed:
        first=length
        break
    allowed={(a+b)%83 for a,b in product(allowed,(1,2,42))}
assert first==22
# Check the transport in literal left/right deck coordinates.
for read in range(83):
    left=list(range(83))
    right=left.copy()
    left=left[read:]+left[:read]
    right=right[read+1:]+right[:read+1]
    left.insert(41,left.pop(1))
    right.append(right.pop(2))
    for index,token in enumerate(left):
        site=(index+read+2)%83
        distance=(site-read)%83
        if distance==0 or 4<=distance<=79:
            assert right[index]==site
        offset=(token-read)%83
        shift=42 if offset==1 else 1 if 2<=offset<=41 else 2
        assert site==(token+shift)%83

def return_possible(length):
    return any((2+42*j+2*k+length-1-j-k)%83==0
               for j in range(length) for k in range(length-j))

assert not any(map(return_possible,range(1,first)))
assert return_possible(first)
positions=[(name,i,j) for name,row in rows.items()
           for i in range(1,len(row)) for j in range(i+1,min(len(row),i+22))
           if row[i]==row[j]]
assert len(positions)>68
tie_source=root/"experiments/finite_permutation_state/run.py"
window_source=root/"experiments/marker_policy_dependence/result.json"
windows=json.loads(window_source.read_bytes())["maximal"]
tree=ast.parse(tie_source.read_text(encoding="utf-8"))
tie_function=next(node for node in tree.body
                  if isinstance(node,ast.FunctionDef) and node.name=="ties")
namespace={}
exec(compile(ast.Module(body=[tie_function],type_ignores=[]),str(tie_source),"exec"),namespace)
prefix={(name,i):tuple(row[1:i+1])
        for name,row in rows.items() for i in range(1,len(row))}
conflicts={}
for gap,trim in product((11,12),(0,1)):
    parents={}

    def representative(node):
        while node in parents:
            node=parents[node]
        return node

    for group in namespace["ties"](windows,gap,trim):
        anchor=prefix[group[0]]
        for cell in group[1:]:
            a,b=representative(anchor),representative(prefix[cell])
            if a!=b:
                parents[b]=a
    conflicts[f"{gap}_{trim}"]=[
        (name,i,j) for name,i,j in positions
        if representative(prefix[name,i])==representative(prefix[name,j])]

paths=(source,tie_source,window_source,Path(__file__))
hashes={str(p.relative_to(root)):sha256(p.read_bytes()).hexdigest() for p in paths}
(here/"same_site.json").write_text(json.dumps(dict(first_relaxed_return=first,
    forced_distinct_read_sites=positions,conflicts=conflicts,hashes=hashes),indent=2)+"\n")
print("Earliest relaxed same-site repeat",first,"; forced distinctions",len(positions))
print("Conflicts by policy",{key:len(value) for key,value in conflicts.items()})
