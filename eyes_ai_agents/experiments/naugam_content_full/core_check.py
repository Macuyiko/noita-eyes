import gc,hashlib,itertools,json,random,re,time
from encode import HERE,ROOT,sha,digest
from oracle import physical_model,scan_cnf,parse_model
import bare_core

def packed(x):return json.dumps(x,separators=(',',':')).encode()+b'\n'
def move(loc,code,d,n):
    x=loc[code];y=(x+d)%n;other=next(c for c,q in loc.items()if q==y);out=loc.copy();out[code],out[other]=y,x
    return out

def proof_check():
    start=time.perf_counter();data=json.loads((HERE/'proof.json').read_bytes());assert data['status']=='PASS'
    for p,v in data['hashes'].items():assert sha(ROOT/p)==v,p
    records={(r['n'],r['d'],r['s'],tuple(r['first'])):r for r in data['cases']};count=0;total=0
    for n in [5,7,9]:
        keys=[list(range(n)),list(reversed(range(n)))];assert data['source_roots'][str(n)]==keys;k=n//2
        for first in itertools.combinations(range(n),2):
            for s in range(n):
                for d in range(n):
                    rec=records.pop((n,d,s,first));answers=[]
                    for key in keys:
                        states=[move({c:i for i,c in enumerate(key)},key[h],d,n)for h in first];headers={key[h]for h in first};canon={c:i for i,c in enumerate(key)}
                        changed={c for c in key if states[0][c]!=states[1][c]}-headers
                        assert changed=={key[(h+d)%n]for h in first}-headers
                        counts=[0]*4;repeats=0;diverged=0;resync=0;dig=hashlib.sha256()
                        def walk(states,labels,words,mismatch):
                            nonlocal repeats,diverged,resync
                            t=len(labels);clock=(t+1)*s%n
                            allowed=[c for c in key if c not in headers and all((p[c]+clock)%n<k for p in states)]
                            for c in sorted(allowed,key=canon.__getitem__):
                                heads=[(p[c]+clock)%n for p in states];word=[w+[h]for w,h in zip(words,heads)];prefix=labels+[c]
                                observed=mismatch if mismatch is not None else(t if heads[0]!=heads[1]else None)
                                predicted=next((u for u,label in enumerate(prefix)if label in changed),None);assert observed==predicted
                                counts[t]+=1;repeats+=c in labels;diverged+=observed is not None;resync+=observed is not None and observed<t and heads[0]==heads[1]
                                dig.update(packed([[canon[c]for c in prefix],word,observed]))
                                if t<3:walk([move(p,c,d,n)for p in states],prefix,word,observed)
                        walk(states,[],[[],[]],None)
                        answers.append(dict(depth_counts=counts,repeated_label_cases=repeats,diverged_prefix_cases=diverged,resynced_head_cases=resync,trace_sha256=dig.hexdigest()))
                    assert answers[0]==answers[1]
                    for field,v in answers[0].items():assert rec[field]==v
                    count+=1;total+=sum(answers[0]['depth_counts']);assert time.perf_counter()-start<90
    assert not records and count==4195 and total==262076
    sharp=data['sharp83'];assert sharp['words'][0][1:]==[36,36]and sharp['words'][8][1:]==[0,36]and sharp['words'][7][1:]==[36,0]
    for c in data['premise_controls']:
        n,d,s,k=c['parameter'];P={key[(word[0]+d)%n]for key,word in zip(c['keys'],c['words'])};rows=[]
        for key,word in zip(c['keys'],c['words']):
            loc={label:q for q,label in enumerate(key)};row=[]
            for t,h in enumerate(word):
                code=next(label for label,q in loc.items()if(q+t*s)%n==h);row.append(code);loc=move(loc,code,d,n)
            rows.append(row)
        assert rows==c['rows']and rows[0][1]==rows[1][1]and rows[0][1]not in P and c['words'][0][1]!=c['words'][1][1]
    return dict(status='PASS',configurations=count,prefixes=total,physical_prefix_replays=2*total,resync_cases=data['resynced_head_cases'],seconds=time.perf_counter()-start)

