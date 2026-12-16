import hashlib,itertools,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
PN=['E1','W1','E2'];LIMIT=1_000_000
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()

def constraints(row):
    out=[]
    for i in range(1,len(row)):
        for j in range(i+1,len(row)):
            if row[i-1]==row[j-1]:out.append((i-1,j-1,row[i]==row[j]))
    return sorted(out,key=lambda t:(not t[2],t[0],t[1]))

def local_ok(source,start,cs):return all((source[start+i]==source[start+j])==equal for i,j,equal in cs)

def merge(row,text,forward,inverse):
    f=dict(forward);d=dict(inverse)
    for previous,current,ch in zip(row,row[1:],text,strict=False):
        a=(previous,ch);b=(previous,current)
        if a in f and f[a]!=current or b in d and d[b]!=ch:return None
        f[a]=current;d[b]=ch
    return f,d

def scan(rows,pool,limit=LIMIT):
    minimum=min(len(rows[n])-1 for n in PN);depths={}
    for a,b in itertools.combinations(PN,2):
        depths[a+'/'+b]=next(i for i,(x,y) in enumerate(zip(rows[a][2:],rows[b][2:])) if x!=y)
    assert len(set(depths.values()))==1;depth=next(iter(depths.values()))
    local={n:constraints(rows[n]) for n in PN};forks=[]
    for field,text in sorted(pool.items()):
        order=sorted(range(max(0,len(text)-minimum+1)),key=lambda s:text[s+1:s+2+depth])
        for prefix,it in itertools.groupby(order,key=lambda s:text[s+1:s+1+depth]):
            starts=sorted(it)
            if len({text[s+1+depth] for s in starts})<3:continue
            domains={n:[s for s in starts if len(text)-s>=len(rows[n])-1 and local_ok(text,s,local[n])] for n in PN}
            forks.append(dict(field=field,prefix=prefix,starts=starts,domains=domains))
    nodes=0;unknown=False;found=None
    for group in forks:
        text=pool[group['field']]
        def visit(i,used,f,d,chosen):
            nonlocal nodes,unknown
            if i==3:return dict(field=group['field'],starts=chosen,partial_table=[[prev,ch,curr] for (prev,ch),curr in sorted(f.items())])
            name=PN[i]
            for start in group['domains'][name]:
                ch=text[start+1+depth]
                if ch in used:continue
                if nodes>=limit:unknown=True;return None
                nodes+=1;state=merge(rows[name],text[start:start+len(rows[name])-1],f,d)
                if state is not None:
                    result=visit(i+1,used|{ch},*state,dict(chosen,**{name:start}))
                    if result is not None:return result
                    if unknown:return None
            return None
        found=visit(0,set(),{}, {},{})
        if found is not None or unknown:break
    if found is not None:found['partial_table_sha256']=sha(canonical(found['partial_table']))
    return dict(depth=depth,constraints={n:[list(t) for t in cs] for n,cs in local.items()},forks=forks,join_nodes=nodes,node_limit=limit,status='P_TRIPLE_COMPATIBLE' if found else 'UNKNOWN_NODE_CAP' if unknown else 'NO_P_TRIPLE',witness=found)

def preflight():
    keys=list(itertools.product(*[list(itertools.permutations([c for c in range(3) if c!=p])) for p in range(3)]));count=0
    for row in itertools.product(range(3),repeat=5):
        if any(a==b for a,b in zip(row,row[1:])):continue
        cs=constraints(row)
        for text in itertools.product(range(2),repeat=4):
            oracle=any(all(key[row[i]][text[i]]==row[i+1] for i in range(4)) for key in keys)
            assert local_ok(text,0,cs)==oracle;count+=1
    assert count==768;return count

