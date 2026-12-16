import itertools,json,subprocess,random
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SOURCE=HERE.parent/'three_slot_chart_transfer'
ROWS=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
BASE=json.loads((SOURCE/'all_panels.json').read_bytes())
Z=BASE['recipe']
REL=[('E4',59,'E5',60,31),('E4',70,'W4',73,32)]
def group_keys(keys,links):
    parent={v:v for v in keys}
    def root(v):
        while parent[v]!=v:v=parent[v]
        return v
    for a,b in links:parent[root(a)]=root(b)
    names={};return {v:names.setdefault(root(v),len(names)) for v in keys}
def physical(word,deck):
    d=deck.copy();ct=[]
    for u in word:
        h,t,s=2*u+1,2*u+2,Z[u];ct.append(d[h])
        d[h],d[t],d[s]=d[s],d[h],d[t]
    return ct
def make(rows,bounds,rels,packing,seed,steps):
    names=list(bounds)
    positions=[(p,i) for p in names for i in range(*bounds[p])]
    ties=[((p,a+t),(q,b+t)) for p,a,q,b,n in rels for t in range(n)]
    symbols=lambda v:(v[0],rows[v[0]][v[1]])
    sym=group_keys(sorted(set(map(symbols,positions))),[(symbols(i),symbols(j)) for i,j in ties])
    ops=group_keys(positions,ties)
    assert len(ops)<512 and max(sym.values())<256
    fields=[len(names),len(packing),max(sym.values())+1,seed,steps]
    for p in names:
        a,b=bounds[p];cut={'E4':70,'E5':71,'W4':73}[p]
        fields.extend([b-a,max(0,min(b-a,cut-a))])
        for i in range(a,b):fields.extend([sym[symbols((p,i))],ops[p,i]])
    for us in packing:
        slots={q:j for j,q in enumerate([s for u in us for s in (2*u+1,2*u+2)],1)}
        fields.extend([len(us),*(slots.get(Z[u],0) for u in us)])
    return ' '.join(map(str,fields))
def run(lines,tag):
    (HERE/(tag+'.in')).write_text('\n'.join(lines)+'\n')
    cmd=['docker','run','--rm','--cpus=12','--entrypoint','sh','-v',str(HERE)+':/case','eyes-kissat-proof-n859','-c',
         'cd /tmp && split -n r/24 /case/'+tag+'.in job && ls job* | xargs -P12 -I@ sh -c "/case/search < @ > out@" && cat outjob*']
    out=subprocess.run(cmd,text=True,capture_output=True,check=True)
    answers=[list(map(int,line.split())) for line in out.stdout.splitlines()]
    assert len(answers)==len(lines)
    return answers
def witness(rows,bounds,rels,gs,pairs):
    result={};it=iter(pairs)
    for p,(a,b) in bounds.items():
        w=[gs[next(it)][next(it)] for _ in range(a,b)]
        ct=rows[p][a:b];cards=physical(w,list(range(83)));labels=dict(zip(cards,ct))
        assert len(set(zip(cards,ct)))==len(labels)==len(set(ct))
        labels.update(zip(sorted(set(range(83))-labels.keys()),sorted(set(range(83))-set(ct)),strict=True))
        d=[labels[i] for i in range(83)];assert physical(w,d)==ct
        result[p]=dict(raw=[a,b],deck=d,word=w)
    assert next(it,None) is None
    for p,a,q,b,n in rels:
        wa=result[p]['word'];wb=result[q]['word']
        assert all(wa[a+t-bounds[p][0]]==wb[b+t-bounds[q][0]] for t in range(n))
    return result
def main():
    assert sum(map(len,ROWS.values()))==1036
    gs5=json.loads((SOURCE/'packing5.json').read_bytes());actors=[u for us in gs5 for u in us]
    rng=random.Random(1003)
    plant_words={p:rng.choices(actors,k=len(ROWS[p])) for p in ['E4','E5','W4']}
    for p,a,q,b,n in REL:plant_words[q][b:b+n]=plant_words[p][a:a+n]
    plant={p:physical(w,rng.sample(range(83),83)) for p,w in plant_words.items()}
    specs=[]
    for subset in [[REL[0]],[REL[1]],REL]:
        names=list(dict.fromkeys(p for p,_,q,_,_ in subset for p in [p,q]))
        full={p:(0,len(ROWS[p])) for p in names}
        crop={p:(min(start for r in subset for n,start in [(r[0],r[1]),(r[2],r[3])] if n==p)-8,
                 max(start+r[4] for r in subset for n,start in [(r[0],r[1]),(r[2],r[3])] if n==p)+8) for p in names}
        for suffix,rows,bounds in [('plant',plant,full),('crop',ROWS,crop),('actual',ROWS,full)]:
            tag=''.join(names)+'_'+suffix;specs.append((tag,rows,bounds,subset))
    lines=[];info={}
    for tag,rows,bounds,rels in specs:
        for j in range(8):
            gs=json.loads((SOURCE/('packing%d.json'%([5,6][j%2]))).read_bytes())
            seed=100300+len(lines);info[seed]=(tag,rows,bounds,rels,gs)
            lines.append(make(rows,bounds,rels,gs,seed,60000))
    fits={};scores={}
    for seed,e,*pairs in run(lines,'initial'):
        tag,rows,bounds,rels,gs=info[seed];scores.setdefault(tag,[]).append(e)
        if e==0 and tag not in fits:fits[tag]=witness(rows,bounds,rels,gs,pairs)
    (HERE/'initial.json').write_text(json.dumps(dict(fits=fits,scores=scores,plant=plant),indent=2))
    print({tag:min(e) for tag,e in scores.items()})
if __name__=='__main__':main()
