import collections,hashlib,itertools,json,math,random,sys,time
from pathlib import Path
import numpy as np
from numba import njit
from scipy.optimize import linear_sum_assignment
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT))
from experiments.numeric_middle_deck.run import model as language_model
from experiments.increment_entropy import model as old
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def pairs(raw):return [(row[t-1],row[t]) for row in raw.values() for t in range(1,2*len(row)//3)]
def score(ep,q):
    c=collections.Counter((q[b]-q[a])%len(q) for a,b in ep)
    return math.fsum(v*math.log(v) for v in c.values())
def cycles(successor):
    unseen=set(range(len(successor)));out=[]
    while unseen:
        start=min(unseen);cyc=[];x=start
        while x in unseen:unseen.remove(x);cyc.append(x);x=successor[x]
        assert x==start;out.append(cyc)
    return out
def initialize(matrix):
    n=len(matrix);cost=np.array(matrix,dtype=np.int64);cost[np.diag_indices(n)]=-100000
    a,b=linear_sum_assignment(cost,maximize=True);succ=np.zeros(n,np.int64);succ[a]=b;initial=succ.tolist();patches=[]
    while len(cycles(succ))>1:
        parts=cycles(succ);component={v:i for i,part in enumerate(parts) for v in part};options=[]
        for u in range(n):
            for v in range(u+1,n):
                if component[u]!=component[v]:
                    delta=int(matrix[u,succ[v]]+matrix[v,succ[u]]-matrix[u,succ[u]]-matrix[v,succ[v]])
                    options.append((delta,-u,-v))
        delta,nu,nv=max(options);u,v=-nu,-nv;succ[u],succ[v]=succ[v],succ[u];patches.append([u,v,delta])
    order=[0];x=int(succ[0])
    while x!=0:order.append(x);x=int(succ[x])
    assert len(order)==n
    return {'assignment':initial,'assignment_weight':int(sum(matrix[i,initial[i]] for i in range(n))),'patches':patches,'successor':succ.tolist(),'order':order}
def schedule(n,count,seed):
    rng=random.Random(seed);moves=[];uniforms=[]
    for _ in range(count):
        kind=rng.randrange(10);a,b,c=sorted(rng.sample(range(1,n+1),3));moves.append([0 if kind<6 else 1 if kind<8 else 2,a,b,c]);uniforms.append(rng.random())
    return np.array(moves,np.int64),np.array(uniforms)
@njit
def objective(order,ea,eb,w,terms):
    n=len(order);q=np.empty(n,np.int64)
    for i in range(n):q[order[i]]=i
    counts=np.zeros(n,np.int64)
    for i in range(len(w)):counts[(q[eb[i]]-q[ea[i]])%n]+=w[i]
    result=0.
    for c in counts:result+=terms[c]
    return result
@njit
def block_kernel(start,ea,eb,w,terms,moves,uniforms,trace=False):
    order=start.copy();current=objective(order,ea,eb,w,terms);best=current;bestorder=order.copy();accepted=0
    traces=np.empty((len(moves) if trace else 0,len(order)),np.int64);flags=np.empty(len(moves) if trace else 0,np.bool_)
    for j in range(len(moves)):
        kind,a,b,c=moves[j];trial=order.copy()
        if kind==0:
            trial[a:a+c-b]=order[b:c];trial[a+c-b:c]=order[a:b]
        elif kind==1:
            for i in range(a,c):trial[i]=order[c-1-(i-a)]
        else:trial[a],trial[c-1]=trial[c-1],trial[a]
        value=objective(trial,ea,eb,w,terms);temperature=10.*((.05/10.)**(j/max(1,len(moves)-1)))
        take=value>=current or uniforms[j]<np.exp((value-current)/temperature)
        if take:
            order=trial;current=value;accepted+=1
            if value>best:best=value;bestorder=order.copy()
        if trace:traces[j]=order;flags[j]=take
    return bestorder,best,accepted,order,current,traces,flags
def arrays(ep,n=83):
    counts=collections.Counter(ep);edges=sorted(counts);ea=np.array([a for a,b in edges],np.int64);eb=np.array([b for a,b in edges],np.int64);w=np.array([counts[e] for e in edges],np.int64)
    incidence=[[i for i,(a,b) in enumerate(edges) if v in (a,b)] for v in range(n)];sizes=np.array(list(map(len,incidence)),np.int64);inc=np.full((n,max(sizes)),-1,np.int64)
    for v,indices in enumerate(incidence):inc[v,:len(indices)]=indices
    return ea,eb,w,inc,sizes,old.tables(len(ep))
def q_from_order(order):
    q=[0]*len(order)
    for i,v in enumerate(order):q[v]=i
    return q
def fit(raw,seed,label):
    ep=pairs(raw);data=arrays(ep);ea,eb,w,inc,sizes,terms=data;matrix=np.zeros((83,83),np.int64)
    for (a,b),weight in collections.Counter(ep).items():matrix[a,b]=weight
    init=initialize(matrix);arms={}
    for arm in ['cycle_blocks','random_swaps']:
        records=[];started=time.monotonic()
        for i in range(8):
            if time.monotonic()-started>=600:break
            rs=seed+(0 if arm=='cycle_blocks' else 100000)+i
            if arm=='cycle_blocks':
                moves,uniforms=schedule(83,250000,rs);out=block_kernel(np.array(init['order'],np.int64),ea,eb,w,terms,moves,uniforms)
                q=q_from_order(out[0]);final=q_from_order(out[3]);score_value=float(out[1]);final_score=float(out[4]);accepted=int(out[2]);startq=q_from_order(init['order']);schedulehash=hashlib.sha256(moves.astype('<i8').tobytes()+uniforms.astype('<f8').tobytes()).hexdigest()
            else:
                startq=old.starting(83,rs);a,b,u=old.schedule(83,250000,rs);out=old.kernel(np.array(startq,np.int64),*data,a,b,u)
                q=out[0].tolist();score_value=float(out[1]);accepted=int(out[2]);final=out[4].tolist();final_score=float(out[5]);schedulehash=hashlib.sha256(a.astype('<i8').tobytes()+b.astype('<i8').tobytes()+u.astype('<f8').tobytes()).hexdigest()
            assert abs(score(ep,q)-score_value)<1e-6 and abs(score(ep,final)-final_score)<1e-6
            records.append({'seed':rs,'start_q':startq,'q':q,'score':score_value,'final_q':final,'final_score':final_score,'accepted':accepted,'schedule_sha256':schedulehash})
        selected=max(range(len(records)),key=lambda i:records[i]['score']);arms[arm]={'status':'COMPLETE' if len(records)==8 else 'UNKNOWN_TIMEOUT','restarts':records,'selected':selected,'q':records[selected]['q'],'score':records[selected]['score'],'seconds':time.monotonic()-started}
        (P/f'{label}.{arm}.freeze.json').write_text(json.dumps(arms[arm],indent=2)+'\n');print(label,arm,'FROZEN',arms[arm]['score'],flush=True)
    return {'initialization':init,'matrix':matrix.tolist(),'arms':arms}
def preflight():
    rng=random.Random(339000);tiny=[]
    for _ in range(20):
        m=np.array([[rng.randrange(6) for _ in range(5)] for _ in range(5)],np.int64);got=initialize(m)
        optimum=max(sum(m[i,p[i]] for i in range(5)) for p in itertools.permutations(range(5)) if all(i!=p[i] for i in range(5)))
        assert got['assignment_weight']==optimum and len(cycles(got['successor']))==1;tiny.append({'matrix':m.tolist(),'result':got})
    ideals=[]
    for n in [5,7,83]:
        q=rng.sample(range(n),n);inverse=[q.index(i) for i in range(n)];step=rng.randrange(1,n);m=np.zeros((n,n),np.int64)
        for a in range(n):m[a,inverse[(q[a]+step)%n]]=100
        got=initialize(m);assert old.normalize(q_from_order(got['order']))==old.normalize(q);ideals.append({'q':q,'step':step,'result':got})
    short=[]
    for i in range(64):
        ep=[(rng.randrange(7),rng.randrange(7)) for _ in range(20)];data=arrays(ep,7);moves,u=schedule(7,100,339010+i);start=[0]+rng.sample(range(1,7),6)
        out=block_kernel(np.array(start,np.int64),data[0],data[1],data[2],data[-1],moves,u,True)
        short.append({'pairs':ep,'start':start,'seed':339010+i,'moves':moves.tolist(),'uniforms':u.tolist(),'best_order':out[0].tolist(),'best_score':float(out[1]),'final_order':out[3].tolist(),'final_score':float(out[4]),'traces':out[5].tolist(),'flags':out[6].tolist()})
    return {'tiny':tiny,'ideals':ideals,'short':short}
def main():
    pre=preflight();rows=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,rows.values()))==1036
    lm=language_model('en');reserve=lm['values'][8*len(lm['values'])//10:];at=(len(reserve)-1027)//2;offset=at;plain={}
    for name,row in rows.items():plain[name]=reserve[at:at+len(row)-1].tolist();at+=len(row)-1
    rng=random.Random(339001);q=rng.sample(range(83),83);increments=rng.sample(range(1,83),37);inverse=[q.index(v) for v in range(83)];raw={}
    for name,text in plain.items():
        prev=rng.randrange(83);out=[prev]
        for v in text:prev=inverse[(q[prev]+increments[v])%83];out.append(prev)
        raw[name]=out
    perm=random.Random(339002).sample(range(83),83);renamed={name:[perm[v] for v in row] for name,row in raw.items()};renamedq=[0]*83
    for c in range(83):renamedq[perm[c]]=q[c]
    fixture={'q':q,'increments':increments,'plaintext':plain,'raw':raw,'renaming':perm,'renamed':renamed,'renamed_q':renamedq,'source_offset':offset,'key_sha256':digest([q,increments]),'input_sha256':digest(raw)}
    deps=[ROOT/'data/corpus.json',P/'PLAN.md',Path(__file__),ROOT/'experiments/increment_entropy/model.py',ROOT/'experiments/numeric_middle_deck/run.py',ROOT/'experiments/homophonic_language/resources/en.txt']
    report={'hashes':{str(p.relative_to(ROOT)):sha(p) for p in deps},'preflight':pre,'fixture':fixture,'fits':[],'actual_fits':0,'character_fits':0,'terminal':False}
    for i,view in enumerate(['raw','renamed']):
        result=fit(fixture[view],339100+1000*i,view);report['fits'].append({'view':view,'result':result});(P/'result.json').write_text(json.dumps(report,indent=2)+'\n')
    passed=True
    for entry in report['fits']:
        view=entry['view'];truth=old.normalize(q if view=='raw' else renamedq)
        for label,arm in entry['result']['arms'].items():
            arm['canonical_matches']=sum(a==b for a,b in zip(old.normalize(arm['q']),truth));arm['true_score']=score(pairs(fixture[view]),truth)
            print(view,label,arm['canonical_matches'],'of83',flush=True)
        passed &= entry['result']['arms']['cycle_blocks']['status']=='COMPLETE' and entry['result']['arms']['cycle_blocks']['canonical_matches']==83
    report['gate']=bool(passed);report['terminal']=True;(P/'result.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
