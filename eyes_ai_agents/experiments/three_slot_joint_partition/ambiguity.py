from pathlib import Path
import collections,itertools,json,math,hashlib
HERE=Path(__file__).resolve().parent
def main():
    record=json.loads((HERE/'all_93.json').read_bytes())
    z=record['recipe'];panels=record['panels']
    anchor=['E2','E4','E5','W4'];free=[p for p in panels if p not in anchor]
    observed=set().union(*(set(panels[p]['word']) for p in anchor))
    leaves=collections.defaultdict(list)
    for u,s in enumerate(z):
        if 2*u+1 not in z and 2*u+2 not in z:leaves[s].append(u)
    groups=[group for group in leaves.values() if len(group)>1]
    variants={p:set() for p in free};same_set={p:set() for p in free}
    raw=json.loads((HERE.parents[1]/'data/corpus.json').read_bytes())['full']
    for images in itertools.product(*(itertools.permutations(g) for g in groups)):
        perm=list(range(41))
        for group,img in zip(groups,images):
            for src,dst in zip(group,img):perm[src]=dst
        slots=[0]+[v for dst in perm for v in (2*dst+1,2*dst+2)]
        assert all(z[perm[u]]==slots[z[u]] for u in range(41))
        for p in free:
            w=panels[p]['word'];d=panels[p]['deck'];dest=[None]*83
            for i,q in enumerate(slots):dest[q]=d[i]
            transformed=[perm[u] for u in w]
            # Strip unanchored names so distinct signatures certify a real difference.
            sig=bytes(v if v in observed else 255 for v in transformed)
            if set(w)==set(transformed):same_set[p].add(sig)
            if sig in variants[p]:continue
            variants[p].add(sig)
            for c,u in zip(raw[p],transformed,strict=True):
                h,t,s=2*u+1,2*u+2,z[u];assert dest[h]==c
                dest[h],dest[t],dest[s]=dest[s],dest[h],dest[t]
    counts={p:len(v) for p,v in variants.items()}
    out=dict(leaf_groups=groups,fixed_panels=anchor,fixed_codes=sorted(observed),options=counts,
             inequivalent_global_patterns_at_least=math.prod(counts.values()),
             fixed_37_options={p:len(v) for p,v in same_set.items()},
             fixed_37_patterns_at_least=math.prod(len(v) for v in same_set.values()),
             witness_sha256=hashlib.sha256((HERE/'all_93.json').read_bytes()).hexdigest())
    (HERE/'ambiguity.json').write_text(json.dumps(out,indent=2));print(counts,math.prod(counts.values()))
if __name__=='__main__':main()

