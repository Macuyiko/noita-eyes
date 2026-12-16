from collections import defaultdict
import hashlib,itertools,json,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]

def scan(forward,N):
    maps={i+1:dict(m) for i,m in enumerate(forward)}
    maps.update({-i:{y:x for x,y in m.items()} for i,m in list(maps.items())})
    alpha=tuple(range(-len(forward),0))+tuple(range(1,len(forward)+1))
    front=[((),{i:i for i in range(N)})];fingerprints=set();kept=[];agreement=defaultdict(list);checked=set();words=0;paths=0
    begin=time.monotonic()
    for length in range(7):
        following=[]
        for w,partial in front:
            words+=1;paths+=len(partial)
            fingerprint=tuple(sorted(partial.items()))
            if fingerprint not in fingerprints:
                fingerprints.add(fingerprint)
                if len(partial)>=3:
                    index=len(kept)
                    for x,u in itertools.combinations(sorted(partial),2):
                        key=(x,partial[x],u,partial[u])
                        for old in agreement[key]:
                            pair=(old,index)
                            if pair in checked:continue
                            checked.add(pair);other=kept[old][1]
                            bad=next((z for z in sorted(partial.keys()&other.keys()) if partial[z]!=other[z]),None)
                            if bad is not None:
                                points=[dict(start=s,left=other[s],right=partial[s]) for s in [x,u,bad]]
                                cert=dict(left_word=list(kept[old][0]),right_word=list(w),points=points,word_convention='signed generator IDs applied left to right')
                                return dict(status='EXCLUDED',certificate=cert,words=words,known_paths=paths,kept_maps=index+1,seconds=time.monotonic()-begin)
                        agreement[key].append(index)
                    kept.append((w,partial))
            if length<6:
                for letter in alpha:
                    if w and letter==-w[-1]:continue
                    m=maps[letter];following.append((w+(letter,),{x:m[y] for x,y in partial.items() if y in m}))
        front=following
    expected=1+sum(2*len(forward)*(2*len(forward)-1)**(length-1) for length in range(1,7));assert words==expected
    return dict(status='UNKNOWN',certificate=None,words=words,known_paths=paths,kept_maps=len(kept),seconds=time.monotonic()-begin)

def main():
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    forward=[dict(zip(rows['E4'][68:102],rows['W4'][71:105])),dict(zip(rows['W1'][29:57],rows['E2'][34:62])),dict(zip(rows['E2'][39:71],rows['E2'][74:106]))]
    actual=scan(forward,83);pair=scan(forward[:2],83);assert pair['status']=='UNKNOWN'
    print('actual',actual,flush=True)
    controls=[]
    for i,p in enumerate([11,13,17,19]):
        rng=random.Random(792000+i);q=rng.sample(range(p),p);inv=[q.index(x) for x in range(p)];params=[(rng.randrange(1,p),rng.randrange(p)) for _ in range(3)]
        good=[{x:inv[(a*q[x]+b)%p] for x in range(p)} for a,b in params];passed=scan(good,p);assert passed['status']=='UNKNOWN'
        bad=[m.copy() for m in good];bad[2]=bad[0].copy();bad[2][0],bad[2][1]=bad[2][1],bad[2][0]
        rejected=scan(bad,p);assert rejected['status']=='EXCLUDED'
        controls.append(dict(kind='dense',p=p,q=q,parameters=params,maps=good,result=passed,negative_maps=bad,negative_result=rejected))
    for i in range(4):
        p=83;rng=random.Random(792008+i);q=rng.sample(range(p),p);inv=[q.index(x) for x in range(p)];params=[(rng.randrange(1,p),rng.randrange(p)) for _ in range(3)]
        good=[{x:inv[(a*q[x]+b)%p] for x in m} for m,(a,b) in zip(forward,params)];passed=scan(good,p);assert passed['status']=='UNKNOWN'
        controls.append(dict(kind='sparse',p=p,q=q,parameters=params,maps=good,result=passed))
    paths=['data/corpus.json','experiments/field_free_affine/PLAN.md','experiments/field_free_affine/run.py','experiments/strong_pair_affine/pair_chart.json']
    out=dict(hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths},maps=forward,actual=actual,pair=pair,controls=controls)
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n');print('FINISHED',len(controls),flush=True)

if __name__=='__main__':main()
