import itertools,json,random,time
from encode import HERE,ROOT,sha,digest
from oracle import scan_cnf,physical_model
import reference_core,core_check
stationary=core_check.stationary

def pins(rows,param,assignments):
    n,d,s,k=param;known={}
    for i,t,h in assignments:known[i,t]=h
    result=set()
    for i in range(len(rows)):
      for j in range(i+1,len(rows)):
        if rows[i][0]==rows[j][0]:continue
        slots=list(range(n))
        for t in range(1,min(len(rows[i]),len(rows[j]))):
            a=known.get((i,t));b=known.get((j,t));c=rows[i][t]
            if a is None or a!=b or c!=rows[j][t]or c in [rows[i][0],rows[j][0]]:break
            q=(a-t*s)%n;r=(q+d)%n;result.add((slots[q],c));slots[q],slots[r]=slots[r],slots[q]
    return [list(p)for p in sorted(result)]

def exact(tag):
    z=json.loads((HERE/(tag+'_schema.json')).read_bytes());cond=z['condition']
    base,b=reference_core.build(z['rows'],z['parameter'])
    for field,value in b.items():
        if field!='clauses':assert z[field]==json.loads(json.dumps(value)),field
    assert cond['base_clauses']==len(base.clauses)
    expected=pins(z['rows'],z['parameter'],cond['assignments']);assert expected==cond['pins'];units=[]
    for i,t,h in cond['assignments']:units.append([z['heads'][z['paths'][i][t]][h]])
    for q,c in expected:
        units.extend([[v if c>>bit&1 else-v]for bit,v in enumerate(z['root'][q])])
    assert units==cond['units'] and z['clauses']==len(base.clauses)+len(units)
    with (HERE/(tag+'.cnf')).open('rb')as stream:
        assert next(stream)==f"p cnf {z['variables']} {z['clauses']}\n".encode()
        for seq in itertools.chain(base.clauses,units):assert next(stream)==(' '.join(map(str,seq))+' 0\n').encode()
        assert not stream.read()
    assert sha(HERE/(tag+'.cnf'))==z['cnf_sha256']
    return dict(tag=tag,variables=z['variables'],base_clauses=len(base.clauses),clauses=z['clauses'],
                known_inputs=len(cond['assignments']),derived_root_bindings=len(expected),added_units=len(units),states=len(z['states']))

def small():
    from pysat.formula import CNF
    from pysat.solvers import Solver
    pre=json.loads((HERE/'preflight.json').read_bytes());total=0;reports=[]
    for rec in pre['cases']:
        z=json.loads((HERE/(rec['tag']+'_schema.json')).read_bytes());expected=[]
        for key in itertools.permutations(range(rec['parameter'][0])):
            total+=1;word=stationary(rec['rows'],key,rec['parameter'])
            if word is not None and all(word[i][t]==h for i,t,h in rec['assignments']):expected.append(list(key))
        assert expected==rec['valid_keys'];found=[]
        with Solver(name='cadical195',bootstrap_with=CNF(from_file=str(HERE/(rec['tag']+'.cnf'))).clauses)as solver:
            while solver.solve():
                m={abs(v):v>0 for v in solver.get_model()};truth=bytearray([0]+[m[v]for v in range(1,z['variables']+1)])
                scan_cnf(HERE/(rec['tag']+'.cnf'),truth);found.append(physical_model(z,truth)['key'])
                solver.add_clause([-v if truth[v]else v for bits in z['root']for v in bits])
        assert sorted(found)==expected;reports.append(dict(**exact(rec['tag']),valid_keys=len(found)))
    assert total==25560 and not reports[-1]['valid_keys']
    return dict(status='PASS',roots=total,formulas=reports)