def pairs(rows):
    result=[]
    for i in range(len(rows)):
        for j in range(i+1,len(rows)):
            if rows[i][0]==rows[j][0]:continue
            end=min(len(rows[i]),len(rows[j]))
            for t in range(1,end):
                if rows[i][t]!=rows[j][t]or rows[i][t]in [rows[i][0],rows[j][0]]:end=t;break
            if end>1:result.append([i,j,end])
    return result

def exact(tag):
    z=json.loads((HERE/(tag+'_schema.json')).read_bytes());c,base=bare_core.build(z['rows'],z['parameter'])
    assert z['physical_variables']==base['variables']and z['physical_clauses']==base['clauses']
    for field in ['root','heads','edges','paths','states','operations','initial_head_cap','body_head_cap']:assert z[field]==json.loads(json.dumps(base[field])),field
    n,d,s,k=z['parameter'];pairlist=pairs(z['rows']);extent={}
    for i,j,end in pairlist:
        for panel in [i,j]:extent[panel]=max(extent.get(panel,0),end-1)
    nv=base['variables']+1;count=0;channels=[];hits={}
    with (HERE/(tag+'.cnf')).open('rb')as stream:
        assert next(stream).split()==[b'p',b'cnf',str(z['variables']).encode(),str(z['clauses']).encode()]
        def clause(seq):
            nonlocal count
            assert next(stream)==(' '.join(map(str,seq))+' 0\n').encode(),(tag,count);count+=1
        for seq in c.clauses:clause(seq)
        del c;gc.collect();false=None
        if pairlist:false=nv;nv+=1;clause([-false])
        for panel in sorted(extent):
            bits=list(range(nv,nv+z['width']));nv+=z['width'];head=z['heads'][z['paths'][panel][0]];assert len(head)==n
            for h in range(n):
                for b,proxy in enumerate(bits):
                    root=z['root'][(h+d)%n][b];clause([-head[h],-proxy,root]);clause([-head[h],proxy,-root])
            tests=[];lookup={}
            for code in sorted(set(z['rows'][panel][1:extent[panel]+1])):
                u=nv;nv+=1;tests.append([code,u]);lookup[code]=u
                for b,v in enumerate(bits):clause([-u,v if code&(1<<b)else-v])
                clause([u]+[-v if code&(1<<b)else v for b,v in enumerate(bits)])
            flags=[];previous=false
            for t in range(1,extent[panel]+1):
                q=nv;nv+=1;u=lookup[z['rows'][panel][t]];clause([-previous,q]);clause([-u,q]);clause([previous,u,-q]);flags.append(q);hits[panel,t]=q;previous=q
            channels.append(dict(panel=panel,bits=bits,tests=tests,hits=flags))
        for i,j,end in pairlist:
            for t in range(1,end):
                A=z['heads'][z['paths'][i][t]];B=z['heads'][z['paths'][j][t]];a=hits[i,t];b=hits[j,t]
                pa=hits[i,t-1]if t>1 else false;pb=hits[j,t-1]if t>1 else false
                for h in range(k):
                    clause([a,b,-A[h],B[h]]);clause([a,b,A[h],-B[h]])
                    clause([pa,pb,-a,-A[h],-B[h]]);clause([pa,pb,-b,-A[h],-B[h]])
        assert count==z['uniqueness_base_clauses']and nv==z['variables']+1
    assert dict(pairs=pairlist,false=false,channels=channels)==z['causal']
    assert z['causal_added_clauses']==count-base['clauses']
    return dict(tag=tag,physical_variables=base['variables'],variables=z['variables'],physical_clauses=base['clauses'],clauses=count,
        added_variables=z['variables']-base['variables'],added_clauses=z['causal_added_clauses'],eligible_pair_cells=sum(end-1 for i,j,end in pairlist))

def stationary(rows,key,param):
    n,d,s,k=param;words=[]
    for row in rows:
        pos={c:q for q,c in enumerate(key)};word=[]
        for t,c in enumerate(row):
            h=(pos[c]+t*s)%n
            if h>=(n if t==0 else k):return None
            word.append(h);pos=move(pos,c,d,n)
        words.append(word)
    return words

