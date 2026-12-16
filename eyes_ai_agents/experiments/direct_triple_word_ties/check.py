"""Independent input-class/prefix audit plus complete CP known-key valuation."""
import collections,hashlib,importlib.util,itertools,json,random,re,time
from pathlib import Path
from ortools.sat.python import cp_model
from ortools.sat import cp_model_pb2
from google.protobuf import text_format
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def module(name,path):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
indpath=ROOT/'experiments/direct_triple_unknown/check.py';ind=module('independent',indpath);ind.HERE=HERE
WINDOWS=[('H1','E2',40,71,'E2',75),('H3','E4',69,102,'W4',72),('H5','W1',30,57,'E2',35),('S','E1',34,50,'W1',34)]
def prefix(rows):
    lookup={():0};paths={};children=collections.defaultdict(set)
    for n,row in rows.items():
        old=();nodes=[]
        for c in row:
            new=old+(c,)
            if new not in lookup:lookup[new]=len(lookup)
            children[lookup[old]].add(lookup[new]);nodes.append(lookup[new]);old=new
        paths[n]=nodes
    return paths,children,len(lookup)
def check_source(src,full):
    external=int(src['external']);payload={n:r[external:]for n,r in full.items()};paths,children,N=prefix(payload);assert paths==src['target_prefix_paths']
    assert prefix(src['rows'])[0]==paths
    eq=[set()for _ in range(N)]
    for label,a,s,e,b,t in WINDOWS:
        for offset in range(e-s):
            x,y=paths[a][s+offset-external],paths[b][t+offset-external];eq[x].add(y);eq[y].add(x)
    recorded=src['input_classes'];assert len(recorded)==N;unseen=set(range(1,N));classids=set()
    while unseen:
        reached={min(unseen)};todo=list(reached)
        for x in todo:
            for y in eq[x]-reached:reached.add(y);todo.append(y)
        unseen-=reached;ids={recorded[x]for x in reached};assert len(ids)==1;identifier=ids.pop()
        assert identifier in reached and identifier not in classids;classids.add(identifier)
    edges=set()
    for family in children.values():
        for x,y in itertools.combinations(family,2):
            a,b=recorded[x],recorded[y];assert a!=b;edges.add(tuple(sorted((a,b))))
    adj={x:set()for x in classids}
    for x,y in edges:adj[x].add(y);adj[y].add(x)
    assert src['graph']==dict(classes=len(classids),edges=len(edges),max_degree=max(map(len,adj.values())))
    rng=random.Random(src['seed']);triples=list(itertools.combinations(range(9),3));key=rng.sample(triples,84);alphabet=rng.sample(range(83),37)
    assert key==list(map(tuple,src['key']))and alphabet==src['alphabet']and ind.digest(src['key'])==src['key_sha256']
    colours={}
    for x in sorted(classids,key=lambda x:(-len(adj[x]),x)):
        allowed=[h for h in alphabet if h not in {colours[y]for y in adj[x]if y in colours}];assert allowed;colours[x]=rng.choice(allowed)
    assert colours=={int(k):v for k,v in src['class_colours'].items()}
    expected={n:[colours[recorded[x]]for x in path]for n,path in paths.items()};assert expected==src['inputs']
    decoded,_=ind.decode(src['rows'],key,9,3);assert decoded==expected
    for n,w in expected.items():assert ind.encrypt(w,key,list(range(9)))==src['rows'][n]
    coverage=[len({c for r in src['rows'].values()for c in r}),len({c for n,r in src['rows'].items()for c in r[:src['cuts'][n]]}),len({h for n,w in expected.items()for h in w[:src['cuts'][n]]})]
    assert coverage==src['coverage']and coverage[0]==84 and coverage[1]>=82 and coverage[2]==37
def ties_check(name,src,fit):
    meta=json.loads((HERE/(name+'_meta.json')).read_bytes());expected=[];external=int(src['external']);assert meta['external']==src['external']
    train={n:r[:src['cuts'][n]]for n,r in src['rows'].items()};assert meta['rows']==train
    for label,a,s,e,b,t in WINDOWS:
        for k in range(e-s):
            i,j=s+k-external,t+k-external
            if 0<=i<len(train[a])and 0<=j<len(train[b]):expected.append(dict(a=a,i=i,b=b,j=j,label=label,nodes=[meta['paths'][a][i],meta['paths'][b][j]]))
    assert expected==meta['ties']and len(expected)==fit['ties']
    proto=cp_model_pb2.CpModelProto();text_format.Parse((HERE/(name+'_model.txt')).read_text(),proto);idx={v.name:i for i,v in enumerate(proto.variables)}
    for tie,c in zip(expected,proto.constraints[-len(expected):],strict=True):
        x,y=tie['nodes'];coeff=collections.Counter();coeff[idx[f'j_{x}']]+=1;coeff[idx[f'j_{y}']]-=1
        actual={v:a for v,a in zip(c.linear.vars,c.linear.coeffs)if a};wanted={v:a for v,a in coeff.items()if a}
        assert c.WhichOneof('constraint')=='linear'and not c.enforcement_literal and actual==wanted and list(c.linear.domain)==[0,0]
    return len(expected)