def source():
    src=json.loads((HERE/'source.json').read_bytes());prior=json.loads((ROOT/'experiments/naugam_content_prefix/result.json').read_bytes())
    w=next(v for v in prior['accepted']['actual']if v['profile']==5);assert src['seed']==905000 and src['parameter']==[83,49,72,38]
    rng=random.Random(905000);key=[None]*83
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());actual=[raw['full'][n]for n in raw['names']]
    for q,c in w['bindings']:key[q]=c
    for q,row in zip(w['nonce_heads'],actual):key[q]=row[0]
    remaining=sorted(set(range(83))-{c for c in key if c is not None});assert len(remaining)==62;rng.shuffle(remaining)
    for q,c in zip([q for q,c in enumerate(key)if c is None],remaining):key[q]=c
    assert key==src['key']and src['nonce_heads']==w['nonce_heads']
    children=[{}];edges=[];paths=[];members={}
    for i,(row,extent)in enumerate(zip(actual,src['extents'])):
        node=0;path=[]
        for c in row[1:1+extent]:
            if c not in children[node]:child=len(children);children[node][c]=child;children.append({});edges.append([node,c,child])
            node=children[node][c];e=node-1;path.append(e);members.setdefault(e,[]).append(i)
        paths.append(path)
    assert edges==src['body_edges']and paths==src['body_paths']
    A=[19,7,8,18,30,8,18,30,19,7,4,30];B=[19,7,4,30];known={}
    for i,path in enumerate(paths):
        for t,h in enumerate(A if i<3 else B):known[path[t]]=h
    order=[]
    for kids in children:
        order+=sorted([child-1 for child in kids.values()],key=lambda e:(e not in known,e))
    assert [v['edge']for v in src['head_records']]==order
    locs=[None]*len(children);locs[0]={c:q for q,c in enumerate(key)};depth=[0]*len(children);used={};heads={}
    for rec in src['head_records']:
        e=rec['edge'];parent,code,child=edges[e];assert rec['parent']==parent and rec['child']==child and rec['members']==members[e]and rec['forced']==(e in known)
        t=depth[parent]+1;board=[None]*83
        for c,q in locs[parent].items():board[(q+t*72)%83]=c
        forbidden={key[q]for i in members[e]for q in [src['nonce_heads'][i],(src['nonce_heads'][i]+49)%83]}
        choices=[h for h in range(38)if h not in used.get(parent,set())and board[h]not in forbidden]
        assert digest(choices)==rec['choices_sha256']
        h=known[e]if e in known else rng.choice(choices);assert h==rec['head']and h in choices
        if e in known:assert board[h]==code
        heads[e]=h;used.setdefault(parent,set()).add(h);loc=locs[parent].copy();c=board[h]
        other=next(card for card,q in loc.items()if q==(loc[c]+49)%83);loc[c],loc[other]=loc[other],loc[c]
        locs[child]=loc;depth[child]=t
    words=[]
    for i,(row,path)in enumerate(zip(actual,paths)):
        word=[src['nonce_heads'][i]]+[heads[e]for e in path]
        word+=[rng.randrange(38)for _ in range(len(row)-len(word))];words.append(word)
    assert words==src['words'] and stationary(src['rows'],key,src['parameter'])==words
    assert sum(map(len,src['rows']))==1036 and len({c for r in src['rows']for c in r[1:]})==83 and len({h for w in words for h in w[1:]})==38
    assert all(a!=b for row in src['rows']for a,b in zip(row[1:],row[2:]))
    def lcp(a,b):return next((t for t,(x,y)in enumerate(zip(a[1:],b[1:]))if x!=y),min(len(a),len(b))-1)
    assert [lcp(src['rows'][i],src['rows'][j])for i,j in itertools.combinations(range(9),2)]==[lcp(actual[i],actual[j])for i,j in itertools.combinations(range(9),2)]
    assert all(row[:1+len(A if i<3 else B)]==actual[i][:1+len(A if i<3 else B)]for i,row in enumerate(src['rows']))
    z=json.loads((HERE/'control_schema.json').read_bytes());truth=(HERE/'control_known.bin').read_bytes()
    scan_cnf(HERE/'control.cnf',truth);p=physical_model(z,truth);assert p['key']==key and p['inputs']==words
    assert z['condition']['pins']==w['bindings']and len(z['condition']['assignments'])==60
    for name in ['key','words','rows']:assert digest(src[name])==src[name+'_sha256']
    return dict(status='PASS',seed905000_independently_regenerated=True,key_sha256=digest(key),words_sha256=digest(words),rows_sha256=digest(src['rows']),actual_prefix_cells=69,body_labels=83,body_heads=38,physical_states=p['states_checked'],reference_states=p['reference_states_checked'])

def main():
    start=time.perf_counter();r=json.loads((HERE/'result.json').read_bytes());assert r['status']=='TERMINAL'
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h,name
    pre=small();cert=source();formulas=[exact(tag)for tag in ['control','actual']]
    for rec in r['smokes']:core_check.native(rec)
    src=json.loads((HERE/'source.json').read_bytes());reports=[];gate=False
    for rec in r['outcomes']:
        report,p=core_check.native(rec)
        if rec['tag']=='control':
            assert report['status']!='UNSATISFIABLE'
            if p is not None:report.update(key_equal=p['key']==src['key'],heads_equal=p['inputs']==src['words']);gate=report['key_equal']and report['heads_equal']
        else:assert gate
        reports.append(report)
    assert r['strict_gate']==gate and r['actual_run']==gate and len(reports)==1+int(gate)
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());z=json.loads((HERE/'actual_schema.json').read_bytes());assert z['rows']==[raw['full'][n]for n in raw['names']]and sum(map(len,z['rows']))==1036
    paths=list(HERE.glob('*.py'))+list(HERE.glob('*.log'))+list(HERE.glob('*_native.json'))+[HERE/name for name in ['PLAN.md','result.json','before_native.json','manifest.json','preflight.json','source.json','control_known.bin']]
    a=dict(status='PASS',small=pre,source=cert,formulas=formulas,outcomes=reports,strict_gate=gate,actual_run=gate,seconds=time.perf_counter()-start,hashes={str(p.relative_to(ROOT)):sha(p)for p in paths})
    assert not(HERE/'audit.json').exists();(HERE/'audit.json').write_text(json.dumps(a,indent=2)+'\n');print(json.dumps(dict(status='PASS',outcomes=reports,seconds=a['seconds'])))
if __name__=='__main__':main()
