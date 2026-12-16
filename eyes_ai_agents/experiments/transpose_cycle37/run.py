import hashlib,json,os,subprocess,sys,time
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def job(name,w,cert,cap):
    n=len(w);u=cert['u'];v=cert['v'];lam=cert['lam'];assert cert['cost']==n+lam*cap
    arcs=[[a,b] for a in range(n) for b in range(n) if u[a]+v[b]==(lam if a==b else w[a][b])]
    path=P/(name+'.json');path.write_text(json.dumps(dict(n=n,cap=cap,arcs=arcs),indent=2)+'\n')
    start=time.monotonic()
    try:
        p=subprocess.run([sys.executable,'-X','utf8','-B',str(P/'worker.py'),str(path)],capture_output=True,text=True,encoding='utf-8',timeout=45,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        receipt=dict(exit=p.returncode,terminal=True,stdout=p.stdout,stderr=p.stderr,seconds=time.monotonic()-start,timed_out=False)
        out=json.loads(path.with_suffix('.out.json').read_text()) if p.returncode==0 else dict(status='WORKER_ERROR',selected=None)
    except subprocess.TimeoutExpired as error:
        receipt=dict(terminal=True,timed_out=True,seconds=time.monotonic()-start,stdout=str(error.stdout),stderr=str(error.stderr));out=dict(status='PARENT_TIMEOUT',selected=None)
    return dict(name=name,input_sha256=sha(path),worker_sha256=sha(P/'worker.py'),receipt=receipt,output=out)
def geometry(selected,w,cap):
    n=len(w);following=dict(selected);assert len(following)==n and sorted(following.values())==list(range(n))
    S=sorted(a for a,b in selected if a==b);assert len(S)==cap
    first=min(a for a in following if a not in S);cycle=[];a=first
    while a not in cycle:cycle.append(a);a=following[a]
    assert a==first and len(cycle)==n-cap and set(cycle)==set(range(n))-set(S)
    total=0;positions={}
    for a in cycle:positions[str(a)]=total;total+=w[a][following[a]]
    assert total==n and len(set(positions.values()))==n-cap
    return dict(S=S,hole_cycle=cycle,hole_positions=positions,input_slots=[p for p in range(n) if p not in positions.values()],gap_sum=total)
def inspect(c,h,g,reserve):
    S=set(g['S']);holes=g['hole_cycle'];initial={int(a):p for a,p in g['hole_positions'].items()};failures=[];cells=0
    for name,raw in c.items():
        counts={a:0 for a in holes};cut=2*len(raw)//3
        for i in range(h,len(raw) if reserve else cut):
            phase='reserve' if i>=cut else 'train';cval=raw[i]
            def gap_bad():return any(((initial[b]-initial[a])%83)+counts[a]-counts[b]<1 for a,b in zip(holes,holes[1:]+holes[:1]))
            if cval in S and not gap_bad():
                occupied={(initial[a]-counts[a])%83 for a in holes};slots=set(range(83))-occupied
                if not any((p-1)%83 in slots for p in slots):failures.append(dict(panel=name,raw_position=i,phase=phase,kind='NO_ADJACENT_INPUT_SLOTS',output=cval))
            if cval not in S:counts[cval]+=1
            if gap_bad():failures.append(dict(panel=name,raw_position=i,phase=phase,kind='HOLE_ORDER_COLLISION',output=cval))
            if (phase=='reserve')==reserve:cells+=1
    return dict(reserve=reserve,cells=cells,failures=[x for x in failures if (x['phase']=='reserve')==reserve])
def main():
    rp=P.parent/'transpose_circle/result.json';tp=P.parent/'transpose_tight37/result.json';old=json.loads(rp.read_text());tight=json.loads(tp.read_text());fixtures=[]
    for i,f in enumerate(tight['calibration']):
        result=job('fixture6_'+str(i),f['weights'],f['certificate'],2)
        if not f['negative']:assert result['output']['selected'] is not None;geometry(result['output']['selected'],f['weights'],2)
        else:assert result['output']['status']=='INFEASIBLE'
        fixtures.append(result)
    n=83;w=[[0 if a==b else 10 for b in range(n)] for a in range(n)];u=[2]*37+[1]*9+[2]*37
    for a in range(46):w[a][(a+1)%46]=u[a]
    cert=dict(lam=2,u=u,v=[0]*83,cost=157);large=job('fixture83',w,cert,37);assert large['output']['selected'] is not None;large['geometry']=geometry(large['output']['selected'],w,37);fixtures.append(large)
    cp=R/'data/corpus.json';assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    c=json.loads(cp.read_text())['full'];assert sum(map(len,c.values()))==1036;actual=[]
    for source in old['actual']:
        h=source['h'];cert=next(x for x in source['fit']['certificates'] if x['lam']==2);result=job('actual_h'+str(h),source['fit']['weights'],cert,37);result['h']=h
        if result['output']['selected'] is not None:
            g=geometry(result['output']['selected'],source['fit']['weights'],37);result['geometry']=g;result['partial_key_sha256']=hashlib.sha256(json.dumps(g,sort_keys=True,separators=(',',':')).encode()).hexdigest()
            result['training']=inspect(c,h,g,False)
            result['reserve']=inspect(c,h,g,True) if not result['training']['failures'] else dict(status='UNRUN_PREFIX_PHYSICS_FAILED',cells=0)
        actual.append(result)
    result=dict(corpus_sha256=sha(cp),prior_sha256=sha(rp),tight_result_sha256=sha(tp),code_sha256=sha(Path(__file__)),worker_sha256=sha(P/'worker.py'),plan_sha256=sha(P/'PLAN.md'),fixtures=fixtures,actual=actual,control_status='CIRCUIT_UNRUN_PRIOR_DUAL_EXCLUDES_37')
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps([dict(h=x['h'],status=x['output']['status'],train_failures=len(x.get('training',{}).get('failures',[])),reserve=x.get('reserve')) for x in actual]))
if __name__=='__main__':main()
