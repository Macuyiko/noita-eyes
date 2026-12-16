import json,random,time
from encode import HERE,ROOT,sha,digest
from oracle import physical_model,scan_cnf,bits_value
import core_check

def reused_semantics():
    parent=ROOT/'experiments/naugam_nonce_causal';a=json.loads((parent/'audit.json').read_bytes());assert a['status']=='PASS'
    for p,v in a['hashes'].items():assert sha(ROOT/p)==v,p
    assert a['proof']['configurations']==4195 and a['small']['roots']==15480
    for name in ['bare_core.py','bare_oracle.py','encode.py','oracle.py']:assert sha(HERE/name)==sha(parent/name),name
    assert sha(HERE/'core_check.py')==sha(parent/'check.py')
    for name in ['proof.json','preflight.json','sharp83.cnf','sharp83_schema.json','sharp83_known.bin']:assert sha(HERE/name)==sha(parent/name)
    for path in parent.glob('tiny*.cnf'):assert sha(HERE/path.name)==sha(path)
    for path in parent.glob('tiny*_schema.json'):assert sha(HERE/path.name)==sha(path)
    return dict(status='PASS',proof_configs_reused=4195,proof_prefixes_reused=262076,tiny_roots_reused=15480,source_audit_sha256=sha(parent/'audit.json'))

def old_prefix():
    old=ROOT/'experiments/naugam_full_nonce';original=json.loads((old/'actual_schema.json').read_bytes());z=json.loads((HERE/'actual_schema.json').read_bytes())
    assert original['parameter']==z['parameter']==[83,33,8,41]
    assert original['variables']==z['physical_variables']==709030 and original['clauses']==z['physical_clauses']==3399632
    for field in ['root','heads','edges','paths','states','operations','rows','initial_head_cap','body_head_cap']:assert original[field]==z[field],field
    assert sha(old/'actual.cnf')==original['cnf_sha256']
    with (old/'actual.cnf').open('rb')as a,(HERE/'actual.cnf').open('rb')as b:
        next(a);next(b);count=0
        for line in a:assert line==next(b);count+=1
    assert count==3399632
    r=json.loads((old/'result.json').read_bytes());assert all(outcome['status']=='UNKNOWN'for outcome in r['outcomes'])
    return dict(old_experiment='N869',physical_clauses=count,physical_variables=709030,states=1037,all_bytes_equal=True,old_actual_status='UNKNOWN',old_control_status='UNKNOWN',old_result_sha256=sha(old/'result.json'))

def regenerate(actual):
    n,d,s,k=83,33,8,41;boards=[list(range(n))for _ in actual];root=[None]*n;origins={};words=[[]for _ in actual];records=[]
    for i,row in enumerate(actual):
        h=k+i;root[h]=row[0];origins[row[0]]=h;words[i].append(h);boards[i][h],boards[i][(h+d)%n]=boards[i][(h+d)%n],boards[i][h]
    root[15]=66;origins[66]=15;root[81]=5;origins[5]=81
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
    rng=random.Random(899000);remaining=sorted(set(range(n))-{c for c in root if c is not None});rng.shuffle(remaining)
    for q,c in zip([q for q,c in enumerate(root)if c is None],remaining):root[q]=c
    for i,row in enumerate(actual):words[i]+=[rng.randrange(k)for _ in range(len(row)-6)]
    return root,words,records

def source_certificate():
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());actual=[raw['full'][n]for n in raw['names']];assert sum(map(len,actual))==1036
    src=json.loads((HERE/'source.json').read_bytes());key,words,records=regenerate(actual)
    assert src['parameter']==[83,33,8,41]and src['seed']==899000 and src['key']==key and src['words']==words and src['construction']==records
    assert src['fixed_bindings']==[[15,66],[81,5]]and src['nonce_heads']==list(range(41,50))
    assert core_check.stationary(src['rows'],key,src['parameter'])==words
    assert all(row[:6]==r[:6]for row,r in zip(src['rows'],actual))and sum(map(len,src['rows']))==1036
    assert {c for row in src['rows']for c in row[1:]}==set(range(83))and {h for w in words for h in w[1:]}==set(range(41))
    assert not any(a==b for row in src['rows']for a,b in zip(row[1:],row[2:]))
    assert [w[1]for w in words]==[23]*9 and [w[2]for w in words]==[14]*7+[31,14]
    assert len({words[i][3]for i in range(3,9)})==1
    z=json.loads((HERE/'control_schema.json').read_bytes());truth=(HERE/'control_known.bin').read_bytes();scan_cnf(HERE/'control.cnf',truth);physical=physical_model(z,truth)
    assert physical['key']==key and physical['inputs']==words and physical['states_checked']==1037
    assert z['initial_head_cap']==83 and z['body_head_cap']==41 and not any(field in z for field in ['cores','opening_groups','majority_channels','horizon_rules'])
    channel=next(c for c in z['causal']['channels']if c['panel']==7);assert bits_value(channel['bits'],truth)==5 and [truth[v]for v in channel['hits'][:3]]==[0,1,1]
    assert words[6][1]==words[7][1]and words[6][2]!=words[7][2]and words[6][3]==words[7][3]
    return dict(key_sha256=digest(key),words_sha256=digest(words),rows_sha256=digest(src['rows']),body_heads=41,body_labels=83,states=1037,
        forced_exception_panel=7,partner_label=5,first_mismatch_raw=2,resync_raw=3,hit_flags_true=sum(truth[v]for c in z['causal']['channels']for v in c['hits']),
        full_recovery_exception_resync_branch_exercised=True,normal_word=words[6][:6],outlier_word=words[7][:6])

def main():
    start=time.perf_counter();r=json.loads((HERE/'result.json').read_bytes());assert r['status']=='TERMINAL'
    for p,v in r['hashes'].items():assert sha(ROOT/p)==v,p
    reused=reused_semantics();prefix=old_prefix();source=source_certificate();formulas=[core_check.exact('control'),core_check.exact('actual')]
    assert source['hit_flags_true']>=4
    for rec in r['smokes']:core_check.native(rec)
    src=json.loads((HERE/'source.json').read_bytes());reports=[];gate=False
    for rec in r['outcomes']:
        report,physical=core_check.native(rec)
        if report['tag']=='control':
            assert report['status']!='UNSATISFIABLE'
            if physical is not None:report.update(key_equal=physical['key']==src['key'],heads_equal=physical['inputs']==src['words']);gate=report['key_equal']and report['heads_equal']
        elif report['tag']=='actual':assert gate
        reports.append(report)
    assert r['strict_gate']==gate and r['actual_run']==gate and len(reports)==1+int(gate)
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());actual_schema=json.loads((HERE/'actual_schema.json').read_bytes());assert actual_schema['rows']==[raw['full'][n]for n in raw['names']]
    files=[HERE/name for name in ['PLAN.md','check.py','result.json','manifest.json','source.json','control_known.bin','before_native.json','old_physical_prefix.json']]+list(HERE.glob('*.log'))+list(HERE.glob('*_native.json'))
    a=dict(status='PASS',old_attempt_preserved=prefix,reused_semantics=reused,source=source,formulas=formulas,outcomes=reports,strict_gate=gate,actual_run=gate,seconds=time.perf_counter()-start,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in files})
    assert not(HERE/'audit.json').exists();(HERE/'audit.json').write_text(json.dumps(a,indent=2)+'\n');print(json.dumps(dict(status='PASS',outcomes=reports,seconds=a['seconds'])))
if __name__=='__main__':main()
