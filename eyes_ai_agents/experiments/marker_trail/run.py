import collections,hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def trails(edges):
    out=[]
    def visit(path,used):
        if len(path)==len(edges):out.append(path);return
        for i,(start,end) in enumerate(edges):
            if i not in used and (not path or edges[path[-1]][1]==start):visit(path+[i],used|{i})
    visit([],set());return out
def inverse(last):
    order=sorted(range(len(last)),key=lambda i:(last[i],i));lf=[0]*len(last)
    for first,i in enumerate(order):lf[i]=first
    i=0;text=[];seen=set()
    for _ in last:seen.add(i);text.append(last[i]);i=lf[i]
    return ''.join(map(str,reversed(text))),len(seen)==len(last) and i==0
def bwt(text):
    rows=sorted(text[i:]+text[:i] for i in range(len(text)))
    return ''.join(row[-1] for row in rows),rows.index(text)
def main():
    assert len(trails([(0,1),(1,2),(2,0)]))==3
    assert trails([(0,1),(2,3)])==[]
    for text in ['001123243','01234','00101']:
        last,primary=bwt(text)
        # Fixtures selected to be lexicographically minimal rotations.
        assert primary==0 and inverse(list(map(int,last)))[0]==text
    cp=R/'data/corpus.json';assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    c=json.loads(cp.read_text())['full'];assert sum(map(len,c.values()))==1036
    names=list(c);digits=[(row[0]//25,row[0]//5%5,row[0]%5) for row in c.values()]
    edges=[(d[1],d[0]-1) for d in digits]
    rotations=[]
    for start in range(9):
        order=list(range(start,9))+list(range(start))
        links=[edges[a][1]==edges[b][0] for a,b in zip(order,order[1:])]
        rotations.append(dict(start=start,order=order,links=links,valid=all(links)))
    valid=[x for x in rotations if x['valid']];assert len(valid)==1
    records=[]
    for order in trails(edges):
        last=[digits[i][2] for i in order];text,single=inverse(last)
        values=[int(text[j:j+3],5) for j in range(0,9,3)]
        display=''.join(chr(v+32) for v in values) if single and max(values)<=82 else None
        records.append(dict(order=order,last=''.join(map(str,last)),single=single,restored=text,display=display))
    chosen=next(x for x in records if x['order']==valid[0]['order'])
    assert bwt(chosen['restored'])==(chosen['last'],0)
    result=dict(corpus_sha256=sha(cp),code_sha256=sha(Path(__file__)),plan_sha256=sha(P/'PLAN.md'),names=names,digits=digits,edges=edges,rotations=rotations,trails=records,chosen=chosen,starts=dict(collections.Counter(names[x['order'][0]] for x in records)),same_last_count=sum(x['last']==chosen['last'] for x in records),exact_Fi=sum(x['display']=='!Fi' for x in records))
    # Ordering cannot depend on the payload coordinate.
    changed=[(a,b,(2*d+1)%5) for a,b,d in digits]
    assert trails([(d[1],d[0]-1) for d in changed])==[x['order'] for x in records]
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k in ['chosen','starts','same_last_count','exact_Fi']}));print('total_trails',len(records))
if __name__=='__main__':main()
