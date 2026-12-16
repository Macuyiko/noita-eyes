import collections,importlib.util,json,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
dep=ROOT/'experiments/seven_card_strong_pair/run.py';spec=importlib.util.spec_from_file_location('core',dep);core=importlib.util.module_from_spec(spec);spec.loader.exec_module(core)
sha,digest=core.sha,core.digest;ACTIONS=core.ACTIONS
REL=[[0]*70 for _ in range(70)]
for a,p in enumerate(ACTIONS):
    bit=1<<a
    for x,y in enumerate(p):REL[x][y]|=bit
INVERSE=[[p.index(i)for i in range(70)]for p in ACTIONS]
def candidates(q,m):
    mask=(1<<10080)-1
    for x,y in m.items():
        if x in q and y in q:mask&=REL[q[x]][q[y]]
    while mask:
        bit=mask&-mask;yield bit.bit_length()-1;mask-=bit
def propagate(initial,maps,actions):
    q=initial.copy();used={v:k for k,v in q.items()};todo=list(q);ops=[]
    for m,a in zip(maps,actions):ops.extend([(m,ACTIONS[a]),({y:x for x,y in m.items()},INVERSE[a])])
    for x in todo:
        for m,p in ops:
            if x not in m:continue
            y=m[x];z=p[q[x]]
            if y in q:
                if q[y]!=z:return None
            elif z in used:return None
            else:q[y]=z;used[z]=y;todo.append(y)
    return q
def extensions(cores,maps,extra,deadline):
    hits=[];counts=[];complete=True
    for i,h in enumerate(cores):
        if time.monotonic()>deadline:complete=False;break
        q={int(k):v for k,v in h['chart'].items()};baseactions=[h['A'],h['B']];partial=[(q,[],[])]
        stats=[]
        for m in extra:
            nxt=[];tried=0
            for chart,actions,extras in partial:
                for a in candidates(chart,m):
                    tried+=1;new=propagate(chart,maps+extras+[m],baseactions+actions+[a])
                    if new is not None:nxt.append((new,actions+[a],extras+[m]))
            stats.append(dict(tried=tried,survived=len(nxt)));partial=nxt
        counts.append(dict(core=i,stages=stats))
        for chart,actions,extras in partial:hits.append(dict(core=i,actions=actions,chart=chart))
    return dict(complete=complete,counts=counts,hits=hits)
def fresh(seed,mode):
    src=core.source(seed,mode);rng=random.Random(seed+100);c=rng.randrange(10080)
    cards=rng.sample(range(7),3);p=list(range(7));p[cards[0]],p[cards[1]],p[cards[2]]=cards[1],cards[2],cards[0]
    d=2*core.PINDEX[tuple(p)];chart=src['chart'];inv={v:k for k,v in chart.items()}
    extra=[{x:inv[ACTIONS[a][v]]for x,v in chart.items()}for a in [c,d]]
    key=dict(chart=chart,generators=src['generators']+[c,d]);src.update(extra=extra,extra_actions=[c,d],extension_key_sha256=digest(key));return src
def main():
    begin=time.monotonic();corpus=ROOT/'data/corpus.json';rows=json.loads(corpus.read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    base=core.maps(rows);extra=[dict(zip(rows['E2'][39:71],rows['E2'][74:106])),dict(zip(rows['E1'][34:50],rows['W1'][34:50]))]
    assert [len(core.component(base+[m]))for m in extra]+[len(core.component(base+extra))]==[60,38,62]
    policies=[('H1',[extra[0]]),('S',[extra[1]]),('H1S',extra)]
    sources=[fresh(812000+i,i)for i in range(2)];sourcefits=[]
    for src in sources:
        corefit=core.fit(src['maps'],core.component(src['maps']),time.monotonic()+120);assert corefit['complete']and corefit['hits']
        fits={}
        for name,indices in [('H1',[0]),('S',[1]),('H1S',[0,1])]:
            f=extensions(corefit['hits'],src['maps'],[src['extra'][i]for i in indices],time.monotonic()+120)
            assert f['complete']and f['hits'];fits[name]=f
        sourcefits.append(dict(core=corefit,extensions=fits));print('SOURCE',src['seed'],{k:len(v['hits'])for k,v in fits.items()},flush=True)
    priorpath=ROOT/'experiments/seven_card_strong_pair/result.json';prior=json.loads(priorpath.read_bytes());cores=prior['actual']['hits'];assert prior['actual']['complete']and len(cores)==6198
    inp=dict(maps=base,extra=extra,sources=sources,core_source_sha256=sha(priorpath),core_audit_sha256=sha(ROOT/'experiments/seven_card_strong_pair/audit.json'))
    (HERE/'inputs.json').write_text(json.dumps(inp,indent=2)+'\n');actual={}
    for name,ms in policies:
        actual[name]=extensions(cores,base,ms,time.monotonic()+120)
        print('ACTUAL',name,'complete',actual[name]['complete'],'hits',len(actual[name]['hits']),
            'tried',[sum(c['stages'][j]['tried']for c in actual[name]['counts'])for j in range(len(ms))],flush=True)
    result=dict(sources=sourcefits,actual=actual,seconds=time.monotonic()-begin,
        hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p)for p in [corpus,HERE/'PLAN.md',HERE/'run.py',HERE/'inputs.json',dep,priorpath,ROOT/'experiments/seven_card_strong_pair/audit.json']})
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n');print('DONE',round(result['seconds'],3),flush=True)
if __name__=='__main__':main()
