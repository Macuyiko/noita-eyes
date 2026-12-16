import hashlib,itertools,json,random,time
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,d):Path(p).write_text(json.dumps(d,indent=2)+'\n')
class Limit(Exception):pass

def solve(data,S,n,node_cap=10000,edge_cap=5000000):
    full=set(range(n));edges=[]
    for j,row in enumerate(data):
        times={c:[] for c in range(n)}
        for t,c in enumerate(row):times[c].append(t)
        for c,ts in times.items():
            if ts:
                A=full.copy()
                for t in ts:A&={(s+t)%n for s in S}
                edges.append((j,c,A))
    counts={'nodes':0,'matching_edges':0,'arc_rounds':0};found=[];tree=[]
    def matching(Q,forbid=None):
        used={};result=[None]*n
        def augment(c,seen):
            for v in sorted(Q[c]):
                counts['matching_edges']+=1
                if counts['matching_edges']>edge_cap:raise Limit('MATCHING_EDGE_CAP')
                if (c,v)==forbid or v in seen:continue
                seen.add(v)
                if v not in used or augment(used[v],seen):used[v]=c;result[c]=v;return True
            return False
        for c in sorted(range(n),key=lambda c:(len(Q[c]),c)):
            if not augment(c,set()):return None
        return result
    def propagate(Q,B):
        changed=True
        while changed:
            counts['arc_rounds']+=1;changed=False
            singles=[next(iter(d)) for d in Q if len(d)==1]
            if len(singles)!=len(set(singles)):return False
            forced=set(singles)
            for c in range(n):
                if len(Q[c])>1:
                    new=Q[c]-forced
                    if new!=Q[c]:Q[c]=new;changed=True
                if not Q[c]:return False
            for j,c,A in edges:
                if not A:return False
                # Difference-compatible supports, honoring repeated occurrences jointly.
                qnew=Q[c]&{(b+a)%n for b in B[j] for a in A}
                bnew=B[j]&{(q-a)%n for q in qnew for a in A}
                if not qnew or not bnew:return False
                if qnew!=Q[c] or bnew!=B[j]:Q[c]=qnew;B[j]=bnew;changed=True
        return True
    def visit(Q,B):
        if counts['nodes']>=node_cap:raise Limit('NODE_CAP')
        counts['nodes']+=1;node={'id':len(tree),'input_bases':[sorted(d) for d in B]};tree.append(node)
        if not propagate(Q,B):node['kind']='ARC_REJECT';return
        q=matching(Q)
        if q is None:node['kind']='MATCHING_REJECT';return
        choices=[j for j in range(len(B)) if len(B[j])>1]
        if choices:
            j=min(choices,key=lambda j:(len(B[j]),j));node.update(kind='BRANCH',panel=j,values=sorted(B[j]),children=[])
            for value in sorted(B[j]):
                C=[d.copy() for d in Q];D=[d.copy() for d in B];D[j]={value};node['children'].append(len(tree));visit(C,D)
                if len(found)>=2:return
        else:
            beta=[next(iter(d)) for d in B];key={'q':q,'beta':beta,'support':sorted(S)};found.append(key);node.update(kind='MATCHING_LEAF',key=key)
            if len(found)>=2:return
            for c in range(n):
                alt=matching(Q,(c,q[c]))
                if alt is not None:found.append({'q':alt,'beta':beta,'support':sorted(S)});node['alternate']=found[-1];return
    reason=None;start=time.monotonic()
    try:
        Q=[full.copy() for _ in range(n)];Q[0]={0};B=[full.copy() for _ in data];B[0]={0};visit(Q,B)
    except Limit as e:reason=str(e)
    status='AMBIGUOUS' if len(found)>=2 else ('UNKNOWN' if reason else ('UNIQUE' if found else 'INFEASIBLE'))
    return {'status':status,'reason':reason,'keys':found[:2],'counts':counts,'tree':tree,'seconds':time.monotonic()-start,'node_cap':node_cap,'edge_cap':edge_cap}

def tiny_source(seed):
    r=random.Random(seed);q=list(range(5));r.shuffle(q);S=set(r.sample(range(5),2));b=[r.randrange(5) for _ in range(2)];data=[]
    for base in b:
        row=[]
        for t in range(6):row.append(q.index((r.choice(sorted(S))+base+t)%5))
        data.append(row)
    g=q[0];h=b[0];return data,{(s+h-g)%5 for s in S}
def preflight():
    rng=random.Random(135000);records=[]
    for i in range(32):
        if i<16:data,S=tiny_source(135001+i)
        else:data=[[rng.randrange(5) for _ in range(6)] for _ in range(2)];S=set(rng.sample(range(5),2))
        exact=[]
        for tail in itertools.permutations(range(1,5)):
            q=[0,*tail]
            for b in range(5):
                if all((q[c]-t-(b if j else 0))%5 in S for j,row in enumerate(data) for t,c in enumerate(row)):exact.append({'q':q,'beta':[0,b],'support':sorted(S)})
        got=solve(data,S,5);expected='INFEASIBLE' if not exact else ('UNIQUE' if len(exact)==1 else 'AMBIGUOUS');assert got['status']==expected
        assert all(key in exact for key in got['keys']);records.append({'data':data,'support':sorted(S),'exact_count':len(exact),'result':got})
    ambiguous=solve([[0],[0]],{0,1},5);assert ambiguous['status']=='AMBIGUOUS'
    for nc,ec in ((0,5000000),(10000,0)):
        test=solve([[0],[0]],{0,1},5,nc,ec);assert test['status']=='UNKNOWN'
    return {'cases':records,'explicit_ambiguous':ambiguous,'zero_budgets':'UNKNOWN'}
def main():
    pf=preflight();dump(P/'preflight.json',pf);results=[]
    for label in [f'plant{i}' for i in range(4)]+[f'conjugate{i}' for i in range(4)]:
        path=ROOT/'experiments/blind_progressive'/(label+'.json');d=json.loads(path.read_text());S=set(d['key']['support'])
        panels=d['panels'];start=time.monotonic();out=solve([row[:2*len(row)//3] for row in panels],S,83)
        # Post-search oracle comparison and withheld-code evaluation only.
        for key in out['keys']:
            key['suffix_correct']=sum((key['q'][c]-key['beta'][j]-t)%83==d['codes'][j][t] for j,row in enumerate(panels) for t,c in enumerate(row) if t>=2*len(row)//3)
            key['equals_truth']=all(key[k]==d['key'][k] for k in ('q','beta','support'))
        assert out['status']!='INFEASIBLE'
        if out['status']=='UNIQUE':assert out['keys'][0]['equals_truth']
        out.update(label=label,input_sha256=sha(path),support_sha256=hashlib.sha256(json.dumps(sorted(S),separators=(',',':')).encode()).hexdigest())
        results.append(out);dump(P/(label+'_result.json'),out)
        dump(P/'report.json',{'code_sha256':sha(__file__),'protocol_sha256':sha(P/'PROTOCOL.md'),'preflight_sha256':sha(P/'preflight.json'),'results':results})
        print(label,out['status'],out['counts'],flush=True)
if __name__=='__main__':main()
