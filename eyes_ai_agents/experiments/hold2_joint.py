from hold2_sched import *
src=Path(__file__)
parent={}
def root(a):
    parent.setdefault(a,a)
    if parent[a]!=a:parent[a]=root(parent[a])
    return parent[a]
def join(a,b):parent[root(a)]=root(b)
def total():return len(set(map(root,parent)))
paths={}
for k,row in D.items():
    for t in range(1,len(row)):
        join((k,t),paths.setdefault(tuple(row[1:t+1]),(k,t)))
size=[len(parent),total()]
for a,b in ties:join(a,b)
size.append(total())
for i in [43,46,49]:
    for c in col(i):join(col(i)[0],c)
size.append(total())
assert size==[1027,918,868,859]
def region(*args):
    return {root((k,t)) for k,l,r in args for t in range(l,r)}
westset=region(('E4',68,101),('W4',71,104))
east4=region(('E4',21,43),('E5',21,43))
east1=region(('W1',25,50),('E1',25,50),('E2',37,43))
assert [len(x)for x in [westset,east4,east1]]==[53,44,55]
assert len(westset|east4|east1)==152
assert T['W1',31]==T['W1',38] and T['E2',36]==T['E2',43]
assert all(tied(('W1',i),('E2',i+5)) for i in [31,34,38])
assert len(region(('W1',32,38),('E2',37,43)))==11
def together(n,extra):
    # W1 and E1 plus five more E2 bits (the sixth is shared at W1[34]).
    # carry the W1 ones count needed to match the E2 count in H5
    states={(0,0):1}
    for t in range(25,50):
        new=Counter()
        for (d,b),w in states.items():
            same=T['E1',t]==T['W1',t]
            if same and d and extra:continue
            for x,y in itertools.product(range(2),repeat=2):
                if same and not d and x!=y:continue
                new[(d+x-y)%n,b+(y if 32<=t<38 and t!=34 else 0)]+=w
        states=new
    return sum(w*math.comb(5,i)for (d,b),w in states.items()for i in range(6)if (i-b)%n==0)
def calc(n):
    w=stats(n)
    out={}
    for extra in [False,True]:
        e4=w['east4']['same_input_at_same_token_reunions' if extra else 'automatic']
        e1=together(n,extra)
        z=e4*e1*w['west']*2**707
        out['reunion'if extra else 'baseline']=dict(east1_H5=e1,upper=z,log2=math.log2(z))
    fourpanels=region(*[(k,1,len(D[k]))for k in ('W1','E2','E4','W4')])
    assert len(fourpanels)==351 and westset<=fourpanels
    left=region(('E1',25,50),('E5',21,43))
    assert len(left)==47 and not left&fourpanels
    h5=region(('W1',32,38),('E2',37,43))-{root(('W1',34))}
    assert len(h5)==10 and h5<=fourpanels and not h5&westset
    B=sum(math.comb(10,j)for j in range(11)if (j-5)%n==0)
    out['four_projection']=dict(log2=288+math.log2(B*w['west']),ways=B*w['west']*2**288)
    return out
if __name__=='__main__':
    data={n:calc(n)for n in (82,41,2)}
    assert data[41]==data[82]
    for n,vals in data.items():print(n,[(k,m['log2'])for k,m in vals.items()])
    output=dict(variables=size,counts=data,hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest()for v in [src,file,file.with_suffix('.json'),C]})
    src.with_suffix('.json').write_text(json.dumps(output,indent=2))