def main():
    begin=time.monotonic();rec=json.loads((HERE/'result.json').read_bytes());sources=json.loads((HERE/'sources.json').read_bytes());tiny=json.loads((HERE/'tiny.json').read_bytes())
    for p,h in rec['hashes'].items():assert sha(ROOT/p)==h
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,full.values()))==1036
    triples=list(itertools.combinations(range(4),2));tinycounts=[]
    for fixture in tiny:
        truth=set()
        for key in itertools.permutations(triples):
            word,_=ind.decode(fixture['rows'],key,4,2)
            if word is None or len({h for w in word.values()for h in w})>3:continue
            if all(word[a][i]==word[b][j]for a,i,b,j,label in fixture['ties']):truth.add(tuple(sum(1<<a for a in t)for t in key))
        assert truth==set(map(tuple,fixture['keys']));tinycounts.append(len(truth))
    for src in sources:check_source(src,full)
    valuations=[];outcomes=[]
    for i,saved in enumerate(rec['sources']):
        src=sources[i];fit=saved['fit'];tiecount=ties_check(f'source{i}',src,fit);valuation=ind.ground(f'source{i}',src,fit);valuations.append(valuation)
        assert fit['calls'][0]['pinned']and fit['calls'][0]['status']in ['OPTIMAL','FEASIBLE']
        for call in fit['calls']:
            tag=f'source{i}'+('_known'if call['pinned']else'_unknown');assert sha(HERE/(tag+'.log'))==call['log_sha256']and call['workers']==16
            if 'key'in call:
                word,states=ind.decode({n:r[:src['cuts'][n]]for n,r in src['rows'].items()},call['key'],9,3);assert word==call['decoded']
                for t in json.loads((HERE/(f'source{i}_meta.json')).read_bytes())['ties']:assert word[t['a']][t['i']]==word[t['b']][t['j']]
                assert len({h for w in word.values()for h in w})<=41 and ind.digest(call['key'])==call['key_sha256']
        unknown=fit['calls'][-1];forecast=saved['recovery'];model=cp_model.CpModel();model.proto.parse_text_format((HERE/(f'source{i}_model.txt')).read_text())
        fingerprint=re.search(r'model_fingerprint: (0x[0-9a-f]+)',model.model_stats()).group(1)
        if not unknown['pinned']:assert re.search(r'model_fingerprint: (0x[0-9a-f]+)',(HERE/(f'source{i}_unknown.log')).read_text()).group(1)==fingerprint
        if 'key'not in unknown:assert not forecast['passed']and forecast['reason']=='no unknown key'
        else:
            rename={};reverse={};conflict=False
            for n,w in unknown['decoded'].items():
                for a,b in zip(src['inputs'][n],w):
                    conflict|=rename.get(a,b)!=b or reverse.get(b,a)!=a;rename[a]=b;reverse[b]=a
            if conflict:assert not forecast['passed']and forecast['reason']=='training input pattern not identified'
            else:
                _,states=ind.decode({n:r[:src['cuts'][n]]for n,r in src['rows'].items()},unknown['key'],9,3)
                predictions={n:ind.encrypt([rename[h]for h in w[src['cuts'][n]:]],unknown['key'],states[n])for n,w in src['inputs'].items()}
                truth={n:r[src['cuts'][n]:]for n,r in src['rows'].items()};assert predictions==forecast['predictions']and (predictions==truth)==forecast['passed']
        outcomes.append(dict(status=unknown['status'],gate=forecast['passed'],ties=tiecount,branches=unknown['branches'],conflicts=unknown['conflicts'],search_start=unknown['search_start'],model_fingerprint=fingerprint))
    if not rec['gate']:assert not rec['actual']
    out=dict(passed=True,tiny_chart_counts=tinycounts,source_prefix_graphs=[s['graph']for s in sources],known_assignments=valuations,outcomes=outcomes,
        actual_unrun=not bool(rec['actual']),result_sha256=sha(HERE/'result.json'),checker_sha256=sha(Path(__file__)),independent_ground_evaluator_sha256=sha(indpath),seconds=time.monotonic()-begin)
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
