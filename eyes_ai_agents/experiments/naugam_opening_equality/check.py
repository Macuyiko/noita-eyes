import hashlib
import itertools as it
import json
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def position(x,h,d,s,n):
    partner=(h+d)%n
    if x==h:x=partner
    elif x==partner:x=h
    return(x+s)%n


def main():
    started=time.monotonic();result=json.loads((HERE/'result.json').read_bytes())
    for path,value in result['hashes'].items():assert sha(ROOT/path)==value,path
    total=0;reports=[]
    for case in result['cases']:
        n=case['n'];count=0;pairs=0;masks=0
        for mask in range(1,1<<n):
            shifted=((mask<<1)&((1<<n)-1))|(mask>>(n-1))
            if mask&shifted:continue
            masks+=1;read=[h for h in range(n)if mask>>h&1]
            for s in range(n):
                d=(1-s)%n
                for key in case['roots']:
                    assert sorted(key)==list(range(n));loc=[key.index(c)for c in range(n)]
                    for a,b in it.combinations(read,2):
                        pairs+=1
                        for card,x in enumerate(loc):
                            A=position(x,a,d,s,n);B=position(x,b,d,s,n)
                            if(mask>>A&1)and(mask>>B&1):
                                count+=1;assert A==B
                                assert x not in[a,b,(a+d)%n,(b+d)%n]
        assert (masks,pairs,count)==(case['read_sets'],case['branch_pairs'],case['common_second_cases'])
        reports.append(dict(n=n,common_second_cases=count));total+=count
    assert total==result['total_common_second_cases']==56248
    negative=result['counterexample'];n,d,s=negative['parameter'];outputs=[]
    for word in negative['words']:
        loc=[negative['key'].index(c)for c in range(n)];row=[]
        for h in word:
            row.append(loc.index(h));loc=[position(x,h,d,s,n)for x in loc]
        outputs.append(row)
    assert outputs==negative['ciphertext']==[[0,4],[1,4]]
    assert negative['words'][0][1]!=negative['words'][1][1]
    assert all(a!=b for row in outputs for a,b in zip(row,row[1:]))
    read=set(negative['read_set']);assert read&{(h+d+s)%n for h in read}
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());panels=[raw['full'][name]for name in raw['names']]
    assert sum(map(len,panels))==result['actual']['all_cells_loaded']==1036
    assert [r[0]for r in panels]==result['actual']['first']and len({r[0]for r in panels})==9
    assert [r[1]for r in panels]==result['actual']['second']==[66]*9
    assert not result['native_fit']and result['actual']['conditional_equal_heads_raw_position']==1
    audit=dict(status='PASS',common_second_cases=total,cases=reports,negative_control_invalidates_unconditional_claim=True,
        actual_head_equality_is_model_conditional=True,native_fit=False,seconds=time.monotonic()-started,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in[HERE/'check.py',HERE/'result.json']})
    target=HERE/'audit.json'
    if target.exists():
        frozen=json.loads(target.read_bytes())
        assert {k:v for k,v in frozen.items()if k!='seconds'}=={k:v for k,v in audit.items()if k!='seconds'}
        audit=frozen
    else:target.write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(audit,indent=2))


if __name__=='__main__':main()
