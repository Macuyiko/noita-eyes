import bisect,collections,hashlib,itertools,json,random
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def compatible(row,c,d):
    C=[i for i,x in enumerate(row)if i>0 and x==c];D=[i for i,x in enumerate(row)if i>0 and x==d]
    assert C
    if bisect.bisect_left(D,C[0])>1 or len(D)-bisect.bisect_right(D,C[-1])>1:return False
    return all(bisect.bisect_left(D,b)-bisect.bisect_right(D,a)==1 for a,b in zip(C,C[1:]))
def physical(word,key,param):
    n,d,s,k=param;loc={c:q for q,c in enumerate(key)};row=[];postnonce=None
    for t,h in enumerate(word):
        assert 0<=h<(n if t==0 else k);c=next(c for c,q in loc.items()if(q+t*s)%n==h);row.append(c)
        other=next(card for card,q in loc.items()if q==(loc[c]+d)%n);loc[c],loc[other]=loc[other],loc[c]
        if t==0:postnonce={q:c for c,q in loc.items()}
    return row,postnonce
def validate(row,n,stored):
    expected={}
    for c,count in collections.Counter(row[1:]).items():
        if count>=2:expected[str(c)]=[d for d in range(n)if d!=c and compatible(row,c,d)]
    assert expected==stored['neighbors']
    zero=sorted(int(c)for c,v in expected.items()if not v);assert zero==stored['zero_mate_labels']
    cert=stored['certificate']
    if cert:
        c=cert['card'];assert c==zero[0]and set(map(int,cert['forbidden_partners']))==set(range(n))-{c}
        for other,(a,b)in cert['forbidden_partners'].items():
            d=int(other);assert 0<a<b<len(row) and row[a]==row[b]and row[a]in(c,d)
            assert all(x not in(c,d)for x in row[a+1:b])and not compatible(row,c,d)
    return len(expected)
def small():
    count=0;outside=0
    for n in [5,7]:
        keys=itertools.permutations(range(n))if n==5 else[list(range(n)),list(reversed(range(n)))]
        for key in keys:
          for d in range(1,n):
           for k in range(1,min(d,n-d)+1):
            for first in range(n):
             for body in itertools.product(range(k),repeat=4):
                row,board=physical([first]+list(body),key,[n,d,0,k]);mate={}
                for h in range(k):mate[board[h]]=board[h+d];mate[board[h+d]]=board[h]
                for c in set(row[1:]):assert c in mate and compatible(row,c,mate[c])
                count+=1;outside+=first>=k
    assert count==24848 and outside==15448
    return dict(traces=count,nonce_outside_body_window=outside)
def main():
    r=json.loads((HERE/'result.json').read_bytes());assert r['status']=='COMPLETE'
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h,name
    src=json.loads((HERE/'source.json').read_bytes());assert sha(HERE/'source.json')==r['source_sha256']
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());rows=[raw['full'][n]for n in raw['names']];assert sum(map(len,rows))==1036
    checked=0
    for name,row,rec in zip(raw['names'],rows,r['panels']):
        assert name==rec['panel'];checked+=validate(row,83,rec)
        renamed=[(7*c+11)%83 for c in row]
        for c,neighbors in rec['neighbors'].items():
            assert sorted((7*d+11)%83 for d in neighbors)==[d for d in range(83)if d!=(7*int(c)+11)%83 and compatible(renamed,(7*int(c)+11)%83,d)]
    assert small()==r['tiny']
    rng=random.Random(908000);key=list(range(83));rng.shuffle(key);assert key==src['key']and src['parameter']==[83,41,0,41]
    words=[[41+i]+[rng.randrange(41)for _ in range(len(row)-1)]for i,row in enumerate(rows)];assert words==src['words']
    for word,expected,stored_mates in zip(words,src['rows'],src['true_mates']):
        row,post=physical(word,key,src['parameter']);assert row==expected
        mates={}
        for h in range(41):mates[post[h]]=post[h+41];mates[post[h+41]]=post[h]
        assert {str(c):d for c,d in mates.items()}==stored_mates
        assert all(compatible(row,c,mates[c])for c in set(row[1:]))
    assert len({c for row in src['rows']for c in row[1:]})==src['body_labels']==83
    for name in ['key','words','rows']:assert digest(src[name])==src[name+'_sha256']
    for boundary in r['boundaries']:
        assert boundary['status']=='COUNTEREXAMPLE';row,_=physical(boundary['word'],boundary['key'],boundary['parameter']);assert row==boundary['row']
        cert=boundary['certificate'];c=cert['card'];assert all(not compatible(row,c,d)for d in range(5)if d!=c)
    E1=rows[0];assert E1[23]==E1[49]==E1[59]==49
    a=sorted(set(E1[24:49]));b=sorted(set(E1[50:59]));assert not set(a)&set(b)
    human=dict(panel='E1',card=49,occurrences=[23,49,59],first_gap=[24,49],second_gap=[50,59],
               first_gap_symbols=a,second_gap_symbols=b,intersection=[],reason='fixed mate must occur in both gaps; no label can')
    assert all(v['zero_mate_labels']for v in r['panels'])and r['model_family_impossible']
    audit=dict(status='PASS',panel_pair_matrices_checked=True,repeated_card_domains=checked,tiny=r['tiny'],full1036_source_regenerated_and_replayed=True,source_body83_labels_confirmed=True,boundary_counterexamples_verified=True,
               human_obstruction=human,result_sha256=sha(HERE/'result.json'),source_sha256=sha(HERE/'source.json'),checker_sha256=sha(HERE/'check.py'))
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit,indent=2))
if __name__=='__main__':main()
