import collections,hashlib,itertools,json,random
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
REL=[['E2',39,'E2',74,32],['E4',57,'E5',58,33],['E4',68,'E5',69,30],['E4',68,'W4',71,34]]
def first_bad(a,b):
    ab={};ba={}
    for j,(x,y) in enumerate(zip(a,b)):
        if (x in ab and ab[x]!=y) or (y in ba and ba[y]!=x):return j
        ab[x]=y;ba[y]=x
    return None
def evaluate(c,relations,mask):
    parent={(n,i):(n,i) for n,a in c.items() for i in range(len(a))}
    def find(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    for bit,(na,sa,nb,sb,length) in enumerate(relations):
        if mask>>bit&1:
            for k in range(1,length):parent[find((nb,sb+k))]=find((na,sa+k))
    groups=collections.defaultdict(list)
    for node in parent:groups[find(node)].append(node)
    failures=[];pairs=0
    for group in groups.values():
        for (na,a),(nb,b) in itertools.combinations(group,2):
            length=0
            while a+length<len(c[na]) and b+length<len(c[nb]) and find((na,a+length))==find((nb,b+length)):length+=1
            assert a>=1 and b>=1
            pairs+=1;k=first_bad(c[na][a-1:a+length],c[nb][b-1:b+length])
            if k is not None:failures.append(dict(starts=[[na,a],[nb,b]],forced_word_length=length,first_bad_word_length=k,raw_windows=[[na,a-1,a+k],[nb,b-1,b+k]],traces=[c[na][a-1:a+k],c[nb][b-1:b+k]]))
    return dict(mask=mask,forced_start_pairs=pairs,failures=failures,status='INCONSISTENT' if failures else 'UNKNOWN')
def all_subsets(c,relations):return [evaluate(c,relations,mask) for mask in range(1<<len(relations))]
def main():
    rng=random.Random(254001);plants=[];local=[['A',0,'B',0,33],['A',11,'B',11,30]]
    for trial in range(4):
        perms=[]
        for _ in range(3):
            p=list(range(83));rng.shuffle(p);perms.append(p)
        initial=[]
        for _ in range(2):d=list(range(83));rng.shuffle(d);initial.append(d)
        word=[rng.randrange(3) for _ in range(40)];c={}
        for name,deck in zip(['A','B'],initial):
            deck=deck[:];out=[deck[0]]
            for op in word:deck=[deck[i] for i in perms[op]];out.append(deck[0])
            c[name]=out
        records=all_subsets(c,local);assert all(not x['failures'] for x in records)
        plants.append(dict(permutations=perms,initial=initial,word=word,raw=c,records=records))
    neg={'A':list(range(41)),'B':list(range(41))};neg['A'][34]=0
    negative=all_subsets(neg,local)
    assert not negative[1]['failures'] and not negative[2]['failures'] and negative[3]['failures']
    cp=R/'data/corpus.json';assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    c=json.loads(cp.read_text())['full'];assert sum(map(len,c.values()))==1036
    rp=R/'data/relations.json';registered=json.loads(rp.read_text())['windows'];assert all(rel in registered for rel in REL)
    for na,sa,nb,sb,length in registered:
        assert first_bad(c[na][sa:sa+length],c[nb][sb:sb+length]) is None
        assert any(n==na and m==nb and t-sa==u-sb and sa>=t and sa+length<=t+size for n,t,m,u,size in REL)
    actual=all_subsets(c,REL);bad={x['mask'] for x in actual if x['failures']}
    minimal=sorted(m for m in bad if not any(other!=m and other&m==other for other in bad))
    renamed={n:[(17*v+9)%83 for v in a] for n,a in c.items()};control=all_subsets(renamed,REL)
    assert [x['status'] for x in actual]==[x['status'] for x in control]
    result=dict(corpus_sha256=sha(cp),relations_sha256=sha(rp),code_sha256=sha(Path(__file__)),plan_sha256=sha(P/'PLAN.md'),relations=REL,actual=actual,minimal_inconsistent=minimal,control_statuses=[x['status'] for x in control],calibration=dict(local_relations=local,plants=plants,negative_raw=neg,negative=negative))
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(minimal=minimal,subsets=[dict(mask=x['mask'],status=x['status'],failures=len(x['failures'])) for x in actual],first=[x['failures'][0] for x in actual if x['mask'] in minimal])))
if __name__=='__main__':main()
