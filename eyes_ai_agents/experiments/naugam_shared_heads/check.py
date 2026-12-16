import collections,itertools,json,time
from core import HERE,ROOT,sha,digest,regular,propagate
from literal import regular as physical_regular,Literal
def decode(rows,key,param):
    n,d,s,k=param;answer=[]
    for row in rows:
        loc={c:q for q,c in enumerate(key)};word=[]
        for raw,c in enumerate(row):
            h=(loc[c]+raw*s)%n
            if h>=(n if raw==0 else k):return None
            word.append(h);other=next(card for card,q in loc.items()if q==(loc[c]+d)%n);loc[c],loc[other]=loc[other],loc[c]
        answer.append(word)
    return answer
def truth_positions(src):
    n,d,s,k=src['parameter'];answer=[]
    for row,word in zip(src['rows'],src['words']):
        board=src['key'][:];positions=[[board.index(c)for c in range(n)]]
        for c,h in zip(row,word):
            assert board[h]==c;j=(h+d)%n;board[h],board[j]=board[j],board[h];board=board[-s:]+board[:-s]if s else board
            positions.append([board.index(c)for c in range(n)])
        answer.append(positions)
    return answer
def verify_case(tag,rows,result,src=None):
    param=result['parameter'];n=param[0];H=[[(1<<(n if t==0 else param[3]))-1 for t in range(len(row))]for row in rows];R=[(1<<n)-1]*n
    reasons=0;contexts=0
    for item in result['history']:
        assert item['before_heads']==H and item['before_roots']==R
        beforeH=[row[:]for row in H];beforeR=R[:];cache={}
        def get(i,c):
            nonlocal contexts
            if(i,c)not in cache:
                cache[i,c]=physical_regular(rows[i],c,param,beforeH[i],beforeR[c]);contexts+=1
            return cache[i,c]
        for removal in item['removals']:
            if removal[0]=='head':
                _,i,t,c,removed=removal;S,Q,alive,F,B=get(i,c)
                assert removed and removed==H[i][t]&~S[t];H[i][t]&=S[t]
            else:
                _,c,i,removed=removal;S,Q,alive,F,B=get(i,c)
                assert removed and removed==R[c]&~Q;R[c]&=Q
            reasons+=1
        assert H==item['after_heads']and R==item['after_roots']
        for i,c in item['empty_constraints']:assert not get(i,c)[2]
        assert [[i,t]for i,row in enumerate(H)for t,v in enumerate(row)if not v]==item['empty_heads']
        assert [c for c,v in enumerate(R)if not v]==item['empty_roots']
        match=item['matching']
        if match['status']=='MATCHING':
            positions=match['positions'];assert sorted(positions)==list(range(n))and all(R[c]>>q&1 for c,q in enumerate(positions))
        else:
            union=0
            for c in match['cards']:union|=R[c]
            assert union.bit_count()<len(match['cards'])and match['slots']==[q for q in range(n)if union>>q&1]
        if src:
            assert all(R[c]>>src['key'].index(c)&1 for c in range(n))
            assert all(H[i][t]>>h&1 for i,word in enumerate(src['words'])for t,h in enumerate(word))
    assert H==result['heads']and R==result['roots']
    final_constraints=0;positions=truth_positions(src)if src else None
    if result['status']=='OPEN_RELAXATION':
        assert result['history'][-1]['before_heads']==H and result['history'][-1]['before_roots']==R
        for i,row in enumerate(rows):
          for c in range(n):
            L=physical_regular(row,c,param,H[i],R[c]);C=regular(row,c,param,H[i],R[c]);assert L==C
            supports,root,alive,F,B=L;assert alive and supports==H[i]and root==R[c];final_constraints+=1
            if positions is not None:assert all((F[t]&B[t])>>positions[i][t][c]&1 for t in range(len(row)+1))
    else:
        assert result['status']in['UNKNOWN','IMPOSSIBLE_RELAXATION']
        if result['status']=='IMPOSSIBLE_RELAXATION':assert any(result['history'][-1][k]for k in ['empty_constraints','empty_heads','empty_roots'])or result['history'][-1]['matching']['status']=='HALL_FAILURE'
    return dict(tag=tag,status=result['status'],sweeps=len(result['history']),removal_records=reasons,removed_head_bits=sum(v[-1].bit_count()for item in result['history']for v in item['removals']if v[0]=='head'),
                removed_root_bits=sum(v[-1].bit_count()for item in result['history']for v in item['removals']if v[0]=='root'),literal_reason_contexts=contexts,
                final_constraints_compared=final_constraints,narrowed_roots=[[c,v.bit_count()]for c,v in enumerate(R)if v.bit_count()<n],
                head_count_histogram=sorted(collections.Counter(v.bit_count()for row in H for v in row).items()),source_true_paths_verified=bool(src))
