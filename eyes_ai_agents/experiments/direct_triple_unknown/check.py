"""Independent literal codecs and complete known-key protobuf valuation."""
import collections,hashlib,itertools,json,re,time
from pathlib import Path
from google.protobuf import text_format
from ortools.sat import cp_model_pb2
from ortools.sat.python import cp_model
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def decode(rows,key,n,k):
    triples=list(itertools.combinations(range(n),k));out={};states={}
    for name,row in rows.items():
        head=list(range(n));word=[]
        for c in row:
            selected=set(key[c]);pos=tuple(i for i,a in enumerate(head)if a in selected)
            if pos==triples[0]:return None,None
            word.append(triples.index(pos)-1);head.sort(key=lambda a:a not in selected)
        out[name]=word;states[name]=head
    return out,states
def encrypt(word,key,state):
    n=len(state);k=len(key[0]);heads=list(itertools.combinations(range(n),k))[1:];inverse={frozenset(t):c for c,t in enumerate(key)};head=list(state);ct=[]
    for h in word:
        selected={head[i]for i in heads[h]};ct.append(inverse[frozenset(selected)]);head.sort(key=lambda a:a not in selected)
    return ct
def ground(name,src,fit):
    proto=cp_model_pb2.CpModelProto();text_format.Parse((HERE/(name+'_model.txt')).read_text(),proto)
    meta=json.loads((HERE/(name+'_meta.json')).read_bytes());assert sha(HERE/(name+'_model.txt'))==fit['model_sha256']and sha(HERE/(name+'_meta.json'))==fit['meta_sha256']
    assert len(proto.variables)==fit['variables']and len(proto.constraints)==fit['constraints']and not proto.solution_hint.vars and not proto.HasField('objective')
    n,k=meta['n'],meta['k'];key=src['key'];masks=[sum(1<<a for a in t)for t in key];triples=list(itertools.combinations(range(n),k));headmasks=[sum(1<<a for a in t)for t in triples[1:]]
    parent=meta['parent'];states=[list(range(n))];heads={};headids={};rootpaths={():0};pathmap={}
    for name,row in meta['rows'].items():
        prefix=();node=0;path=[]
        for c in row:
            prefix+=(c,)
            if prefix not in rootpaths:rootpaths[prefix]=len(rootpaths)
            child=rootpaths[prefix];assert parent[child]==[node,c];node=child;path.append(node)
        pathmap[name]=path
    assert pathmap==meta['paths']and len(rootpaths)==len(parent)
    for node in range(1,len(parent)):
        v,c=parent[node];old=states[v];selected=set(key[c]);head=tuple(i for i,a in enumerate(old)if a in selected);code=sum(1<<r for r in head)
        heads[node]=code;headids[node]=headmasks.index(code);states.append(sorted(old,key=lambda a:a not in selected))
    used=set(headids.values());assert len(used)<=41;values=[]
    for variable in proto.variables:
        parts=variable.name.split('_');kind=parts[0];args=list(map(int,parts[1:]))if len(parts)>1 else[]
        if kind=='b':c,a=args;value=int(a in key[c])
        elif kind=='m':value=masks[args[0]]
        elif kind=='d':c,a,b=args;value=int((a in key[c])!=(b in key[c]))
        elif kind=='o':node,a,b=args;value=int(states[node].index(a)<states[node].index(b))
        elif kind=='r':node,a=args;value=states[node].index(a)
        elif kind=='u':node,r=args;value=heads[node]>>r&1
        elif kind=='h':value=heads[args[0]]
        elif kind=='j':value=headids[args[0]]
        elif kind=='used':value=int(args[0]in used)
        else:assert len(variable.domain)==2 and variable.domain[0]==variable.domain[1];value=variable.domain[0]
        assert any(a<=value<=b for a,b in zip(variable.domain[::2],variable.domain[1::2]));values.append(value)
    def expression(e):return e.offset+sum(a*values[v]for v,a in zip(e.vars,e.coeffs))
    def literal(l):return bool(values[l])if l>=0 else not bool(values[-l-1])
    types=collections.Counter();active=0;tables={}
    for c in proto.constraints:
        kind=c.WhichOneof('constraint');types[kind]+=1
        if not all(literal(l)for l in c.enforcement_literal):continue
        active+=1
        if kind=='linear':
            v=sum(a*values[x]for x,a in zip(c.linear.vars,c.linear.coeffs));assert any(a<=v<=b for a,b in zip(c.linear.domain[::2],c.linear.domain[1::2]))
        elif kind=='all_diff':x=[expression(e)for e in c.all_diff.exprs];assert len(x)==len(set(x))
        elif kind=='element':e=c.element;i=expression(e.linear_index);assert 0<=i<len(e.exprs)and expression(e.linear_target)==expression(e.exprs[i])
        elif kind=='table':
            t=c.table;count=len(t.exprs);raw=tuple(t.values);cache=(count,raw)
            if cache not in tables:tables[cache]={raw[i:i+count]for i in range(0,len(raw),count)}
            contained=tuple(expression(e)for e in t.exprs)in tables[cache];assert contained!=t.negated
        else:raise AssertionError(kind)
    return dict(variables=len(values),constraints=len(proto.constraints),active_constraints=active,types=dict(types),observed_input_heads=len(used),assignment_sha256=digest(values))
