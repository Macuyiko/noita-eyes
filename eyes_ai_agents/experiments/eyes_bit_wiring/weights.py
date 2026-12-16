from fit import *
def prepare(mode):
    a,b,chart=[list(map(int,l.split())) for l in (HERE/'full_witness.txt').read_text().splitlines()]
    group=[tuple(range(8))];ids={group[0]:0}
    def compose(p,q):return tuple(p[i] for i in q)
    for v in group:
        for p in [a,b]:
            w=compose(p,v)
            if w not in ids:ids[w]=len(group);group.append(w)
    assert len(group)==576
    dec=[[chart.index(action(p,v)) for v in chart] for p in group]
    parity=[int(v.bit_count()==mode) for v in chart]
    step=[[ids[compose(inverse(list(p)),v)] for v in group] for p in group]
    data=json.loads((ROOT/'data/corpus.json').read_text())
    rows=[data['full'][n] for n in data['names']]
    rng=random.Random(1022001);key=[chart.index(0)]+rng.sample([i for i,v in enumerate(chart) if v],36);words=[];planted=[]
    for r in rows:
        st=group[0];word=rng.choices(key,k=len(r));out=[]
        for x in word:
            out.append(chart.index(action(st,chart[x])))
            st=compose(st,group[2 if chart[x].bit_count()==4 else 1])
        words.append(word);planted.append(out)
    assert len(set(sum(words,[])))==37
    (HERE/'weight_control.json').write_text(json.dumps(dict(rows=planted,words=words,codebook=key,moves=[1,2]),separators=(',',':')))
    for tag,rs in [('actual',rows),('plant',planted)]:
        with (HERE/(tag+str(mode)+'.tab')).open('w') as f:
            print(len(group),file=f)
            for r in rs:print(len(r),*r,file=f)
            print(*parity,file=f)
            for r in dec+step:print(*r,file=f)
if __name__=='__main__':
    for mode in (0,2,4):prepare(mode)
