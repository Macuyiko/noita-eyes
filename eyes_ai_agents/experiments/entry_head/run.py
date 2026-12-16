import hashlib
import itertools
import json
import random
from pathlib import Path

P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
WINDOWS=[('E2',39,'E2',74,32),('E4',57,'E5',58,33),('E4',68,'W4',71,34)]
def check(a,b):
    f={};g={};forward_source={};reverse_source={}
    for i,(x,y) in enumerate(zip(a,b)):
        if x in f and f[x]!=y:return dict(compatible=False,kind='SAME_INPUT_DIFFERENT_OUTPUT',offsets=[forward_source[x],i])
        if y in g and g[y]!=x:return dict(compatible=False,kind='DIFFERENT_INPUT_SAME_OUTPUT',offsets=[reverse_source[y],i])
        f[x]=y;g[y]=x;forward_source.setdefault(x,i);reverse_source.setdefault(y,i)
    return dict(compatible=True,mapping=sorted(f.items()))
def cases(c):
    out=[]
    for an,i,bn,j,n in WINDOWS:
        a,b=c[an][i:i+n],c[bn][j:j+n]
        original=check(a,b);assert original['compatible']
        extension=check(c[an][i-1:i+n],c[bn][j-1:j+n])
        witnesses=[]
        for k in extension.get('offsets',[]):
            witnesses.append(dict(source=[an,i-1+k],target=[bn,j-1+k],raw=[c[an][i-1+k],c[bn][j-1+k]]))
        out.append(dict(window=[an,i,bn,j,n],entry=[c[an][i-1],c[bn][j-1]],original=original,
                        extended=extension,witnesses=witnesses))
    return out
def physical(deck,word):
    d=list(deck);out=[d[0]]
    for permutation in word:
        d=[d[k] for k in permutation];out.append(d[0])
    return out
def main():
    permutations=list(itertools.permutations(range(3)));tiny=0;rolling=hashlib.sha256()
    for a,b,p,q in itertools.product(permutations,repeat=4):
        x,y=physical(a,[p,q]),physical(b,[p,q]);assert check(x,y)['compatible'];tiny+=1
        rolling.update(json.dumps([a,b,p,q,x,y],separators=(',',':')).encode()+b'\n')
    rng=random.Random(236001);large=[]
    for i in range(32):
        a=list(range(83));b=a.copy();rng.shuffle(a);rng.shuffle(b);word=[]
        for j in range(40):p0=list(range(83));rng.shuffle(p0);word.append(p0)
        x,y=physical(a,word),physical(b,word);assert check(x,y)['compatible']
        large.append(dict(initial_a=a,initial_b=b,word=word,outputs_a=x,outputs_b=y))
    assert check([0,1,0],[2,0,2])['compatible']
    negative=check([0,0,1,0],[1,2,0,2]);assert not negative['compatible']
    cp=ROOT/'data/corpus.json';assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    c=json.loads(cp.read_text())['full'];assert sum(map(len,c.values()))==1036
    actual=cases(c);renamed=cases({n:[(17*x+9)%83 for x in a] for n,a in c.items()})
    assert [x['extended'] for x in actual]==[x['extended'] for x in renamed]
    result=dict(input_sha256=sha(cp),code_sha256=sha(Path(__file__)),plan_sha256=sha(P/'PLAN.md'),
                actual=actual,global_invariance='PASS',tiny_cases=tiny,tiny_digest=rolling.hexdigest(),large=large,negative=negative)
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(actual=actual,tiny_cases=tiny,tiny_digest=rolling.hexdigest(),large_cases=len(large))))
if __name__=='__main__':main()
