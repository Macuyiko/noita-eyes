from functools import lru_cache
from itertools import combinations
import subprocess
from local import HERE,ROOT,groups,json


def search(trace, size, cap, prefix, limit=5):
    blocks=groups(trace)
    combinations_list=[part for n in range(1,size+1) for part in combinations(range(len(blocks)),n)]
    lines=[]
    for which,part in enumerate(combinations_list):
        indices=set().union(*(blocks[i] for i in part))
        selected=[(i%35,c) for i,c in enumerate(trace) if i%35 in indices]
        lines.append(' '.join(map(str,[which,len(selected),min(limit,len(indices)),cap]+[v for pair in selected for v in pair])))
    proc=subprocess.run(['docker','run','--rm','-i','--entrypoint','/case/cluster','-v',str(HERE)+':/case','eyes-kissat-proof-n859'],
                        input='\n'.join(lines)+'\n',text=True,capture_output=True,check=True)
    fits={}
    capped=0
    for line in proc.stdout.splitlines():
        idx,nodes,k,*w=map(int,line.split())
        capped+=int(not k and nodes>=cap)
        if k:
            mask=sum(1<<i for i in combinations_list[idx])
            fits[mask]=(w[:k],w[k:])
    assert len(proc.stdout.splitlines())==len(lines)
    by_bit={i:[a for a in fits if a>>i & 1] for i in range(len(blocks))}
    @lru_cache(None)
    def cover(mask):
        if not mask:return (0,())
        opts=min(([sub for sub in by_bit[i] if sub&mask==sub] for i in range(len(blocks)) if mask>>i & 1),key=len)
        best=(1000,())
        for sub in opts:
            cost,tail=cover(mask^sub)
            best=min(best,(cost+len(fits[sub][0]),(sub,)+tail))
        return best
    cost,selected=cover((1<<len(blocks))-1)
    print(prefix,'fit clusters',len(fits),'capped',capped,'cover',cost,selected,flush=True)
    result=dict(groups=blocks,successful=len(fits),tested=len(lines),capped=capped,
                isolated=[sum(1 for m in fits if m>>i&1) for i in range(len(blocks))],cover=selected)
    if selected and cost+((len(selected)-1+1)//2)<=41:
        recipe=[0]*41
        period=[None]*35
        offset=0
        for block_index,mask in enumerate(selected):
            local,word=fits[mask]
            root=0 if block_index==0 else 2*cost+block_index
            for u,z in enumerate(local):
                recipe[offset+u]=2*offset+z if z else root
            for i,u in enumerate(word):
                if u>=0:period[i]=u+offset
            offset+=len(local)
        assert None not in period
        anchor=period+period[:30]
        deck=list(range(83))
        labels={}
        for u,c in zip(anchor,trace,strict=True):
            h,t,z=2*u+1,2*u+2,recipe[u]
            assert labels.setdefault(deck[h],c)==c
            deck[t],deck[z],deck[h]=deck[h],deck[t],deck[z]
        assert len(set(labels.values()))==len(labels)
        labels.update(zip(sorted(set(range(83))-labels.keys()),sorted(set(range(83))-set(labels.values())),strict=True))
        result.update(recipe=recipe,word=anchor,deck=[labels[j] for j in range(83)])
    (HERE/(prefix+'.json')).write_text(json.dumps(result,indent=2))
    return result

if __name__=='__main__':
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    search(rows['E2'][41:106],3,300000,'eyes')
