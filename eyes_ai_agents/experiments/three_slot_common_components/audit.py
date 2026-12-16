from controls import *
def split(z,active):
    parts=[]
    for u in active:
        v={2*u+1,2*u+2,z[u]}
        taken=[s for s in parts if s & v]
        parts=[s for s in parts if not s & v]+[set.union(v,*taken)]
    return parts

def all_packs(sets):
    masks=[sum(1<<c for c in group) for group in sets]
    hist=[0]*20;examples={}
    def walk(start,used,idx):
        hist[len(idx)]+=1;examples[len(idx)]=idx[:]
        for i in range(start,len(masks)):
            if not used&masks[i]:walk(i+1,used|masks[i],idx+[i])
    walk(0,0,[])
    return {k:n for k,n in enumerate(hist) if n},[sets[i] for i in examples[max(examples)]]
def check_shapes():
    # Unordered child subtrees around a slot. Each actor has ordered head and tail subtrees.
    slots=[{()}];edges=[set()]
    for n in range(1,6):
        edges.append({(a,b) for i in range(n) for a in slots[i] for b in slots[n-1-i]})
        shapes=set()
        for k in range(1,n+1):
            for actor in edges[k]:
                for rest in slots[n-k]:
                    shapes.add(tuple(sorted((actor,)+rest)))
        slots.append(shapes)
    return [len(s) for s in slots]
def main():
    hist=json.loads((HERE/'loose.json').read_bytes());assert hist=={'1':[29,0],'2':[2757,197],'3':[176564,36210]}
    g2=[list(map(int,l.split())) for l in (HERE/'loose2.fits').read_text().splitlines()]
    g3=[list(map(int,l.split())) for l in (HERE/'loose3.fits').read_text().splitlines()]
    counts,largest=all_packs(g2)
    missing=sorted(set(range(83))-set(itertools.chain.from_iterable(g2+g3)))
    assert len(largest)==4 and missing
    shapes=check_shapes();assert shapes[1:]==[1,3,10,39,160]
    key=json.loads((ROOT/'experiments/three_slot_joint_partition/all_93.json').read_bytes());z=key['recipe']
    eligible=[u for u in range(41) if 2*u+1 in z and 2*u+2 in z]
    sizes={}
    for n in range(len(eligible)+1):
        for omit in itertools.combinations(eligible,n):
            parts=split(z,set(range(41))-set(omit))
            sizes[str(omit)]=sorted(len(g) for g in parts)
            assert sum(map(len,parts))==83
            assert (not omit) or min(map(len,parts))<=5
    rows=list(json.loads((ROOT/'data/corpus.json').read_bytes())['full'].values())
    assert all(len(set(itertools.chain.from_iterable(row[i:] for row in rows)))==83 for i in range(4))
    assert all(row[1:3]==[66,5] for row in rows)
    receipts={}
    for tag,num,physical_path in [('k4','counts.json','k4.logs'),('raw3k4','raw3k4counts.json','raw3k4.logs')]:
        lines=[list(map(int,l.split())) for l in (HERE/physical_path).read_text().splitlines()]
        assert len(lines)==48 and all(a==39 for a,b,c in lines)
        n=sum(b for a,b,c in lines);sol=sum(c for a,b,c in lines)
        rc=json.loads((HERE/num).read_bytes());counts4=rc['4'] if isinstance(rc,dict) else rc
        assert n==counts4[-1] and len((HERE/(tag+'.fits')).read_text().splitlines())==sol
        receipts[tag]=dict(candidate_sets=n,solutions=sol)
    control=json.loads((HERE/'controls.json').read_bytes())
    planted=[trace(control['chart'],w,control['deck']) for w in control['words']]
    assert [len(x) for x in planted]==[len(x) for x in rows] and len(set(itertools.chain.from_iterable(planted)))==83
    paths=[ROOT/'data/corpus.json',ROOT/'experiments/three_slot_joint_partition/all_93.json']+[HERE/v for v in ['sets.cpp','physical.cpp','generate.py','physical.py','sets','physical','controls.py','controls.json','counts.json','physical.json','origins.json','k4.logs','k4.fits','raw3k4counts.json','raw3k4.logs','raw3k4.fits','loose.py','loose_physical.cpp','loose_sets.cpp','loose.json','loose2.fits','loose3.fits','audit.py']]
    out=dict(shapes=shapes,checks=receipts,fixed_chart_sizes=sizes,loose_two_group_packs=counts,largest_two_group_pack=largest,
             missing_from_small_loose_groups=missing,hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    (HERE/'audit.json').write_text(json.dumps(out,indent=2));print(receipts,counts,missing)
if __name__=='__main__':main()
