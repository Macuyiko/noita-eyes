"""Independent literal-difference propagation and exhaustive-tree certificates."""
import copy,hashlib,itertools,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def cert(data,S,n,result):
    relations=[]
    for j,row in enumerate(data):
        for c in range(n):
            ts=[t for t,v in enumerate(row) if v==c]
            if ts:relations.append((j,c,ts))
    def closure(Q,B):
        while True:
            old=tuple(tuple(sorted(d)) for d in Q+B)
            forced=[next(iter(d)) for d in Q if len(d)==1]
            if len(forced)!=len(set(forced)):return False
            for c,d in enumerate(Q):
                if len(d)>1:Q[c]=d-set(forced)
                if not Q[c]:return False
            for j,c,ts in relations:
                pairs=[(v,b) for v in Q[c] for b in B[j] if all((v-b-t)%n in S for t in ts)]
                if not pairs:return False
                Q[c]={v for v,b in pairs};B[j]={b for v,b in pairs}
            if tuple(tuple(sorted(d)) for d in Q+B)==old:return True
    def can_match(Q):
        owner={}
        def push(c,seen):
            for v in Q[c]:
                if v not in seen:
                    seen.add(v)
                    if v not in owner or push(owner[v],seen):owner[v]=c;return True
            return False
        return all(push(c,set()) for c in range(n))
    def unique_matching(Q,key):
        q=key['q'];assert sorted(q)==list(range(n)) and all(q[c] in Q[c] for c in range(n))
        owner={v:c for c,v in enumerate(q)};state=[0]*n
        def visit(c):
            assert state[c]!=1,'alternating cycle permits another matching'
            if state[c]==2:return
            state[c]=1
            for v in Q[c]:
                if v!=q[c]:visit(owner[v])
            state[c]=2
        for c in range(n):visit(c)
    nodes=result['tree'];visited=set();leaves=[]
    def visit(i,Q,B):
        assert i not in visited;visited.add(i);node=nodes[i];assert node['id']==i and node['input_bases']==[sorted(d) for d in B]
        alive=closure(Q,B)
        if node['kind']=='ARC_REJECT':assert not alive;return
        assert alive
        if node['kind']=='MATCHING_REJECT':assert not can_match(Q);return
        assert can_match(Q)
        if node['kind']=='BRANCH':
            j=node['panel'];assert node['values']==sorted(B[j]) and len(node['values'])>1
            assert len(node['children'])==len(node['values'])
            for value,child in zip(node['values'],node['children']):
                D=[d.copy() for d in B];D[j]={value};visit(child,[d.copy() for d in Q],D)
        else:
            assert node['kind']=='MATCHING_LEAF' and all(len(d)==1 for d in B)
            key=node['key'];assert key['beta']==[next(iter(d)) for d in B] and key['support']==sorted(S)
            unique_matching(Q,key);assert 'alternate' not in node;leaves.append(key)
    Q=[set(range(n)) for _ in range(n)];Q[0]={0};B=[set(range(n)) for _ in data];B[0]={0};visit(0,Q,B)
    assert len(visited)==len(nodes)==result['counts']['nodes'] and len(leaves)==1
    assert result['status']=='UNIQUE' and len(result['keys'])==1 and result['keys'][0]==leaves[0]
    return len(visited)
def main():
    report=read(P/'report.json');assert report['code_sha256']==sha(P/'run.py') and report['protocol_sha256']==sha(P/'PROTOCOL.md') and report['preflight_sha256']==sha(P/'preflight.json')
    tiny=read(P/'preflight.json');assert len(tiny['cases'])==32 and tiny['zero_budgets']=='UNKNOWN';assignments=0
    for case in tiny['cases']:
        data=case['data'];S=set(case['support']);keys=[]
        for tail in itertools.permutations(range(1,5)):
            q=[0,*tail]
            for base in range(5):
                assignments+=1
                if all((q[c]-t-(base if j else 0))%5 in S for j,row in enumerate(data) for t,c in enumerate(row)):keys.append({'q':q,'beta':[0,base],'support':sorted(S)})
        assert len(keys)==case['exact_count'];r=case['result'];assert r['status']==('INFEASIBLE' if not keys else ('UNIQUE' if len(keys)==1 else 'AMBIGUOUS'))
        assert len(r['keys'])==min(len(keys),2) and all(k in keys for k in r['keys'])
    assert tiny['explicit_ambiguous']['status']=='AMBIGUOUS' and tiny['explicit_ambiguous']['keys'][0]!=tiny['explicit_ambiguous']['keys'][1]
    nodes=0;cells=0;summary=[]
    for r in report['results']:
        path=ROOT/'experiments/blind_progressive'/(r['label']+'.json');assert sha(path)==r['input_sha256'];d=read(path);S=set(d['key']['support']);assert r['support_sha256']==hashlib.sha256(json.dumps(sorted(S),separators=(',',':')).encode()).hexdigest()
        assert r['node_cap']==10000 and r['edge_cap']==5000000 and r['counts']['nodes']<=10000 and r['counts']['matching_edges']<=5000000 and r['reason'] is None
        train=[row[:2*len(row)//3] for row in d['panels']];nodes+=cert(train,S,83,r)
        key=r['keys'][0];assert all(key[k]==d['key'][k] for k in ('q','beta','support')) and key['equals_truth'] and key['suffix_correct']==348
        for j,row in enumerate(d['panels']):
            for t,c in enumerate(row):assert (key['q'][c]-key['beta'][j]-t)%83==d['codes'][j][t] in S;cells+=1
        summary.append({'label':r['label'],'status':r['status'],'nodes':r['counts']['nodes'],'suffix_correct':key['suffix_correct']})
    assert len(summary)==8
    # Mutate the completed nontrivial tree, its key, and claimed support separately.
    r=next(r for r in report['results'] if r['label']=='plant1');d=read(ROOT/'experiments/blind_progressive/plant1.json');train=[row[:2*len(row)//3] for row in d['panels']];S=set(d['key']['support']);rejected=0
    for which in range(3):
        bad=copy.deepcopy(r)
        if which==0:bad['tree'][0]['children'].pop()
        elif which==1:
            leaf=next(n for n in bad['tree'] if n['kind']=='MATCHING_LEAF');leaf['key']['q'][1]=leaf['key']['q'][0]
        else:bad['tree'][0]['input_bases'][0]=[1]
        try:cert(train,S,83,bad)
        except AssertionError:rejected+=1
    assert rejected==3
    out={'status':'PASS_EIGHT_SUPPLIED_SUPPORT_UNIQUENESS_CERTIFICATES','summary':summary,'tree_nodes_checked':nodes,'tiny_assignments_checked':assignments,'full_code_cells':cells,'damage_cases':rejected,'producer_sha256':sha(P/'run.py'),'checker_sha256':sha(__file__),'report_sha256':sha(P/'report.json'),'protocol_sha256':sha(P/'PROTOCOL.md')}
    (P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