def preflight_check():
    pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    for name,h in pre['hashes'].items():assert sha(ROOT/name)==h,name
    # Exact n3local transition/support operations also agree with explicit
    # full-array permutations, not merely bitwise undo-transposition code.
    count=0
    from core import Bits
    for d,s in itertools.product(range(3),repeat=2):
        perm={}
        for h in range(3):
            deck=list(range(3));j=(h+d)%3;deck[h],deck[j]=deck[j],deck[h];deck=deck[-s:]+deck[:-s]if s else deck;perm[h]=[deck.index(q)for q in range(3)]
        fast=Bits(3,d,s)
        for F,B,H,emit in itertools.product(range(8),range(8),range(8),[False,True]):
            forward=backward=supported=0
            for h in range(3):
                if not H>>h&1:continue
                for q in range(3):
                    if(q==h)!=emit:continue
                    target=perm[h][q]
                    if F>>q&1:forward|=1<<target
                    if B>>target&1:backward|=1<<q
                    if F>>q&1 and B>>target&1:supported|=1<<h
            assert fast.forward(F,H,emit)==forward and fast.backward(B,H,emit)==backward and fast.support(F,B,H,emit)==supported;count+=1
    assert count==9216;total=0
    for rec in pre['tiny']:
        n=rec['parameter'][0];RU=[0]*n;HU=[[0]*len(row)for row in rec['rows']];valid=0
        for key in itertools.permutations(range(n)):
            total+=1;words=decode(rec['rows'],key,rec['parameter'])
            if words is None:continue
            valid+=1
            for q,c in enumerate(key):RU[c]|=1<<q
            for i,word in enumerate(words):
                for t,h in enumerate(word):HU[i][t]|=1<<h
        assert valid==rec['valid_keys']and RU==rec['root_union']and HU==rec['head_union']
        propagated=propagate(rec['rows'],rec['parameter'],cap=64,seconds=30)
        assert propagated['status']==rec['status']and len(propagated['history'])==rec['sweeps']
        verify_case(rec['tag'],rec['rows'],propagated)
        for item in propagated['history']:
            assert all(item['after_roots'][c]&v==v for c,v in enumerate(RU))
            assert all(item['after_heads'][i][t]&v==v for i,row in enumerate(HU)for t,v in enumerate(row))
    assert total==15360
    return dict(exhaustive_array_n3=count,complete_physical_roots=total)
def main():
    start=time.perf_counter();r=json.loads((HERE/'result.json').read_bytes());assert r['status']=='TERMINAL'
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h,name
    small=preflight_check();src=json.loads((ROOT/'experiments/naugam_nonce_resync_s8/source.json').read_bytes())
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());actual=[raw['full'][name]for name in raw['names']];assert sum(map(len,actual))==1036
    assert decode(src['rows'],src['key'],src['parameter'])==src['words']and src['parameter']==r['parameter']==[83,33,8,41]
    reports=[]
    for tag,rows in [('control',src['rows']),('actual',actual)]:
        path=HERE/(tag+'.json');assert sha(path)==r[tag+'_sha256'];case=json.loads(path.read_bytes())
        reports.append(verify_case(tag,rows,case,src if tag=='control'else None))
    assert [v['status']for v in reports]==[r['control_status'],r['actual_status']]
    a=dict(status='PASS',small=small,outcomes=reports,result_sha256=sha(HERE/'result.json'),checker_sha256=sha(HERE/'check.py'),seconds=time.perf_counter()-start)
    assert not(HERE/'audit.json').exists();(HERE/'audit.json').write_text(json.dumps(a,indent=2)+'\n');print(json.dumps(a,indent=2))
if __name__=='__main__':main()