def main():
    begin=time.monotonic();rec=json.loads((HERE/'result.json').read_bytes());sources=json.loads((HERE/'sources.json').read_bytes());tiny=json.loads((HERE/'tiny.json').read_bytes())
    for p,h in rec['hashes'].items():assert sha(ROOT/p)==h
    assert sum(map(len,json.loads((ROOT/'data/corpus.json').read_bytes())['full'].values()))==1036
    triples=list(itertools.combinations(range(4),2));tinycounts=[]
    for fixture in tiny:
        truth=set()
        for key in itertools.permutations(triples):
            word,_=decode(fixture['rows'],key,4,2)
            if word is not None and len({x for w in word.values()for x in w})<=3:truth.add(tuple(sum(1<<a for a in t)for t in key))
        assert truth==set(map(tuple,fixture['keys']));tinycounts.append(len(truth))
    for src in sources:
        assert digest(src['key'])==src['key_sha256'];word,states=decode(src['rows'],src['key'],9,3);assert word==src['inputs']
        for name,w in src['inputs'].items():assert encrypt(w,src['key'],list(range(9)))==src['rows'][name]
        coverage=[len({c for r in src['rows'].values()for c in r}),len({c for name,r in src['rows'].items()for c in r[:src['cuts'][name]]}),len({h for name,w in src['inputs'].items()for h in w[:src['cuts'][name]]})]
        assert coverage==src['coverage']and coverage[0]==84 and coverage[1]>=82 and coverage[2]==37
        assert src['cuts']=={name:4*len(r)//5 for name,r in src['rows'].items()}
    valuations=[];outcomes=[]
    for i,saved in enumerate(rec['sources']):
        src=sources[i];fit=saved['fit'];vals=ground(f'source{i}',src,fit);valuations.append(vals)
        assert fit['calls'][0]['pinned']and fit['calls'][0]['status']in ['OPTIMAL','FEASIBLE']
        for call in fit['calls']:
            tag=f'source{i}'+('_known'if call['pinned']else'_unknown');log=(HERE/(tag+'.log')).read_text()
            assert sha(HERE/(tag+'.log'))==call['log_sha256']and call['workers']==16
            assert bool(re.search(r'Starting search at [0-9.]+s',log))==bool(call['search_start'])
            if 'key'in call:
                word,states=decode({name:r[:src['cuts'][name]]for name,r in src['rows'].items()},call['key'],9,3)
                assert word==call['decoded']and len({x for w in word.values()for x in w})<=41 and digest(call['key'])==call['key_sha256']
        unknown=fit['calls'][-1];forecast=saved['recovery']
        replay=cp_model.CpModel();replay.proto.parse_text_format((HERE/(f'source{i}_model.txt')).read_text())
        fingerprint=re.search(r'model_fingerprint: (0x[0-9a-f]+)',replay.model_stats()).group(1)
        if not unknown['pinned']:
            log=(HERE/(f'source{i}_unknown.log')).read_text();assert re.search(r'model_fingerprint: (0x[0-9a-f]+)',log).group(1)==fingerprint
        if 'key'not in unknown:assert not forecast['passed']and forecast['reason']=='no unknown key'
        else:
            rename={};inverse={};conflict=False
            for name,w in unknown['decoded'].items():
                for a,b in zip(src['inputs'][name],w):
                    if rename.get(a,b)!=b or inverse.get(b,a)!=a:conflict=True
                    rename[a]=b;inverse[b]=a
            if conflict:assert not forecast['passed']and forecast['reason']=='training input pattern not identified'
            else:
                assert {int(k):v for k,v in forecast['rename'].items()}==rename
                _,states=decode({name:r[:src['cuts'][name]]for name,r in src['rows'].items()},unknown['key'],9,3)
                predictions={name:encrypt([rename[h]for h in w[src['cuts'][name]:]],unknown['key'],states[name])for name,w in src['inputs'].items()}
                truth={name:r[src['cuts'][name]:]for name,r in src['rows'].items()}
                assert predictions==forecast['predictions']and (predictions==truth)==forecast['passed']
        outcomes.append(dict(status=unknown['status'],pinned=unknown['pinned'],gate=forecast['passed'],branches=unknown['branches'],conflicts=unknown['conflicts'],search_start=unknown['search_start'],model_fingerprint=fingerprint))
    if not rec['gate']:assert not rec['actual']
    out=dict(passed=True,tiny_chart_counts=tinycounts,known_assignments=valuations,outcomes=outcomes,actual_unrun=not bool(rec['actual']),
        result_sha256=sha(HERE/'result.json'),checker_sha256=sha(Path(__file__)),seconds=time.monotonic()-begin)
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
