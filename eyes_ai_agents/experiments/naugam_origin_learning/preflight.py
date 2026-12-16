import itertools,json,math,time
from core import HERE,ROOT,call,loadlib,save,sha,decode,encrypt,check_suffix
from proofs import verify

def main():
    assert not(HERE/'preflight.json').exists();start=time.perf_counter();lib=loadlib()
    previous=json.loads((ROOT/'experiments/naugam_origin_dfs/preflight.json').read_bytes());reports=[];total=0;completionchecks=0
    for i,old in enumerate(previous['cases']):
        case=old['fixture'];rows=case['rows'];param=case['parameter'];p=param[0]
        allkeys=list(itertools.permutations(range(p)));expected=bytearray(decode(rows,key,param)is not None for key in allkeys)
        total+=len(allkeys);records=[]
        for learning in [False,True]:
            path=HERE/f'tiny{i}_suffix.bin';proof=HERE/f'tiny{i}_proof.bin'if learning else None
            rec=call(lib,rows,param,enumerate=True,learning=learning,dump=path if learning else None,proof=proof)
            assert rec['status']in [0,1]and rec['mask']==expected
            if not learning:assert rec['nodes']==old['modes'][-1]['nodes']
            rec.pop('mask');records.append(rec)
        check_suffix(path,rows,param);meta,reasons=verify(proof,rows,param,path)
        assert meta['count']==records[-1]['learned']
        for reason in reasons:
            for key in allkeys:
                if all(key[q]==label for label,q in reason['bindings']):
                    completionchecks+=1;assert decode(rows,key,param)is None
        if i==0:
            pieces=[call(lib,rows,param,enumerate=True,job=j,jobs=16)for j in range(16)]
            cover=bytearray(len(expected))
            for part in pieces:
                assert part['status']in [0,1]
                for j,v in enumerate(part['mask']):cover[j]+=v
            assert cover==expected
        reports.append(dict(fixture=case,valid_keys=int(sum(expected)),modes=records,proof=meta))
        print('TINY',i,'keys',sum(expected),'learned',meta['count'],flush=True)
    assert total==16230
    small=json.loads((ROOT/'experiments/naugam_flow29/controls.json').read_bytes())[0]
    source=json.loads((ROOT/'experiments/naugam_two_card_tree/sources.json').read_bytes())[1]
    guided=[]
    for tag,param,key,words in [('small',[29,12,2,14],small['key'],[w[:87]for w in small['words']]),
                               ('control',[83,34,7,41],source['key'],source['inputs'])]:
        rows=encrypt(words,key,param);rec=call(lib,rows,param,guide=key)
        assert rec['status']==1 and rec['first_key']==key and decode(rows,key,param)==words
        rec.pop('mask');guided.append(dict(tag=tag,semantic_hint_used=True,not_unknown_recovery=True,outcome=rec))
    files=[HERE/name for name in ['PLAN.md','search.c','search.dll','build.json','core.py','proofs.py','preflight.py']]
    files+=list(HERE.glob('tiny*_proof.bin'))+list(HERE.glob('tiny*_suffix.bin'))
    save('preflight.json',dict(status='PASS',cases=reports,root_permutations=total,consistent_completions_checked=completionchecks,
        partition16_disjoint_union=True,learning_off_nodes_equal_N884=True,guided_diagnostics=guided,
        seconds=time.perf_counter()-start,hashes={str(p.relative_to(ROOT)):sha(p)for p in files}))
if __name__=='__main__':main()
