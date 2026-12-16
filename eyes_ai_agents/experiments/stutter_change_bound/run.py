import hashlib,itertools,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def consistent(a,b):
    return len(set(zip(a,b)))==len(set(a))==len(set(b))
def analyse(a,b,start):
    n=len(a);conflicts=[]
    for i in range(n):
        for j in range(i+1,n):
            if (a[i]==a[j])!=(b[i]==b[j]):conflicts.append({'cells':[start+i,start+j],'interval':[start+i+1,start+j+1],'values':[[a[i],b[i]],[a[j],b[j]]]})
    cuts=[];packed=[]
    for c in sorted(conflicts,key=lambda c:(c['interval'][1],c['interval'][0],c['cells'])):
        left,right=c['interval']
        if not cuts or cuts[-1]<left:cuts.append(right-1);packed.append(c)
    valid=[[False]*(n+1) for _ in range(n)]
    for l in range(n):
        for r in range(l+1,n+1):valid[l][r]=consistent(a[l:r],b[l:r])
    best=[n+1]*(n+1);ways=[0]*(n+1);best[0]=-1;ways[0]=1
    for r in range(1,n+1):
        for l in range(r):
            if valid[l][r]:
                value=best[l]+1
                if value<best[r]:best[r]=value;ways[r]=ways[l]
                elif value==best[r]:ways[r]+=ways[l]
    back=[n+1]*(n+1);back[n]=-1
    for l in range(n-1,-1,-1):back[l]=min(back[r]+1 for r in range(l+1,n+1) if valid[l][r])
    possible=[];mandatory=[]
    # Count all shortest paths through a possible segment boundary.
    suffixways=[0]*(n+1);suffixways[n]=1
    for l in range(n-1,-1,-1):suffixways[l]=sum(suffixways[r] for r in range(l+1,n+1) if valid[l][r] and back[l]==back[r]+1)
    for x in range(1,n):
        if best[x]+1+back[x]==best[n]:
            possible.append(start+x)
            if ways[x]*suffixways[x]==ways[n]:mandatory.append(start+x)
    assert best[n]==len(cuts)==len(packed)
    return {'interval':[start,start+n],'minimum_changes':len(cuts),'cuts':cuts,'packed_conflicts':packed,'conflicts':conflicts,'optimal_cut_sets':ways[n],'possible_optimal_cuts':possible,'mandatory_optimal_cuts':mandatory}
def encode(plain,key):
    n=len(key[0]);deck=list(range(n));out=[]
    for p in plain:deck=[deck[i] for i in key[p]];out.append(deck[0])
    return out
def main():
    tiny=0
    for length in range(1,7):
        for a in itertools.product(range(2),repeat=length):
            for b in itertools.product(range(2),repeat=length):
                x=analyse(a,b,0);brute=[]
                for mask in range(1<<(length-1)):
                    cuts=[i for i in range(1,length) if mask>>(i-1)&1];bounds=[0]+cuts+[length]
                    if all(consistent(a[l:r],b[l:r]) for l,r in zip(bounds,bounds[1:])):brute.append(cuts)
                minimum=min(map(len,brute));optimal=[c for c in brute if len(c)==minimum]
                assert x['minimum_changes']==minimum and x['optimal_cut_sets']==len(optimal)
                assert x['possible_optimal_cuts']==sorted(set(v for c in optimal for v in c))
                assert x['mandatory_optimal_cuts']==sorted(set.intersection(*(set(c) for c in optimal)))
                tiny+=1
    key=[[1,2,0],[2,0,1]];pa=[0]*8;pb=[0]*4+[1]+[0]*3
    ca=[0]+encode(pa,key);cb=[0]+encode(pb,key);one=analyse(ca,cb,0)
    assert one['minimum_changes']==1 and 5 in one['possible_optimal_cuts']
    rows=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,rows.values()))==1036
    plants=[]
    for case in range(12):
        rng=random.Random(335001+case);heads=rng.sample(range(1,83),37);key=[]
        for h in heads:
            tail=[v for v in range(83) if v!=h];rng.shuffle(tail);key.append([h]+tail)
        plain={name:[rng.randrange(37) for _ in row] for name,row in rows.items()}
        plain['W1'][:99]=plain['E1'][:]
        for t in [33,50,70,90]:plain['W1'][t]=(plain['W1'][t]+1)%37
        raw={name:encode(p,key) for name,p in plain.items()}
        tests=[analyse(raw['E1'][s:99],raw['W1'][s:99],s) for s in [0,1]]
        assert all(x['minimum_changes']<=4 for x in tests)
        plants.append({'key':key,'key_sha256':digest(key),'plaintext':plain,'raw':raw,'input_sha256':digest(raw),'tests':tests})
    actual=[analyse(rows['E1'][s:99],rows['W1'][s:99],s) for s in [0,1]]
    ci=json.loads((ROOT/'experiments/omission_actual/inputs.json').read_text());control=dict(zip(rows,next(c['full'] for c in ci['cases'] if c['name']=='control')))
    ctrl=[analyse(control['E1'][s:99],control['W1'][s:99],s) for s in [0,1]]
    renames=[]
    for i in range(16):
        perm=list(range(83));random.Random(335100+i).shuffle(perm);new={name:[perm[c] for c in row] for name,row in rows.items()}
        tests=[analyse(new['E1'][s:99],new['W1'][s:99],s) for s in [0,1]]
        assert all(x['minimum_changes']==y['minimum_changes'] and x['cuts']==y['cuts'] for x,y in zip(actual,tests))
        renames.append({'key':perm,'tests':tests})
    deps=[ROOT/'data/corpus.json',P/'PLAN.md',Path(__file__),ROOT/'experiments/omission_actual/inputs.json']
    report={'hashes':{str(p.relative_to(ROOT)):sha(p) for p in deps},'tiny_oracles':tiny,'one_change':{'key':key if False else [[1,2,0],[2,0,1]],'plaintext':[pa,pb],'raw':[ca,cb],'result':one},'plants':plants,'actual':actual,'control':ctrl,'renamings':renames}
    (P/'result.json').write_text(json.dumps(report,indent=2)+'\n')
    print('tiny',tiny)
    for label,tests in [('actual',actual),('control',ctrl)]:
        for x in tests:print(label,{k:x[k] for k in ['interval','minimum_changes','cuts','optimal_cut_sets','possible_optimal_cuts','mandatory_optimal_cuts']})
if __name__=='__main__':main()