def plants(lengths):
    out=[]
    for alphabet in ['abcdefghijklmnopqrstuvwxyz0123456789 ','ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 ']:
        size=len(alphabet);seed=270000+size;rng=random.Random(seed);common=''.join(rng.choice(alphabet) for _ in range(23));texts={}
        for i,(name,length) in enumerate(lengths.items()):
            prefix=alphabet[PN.index(name)]+common+alphabet[PN.index(name)+3] if name in PN else ''
            texts[name]=prefix+''.join(rng.choice(alphabet) for _ in range(length-1-len(prefix)))
        key=[]
        for previous in range(83):
            row=[c for c in range(83) if c!=previous];rng.shuffle(row);key.append(row)
        for i,name in enumerate(PN):
            at=key[i].index(66);key[i][i],key[i][at]=key[i][at],key[i][i]
        raw={}
        for i,(name,text) in enumerate(texts.items()):
            header=PN.index(name) if name in PN else 10+i;row=[header]
            for ch in text:row.append(key[row[-1]][alphabet.index(ch)])
            raw[name]=row
        assert sum(map(len,raw.values()))==1036
        # Supply a joined source with all P passages; the actual collection is
        # one continuous field. The true triple must survive even if the
        # relaxation picks a different assignment.
        joined=''.join(texts[n] for n in PN);starts={};at=0
        for n in PN:starts[n]=at;at+=len(texts[n])
        pool={'joined':joined};result=scan(raw,pool);assert result['status']=='P_TRIPLE_COMPATIBLE'
        group=next(g for g in result['forks'] if g['prefix']==common)
        assert all(starts[n] in group['domains'][n] for n in PN)
        f,d={},{}
        for n in PN:state=merge(raw[n],texts[n],f,d);assert state is not None;f,d=state
        at=starts['E2']+24;lost=joined[:at]+alphabet[3]+joined[at+1:]
        branch_lost=scan(raw,{'joined':lost});assert branch_lost['status']=='NO_P_TRIPLE'
        # A separate duplicate-only source must not supply a three-way fork.
        duplicate=scan(raw,{'copy':texts['E1']*3});assert duplicate['status']=='NO_P_TRIPLE'
        out.append(dict(size=size,seed=seed,alphabet=alphabet,key=key,raw=raw,texts=texts,pool=pool,true_starts=starts,result=result,branch_lost_source=lost,branch_lost=branch_lost,duplicate=duplicate,input_sha256=sha(canonical(pool)),key_sha256=sha(canonical(key))))
    return out

def main():
    tiny=preflight();cp=R/'data/corpus.json';raw=cp.read_bytes();assert sha(raw)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    rows=json.loads(raw)['full'];assert sum(map(len,rows.values()))==1036
    calibration=plants({n:len(row) for n,row in rows.items()})
    permutation=list(range(83));random.Random(270001).shuffle(permutation)
    renamed={n:[permutation[c] for c in row] for n,row in rows.items()}
    assert all(constraints(rows[n])==constraints(renamed[n]) for n in rows)
    def cross(a,b):return [(i-1,j-1,a[i]==b[j]) for i in range(1,len(a)) for j in range(1,len(b)) if a[i-1]==b[j-1]]
    assert all(cross(rows[a],rows[b])==cross(renamed[a],renamed[b]) for a,b in itertools.combinations(PN,2))
    cases={};deps=[cp,Path(__file__),P/'PLAN.md',P.parent/'lumikki_rank_source/raw_collection.txt']
    assert sha(deps[-1].read_bytes())=='b386d3d4aefce523a7e35f6401dce9441b0c4825234516b0d1bbeb3b2ab6bab2'
    for mode in ['fi_letters','fi_space']:
        path=P.parent/'lumikki_rank_source'/(mode+'.normalized.txt');deps.append(path);text=path.read_text(encoding='utf-8');cases[mode]=scan(rows,{'collection':text})
    result=dict(dependencies={str(p.relative_to(R)):sha(p.read_bytes()) for p in deps},tiny_cases=tiny,plants=calibration,renaming=permutation,cases=cases,coordinate_system='raw zero-based header-inclusive; source body start aligns to raw1; source23commonprefix begins start+1 and aligns raw2')
    (P/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({mode:dict(status=c['status'],forks=len(c['forks']),local_domains={n:sum(len(g['domains'][n]) for g in c['forks']) for n in PN},join_nodes=c['join_nodes'],witness=c['witness']) for mode,c in cases.items()},ensure_ascii=False))
if __name__=='__main__':main()