def small_check():
    from pysat.solvers import Solver
    from pysat.formula import CNF
    pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    for p,v in pre['hashes'].items():assert sha(ROOT/p)==v,p
    total=0;reports=[]
    for rec in pre['cases']:
        expected=[]
        for key in itertools.permutations(range(rec['parameter'][0])):
            total+=1
            if stationary(rec['rows'],key,rec['parameter'])is not None:expected.append(list(key))
        assert expected==rec['valid_keys'];tag=rec['tag'];reports.append(exact(tag));z=json.loads((HERE/(tag+'_schema.json')).read_bytes());found=[]
        with Solver(name='cadical195',bootstrap_with=CNF(from_file=str(HERE/(tag+'.cnf'))).clauses)as solver:
            while solver.solve():
                m={abs(v):v>0 for v in solver.get_model()};t=bytearray([0]+[m[v]for v in range(1,z['variables']+1)])
                scan_cnf(HERE/(tag+'.cnf'),t);found.append(physical_model(z,t)['key']);solver.add_clause([-v if t[v]else v for bits in z['root']for v in bits])
        assert sorted(found)==expected
    assert total==15480 and len(pre['cases'][0]['valid_keys'])==48 and not pre['cases'][1]['valid_keys']
    reports.append(exact('sharp83'));z=json.loads((HERE/'sharp83_schema.json').read_bytes());t=(HERE/'sharp83_known.bin').read_bytes();scan_cnf(HERE/'sharp83.cnf',t);physical_model(z,t)
    return dict(status='PASS',roots=total,formulas=reports,headerdouble_legal=True,resync_preserved=True)

def regenerate(actual):
    n,d,s,k=83,36,1,37;boards=[list(range(n))for _ in actual];root=[None]*n;origins={};words=[[]for _ in actual];records=[]
    for i,row in enumerate(actual):
        h=k+i;root[h]=row[0];origins[row[0]]=h;words[i].append(h);boards[i][h],boards[i][(h+d)%n]=boards[i][(h+d)%n],boards[i][h]
    for t in range(1,6):
        for code in sorted({row[t]for row in actual}):
            group=[i for i,row in enumerate(actual)if row[t]==code]
            if code not in origins:
                candidates=[]
                for h in range(k):
                    slot=(h-t*s)%n;tokens=[boards[i][slot]for i in group]
                    if len(set(tokens))==1 and root[tokens[0]]is None:candidates.append((h,tokens[0]))
                assert candidates;h,token=candidates[0];root[token]=code;origins[code]=token;heads=[h]*len(group)
            else:heads=[(boards[i].index(origins[code])+t*s)%n for i in group]
            records.append(dict(raw=t,code=code,panels=group,heads=heads,origin=origins[code]))
            for i,h in zip(group,heads):
                assert h<k;words[i].append(h);x=(h-t*s)%n;y=(x+d)%n;boards[i][x],boards[i][y]=boards[i][y],boards[i][x]
    rng=random.Random(898000);remaining=sorted(set(range(n))-{c for c in root if c is not None});rng.shuffle(remaining)
    for q,c in zip([q for q,c in enumerate(root)if c is None],remaining):root[q]=c
    for i,row in enumerate(actual):words[i]+=[rng.randrange(k)for _ in range(len(row)-6)]
    return root,words,records

def source_check():
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());actual=[raw['full'][n]for n in raw['names']];assert sum(map(len,actual))==1036
    src=json.loads((HERE/'source.json').read_bytes());key,words,records=regenerate(actual)
    assert src['key']==key and src['words']==words and src['construction']==records and src['seed']==898000 and src['parameter']==[83,36,1,37]
    assert src['nonce_heads']==list(range(37,46))and all(w[0]>=37 for w in words)
    assert {c for row in src['rows']for c in row}==set(range(83))and all(row[:6]==r[:6]for row,r in zip(src['rows'],actual))
    assert not any(a==b for row in src['rows']for a,b in zip(row[1:],row[2:]))and stationary(src['rows'],key,src['parameter'])==words
    z=json.loads((HERE/'control_schema.json').read_bytes());assert z['rows']==src['rows']and len(z['states'])==1037 and sum(map(len,z['rows']))==1036
    assert z['initial_head_cap']==83 and z['body_head_cap']==37
    assert not any(field in z for field in ['opening_groups','majority_channels','horizon_rules','cores'])
    t=(HERE/'control_known.bin').read_bytes();scan_cnf(HERE/'control.cnf',t);physical=physical_model(z,t);assert physical['key']==key and physical['inputs']==words
    return dict(key_sha256=digest(key),words_sha256=digest(words),rows_sha256=digest(src['rows']),known_states=1037)

def native(rec):
    tag=rec['tag'];c=rec['container'];host=c['HostConfig'];state=c['State'];assert not state['Running']and not state['OOMKilled']and not rec['external_stop']
    assert host['NanoCpus']==12*10**9 and host['Memory']==24*2**30 and c['Image']=='sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06'
    assert len(c['Mounts'])==1 and c['Mounts'][0]['Destination']=='/input'and not c['Mounts'][0]['RW']and all(p.suffix=='.cnf'for p in(HERE/'inputs').iterdir())
    for arg in ['-c=16','-solver=k','-shr-strat=1','-gshr-strat=-1']:assert arg in rec['args']
    if tag in ['actual','control']:assert '-t=600'in rec['args']
    assert sha(HERE/(tag+'.log'))==rec['log_sha256'];z=json.loads((HERE/(tag+'_schema.json')).read_bytes())
    assert sha(HERE/(tag+'.cnf'))==sha(HERE/'inputs'/(tag+'.cnf'))==z['cnf_sha256']
    log=re.sub(r'\x1b\[[0-9;]*m','',(HERE/(tag+'.log')).read_text());assert re.findall(r'^s\s+(SATISFIABLE|UNSATISFIABLE|UNKNOWN)\s*$',log,re.M)[-1]==rec['status'];physical=None
    if rec['status']=='SATISFIABLE':
        t=parse_model(HERE/(tag+'.log'),z['variables']);scan_cnf(HERE/(tag+'.cnf'),t);physical=physical_model(z,t)
        assert stationary(z['rows'],physical['key'],z['parameter'])==physical['inputs']and physical==rec['validation']['physical']and t==(HERE/(tag+'_returned.bin')).read_bytes()
    stats=re.findall(r'^c\| K(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)',log,re.M)
    return dict(tag=tag,status=rec['status'],native_seconds=float(re.search(r'Resolution time:\s*([\d.]+)',log)[1]),workers_with_conflicts=sum(int(r[1])>0 for r in stats),conflicts=sum(int(r[1])for r in stats)),physical

def main():
    start=time.perf_counter();r=json.loads((HERE/'result.json').read_bytes());assert r['status']=='TERMINAL'
    for p,v in r['hashes'].items():assert sha(ROOT/p)==v,p
    proof=proof_check();small=small_check();src=source_check();formulas=[exact('control')]
    for rec in r['smokes']:native(rec)
    source=json.loads((HERE/'source.json').read_bytes());reports=[];gate=False
    for rec in r['outcomes']:
        report,physical=native(rec)
        if report['tag']=='control':
            assert report['status']!='UNSATISFIABLE'
            if physical is not None:report.update(key_equal=physical['key']==source['key'],heads_equal=physical['inputs']==source['words']);gate=report['key_equal']and report['heads_equal']
        elif report['tag']=='actual':
            assert gate;formulas.append(exact('actual'));raw=json.loads((ROOT/'data/corpus.json').read_bytes());z=json.loads((HERE/'actual_schema.json').read_bytes());assert z['rows']==[raw['full'][n]for n in raw['names']]and sum(map(len,z['rows']))==1036
        reports.append(report)
    assert r['strict_gate']==gate and r['actual_run']==gate and len(reports)==1+int(gate)
    paths=[HERE/name for name in ['PLAN.md','check.py','proof.json','preflight.json','result.json','source.json','control_known.bin','before_native.json','manifest.json']]+list(HERE.glob('*.log'))+list(HERE.glob('*_native.json'))
    audit=dict(status='PASS',proof=proof,small=small,source=src,formulas=formulas,outcomes=reports,strict_gate=gate,actual_run=gate,seconds=time.perf_counter()-start,hashes={str(p.relative_to(ROOT)):sha(p)for p in paths})
    assert not(HERE/'audit.json').exists();(HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(dict(status='PASS',outcomes=reports,seconds=audit['seconds'])))
if __name__=='__main__':main()
