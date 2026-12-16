import collections,hashlib,itertools,json,math,random,re,string,unicodedata
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def canonical(q):
    n=len(q);a=pow((q[1]-q[0])%n,-1,n);return [((v-q[0])*a)%n for v in q]
def inverse_order(order):return [order.index(v) for v in range(len(order))]
def hist(ep,q):
    counts=collections.Counter((q[b]-q[a])%len(q) for a,b in ep);return [counts[d] for d in range(len(q))]
def score(ep,q):return math.fsum(v*math.log(v) for v in hist(ep,q) if v)
def exact_float_score(ep,q):
    out=0.
    for v in hist(ep,q):out+=v*math.log(v) if v else 0.
    return out
def epairs(raw):return [(row[i-1],row[i]) for row in raw.values() for i in range(1,2*len(row)//3)]
def component(succ):
    result={}
    for start in range(len(succ)):
        if start in result:continue
        at=start
        while at not in result:result[at]=start;at=succ[at]
        assert result[at]==start
    return result
def check_init(matrix,result):
    n=len(matrix);successor=result['assignment'][:]
    assert sorted(successor)==list(range(n)) and all(i!=v for i,v in enumerate(successor))
    assert result['assignment_weight']==sum(matrix[i][successor[i]] for i in range(n))
    for a,b,delta in result['patches']:
        labels=component(successor);choices=[]
        for i in range(n):
            for j in range(i+1,n):
                if labels[i]!=labels[j]:choices.append((matrix[i][successor[j]]+matrix[j][successor[i]]-matrix[i][successor[i]]-matrix[j][successor[j]],-i,-j))
        expected=max(choices);assert expected==(delta,-a,-b)
        successor[a],successor[b]=successor[b],successor[a]
    assert len(set(component(successor).values()))==1 and successor==result['successor']
    order=[0]
    while successor[order[-1]]!=0:order.append(successor[order[-1]])
    assert order==result['order'] and sorted(order)==list(range(n))
def block_schedule(n,count,seed):
    rng=random.Random(seed);moves=[];u=[]
    for _ in range(count):
        kind=rng.randrange(10);a,b,c=sorted(rng.sample(range(1,n+1),3));moves.append([0 if kind<6 else 1 if kind<8 else 2,a,b,c]);u.append(rng.random())
    return np.array(moves,np.int64),np.array(u)
def main():
    r=json.loads((P/'result.json').read_text());assert r['terminal'] and r['actual_fits']==r['character_fits']==0
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h
    pre=r['preflight']
    for tiny in pre['tiny']:
        m=tiny['matrix'];check_init(m,tiny['result']);n=len(m)
        optimum=max(sum(m[i][p[i]] for i in range(n)) for p in itertools.permutations(range(n)) if all(i!=p[i] for i in range(n)))
        assert tiny['result']['assignment_weight']==optimum
    for ideal in pre['ideals']:
        q=ideal['q'];n=len(q);m=[[0]*n for _ in range(n)]
        for i in range(n):m[i][q.index((q[i]+ideal['step'])%n)]=100
        check_init(m,ideal['result']);assert canonical(inverse_order(ideal['result']['order']))==canonical(q)
    # Reproduce every proposed move and acceptance in all64 short native traces.
    for case in pre['short']:
        ep=[tuple(e) for e in case['pairs']];order=case['start'][:];current=exact_float_score(ep,inverse_order(order));best=current;bestorder=order[:]
        moves,uniforms=block_schedule(7,100,case['seed']);assert moves.tolist()==case['moves'] and uniforms.tolist()==case['uniforms']
        for j,(kind,a,b,c) in enumerate(moves.tolist()):
            if kind==0:trial=order[:a]+order[b:c]+order[a:b]+order[c:]
            elif kind==1:trial=order[:a]+list(reversed(order[a:c]))+order[c:]
            else:trial=order[:];trial[a],trial[c-1]=trial[c-1],trial[a]
            value=exact_float_score(ep,inverse_order(trial));temperature=10.*((.05/10.)**(j/99));take=value>=current or uniforms[j]<math.exp((value-current)/temperature)
            assert bool(take)==case['flags'][j]
            if take:
                order=trial;current=value
                if value>best:best=value;bestorder=order[:]
            assert order==case['traces'][j]
        assert order==case['final_order'] and bestorder==case['best_order'] and abs(best-case['best_score'])<1e-9 and abs(current-case['final_score'])<1e-9
    rows=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,rows.values()))==1036
    data=(ROOT/'experiments/homophonic_language/resources/en.txt').read_text(encoding='utf-8-sig');a=re.search(r'^\*\*\* START OF .*\*\*\*\s*$',data,re.M);b=re.search(r'^\*\*\* END OF .*\*\*\*\s*$',data,re.M)
    alpha=string.ascii_lowercase+string.digits+' ';body=unicodedata.normalize('NFC',data[a.end():b.start()]).lower();body=re.sub(' +',' ',''.join(c if c in alpha[:-1] else ' ' for c in body)).strip();values=[alpha.index(c) for c in body];reserve=values[8*len(values)//10:];at=(len(reserve)-1027)//2;f=r['fixture'];assert at==f['source_offset'];plain={}
    for name,row in rows.items():plain[name]=reserve[at:at+len(row)-1];at+=len(row)-1
    assert plain==f['plaintext'];rng=random.Random(339001);q=rng.sample(range(83),83);increments=rng.sample(range(1,83),37);assert q==f['q'] and increments==f['increments'] and digest([q,increments])==f['key_sha256']
    raw={}
    for name,text in plain.items():
        prev=rng.randrange(83);out=[prev]
        for ch in text:prev=q.index((q[prev]+increments[ch])%83);out.append(prev)
        raw[name]=out
    assert raw==f['raw'] and digest(raw)==f['input_sha256']
    perm=random.Random(339002).sample(range(83),83);assert perm==f['renaming'];assert f['renamed']=={name:[perm[c] for c in row] for name,row in raw.items()}
    assert f['renamed_q']==[q[perm.index(c)] for c in range(83)]
    hashes={};summary=[]
    for i,entry in enumerate(r['fits']):
        view=entry['view'];source=f[view];ep=epairs(source);assert len(ep)==679;result=entry['result'];m=[[0]*83 for _ in range(83)]
        for a,b in ep:m[a][b]+=1
        assert m==result['matrix'];check_init(m,result['initialization']);truth=canonical(q if view=='raw' else f['renamed_q'])
        for label,arm in result['arms'].items():
            freeze=json.loads((P/f'{view}.{label}.freeze.json').read_text());assert all(arm[k]==v for k,v in freeze.items())
            assert arm['status']=='COMPLETE' and len(arm['restarts'])==8
            for j,record in enumerate(arm['restarts']):
                seed=339100+1000*i+(0 if label=='cycle_blocks' else 100000)+j;assert seed==record['seed']
                for name in ['start_q','q','final_q']:assert sorted(record[name])==list(range(83))
                assert abs(score(ep,record['q'])-record['score'])<1e-6 and abs(score(ep,record['final_q'])-record['final_score'])<1e-6
                if label=='cycle_blocks':
                    assert record['start_q']==inverse_order(result['initialization']['order']);moves,u=block_schedule(83,250000,seed);h=hashlib.sha256(moves.astype('<i8').tobytes()+u.astype('<f8').tobytes()).hexdigest()
                else:
                    assert record['start_q']==[0,1]+random.Random(seed).sample(range(2,83),81);rs=np.random.RandomState(seed);aa=rs.randint(81,size=250000).astype(np.int64)+2;offset=rs.randint(1,81,size=250000);bb=2+((aa-2+offset)%81);u=rs.random_sample(250000);h=hashlib.sha256(aa.astype('<i8').tobytes()+bb.astype('<i8').tobytes()+u.astype('<f8').tobytes()).hexdigest()
                assert h==record['schedule_sha256']
            best=max(range(8),key=lambda j:arm['restarts'][j]['score']);assert best==arm['selected'] and arm['q']==arm['restarts'][best]['q']
            assert arm['canonical_matches']==sum(a==b for a,b in zip(canonical(arm['q']),truth)) and abs(arm['true_score']-score(ep,truth))<1e-6
            hashes[view+'/'+label]=digest(arm['q']);summary.append({'view':view,'arm':label,'q_matches':arm['canonical_matches'],'score':arm['score'],'true_score':arm['true_score'],'seconds':arm['seconds']})
    gate=all(e['result']['arms']['cycle_blocks']['canonical_matches']==83 for e in r['fits']);assert gate==r['gate']
    out={'status':'PASS','result_sha256':sha(P/'result.json'),'checker_sha256':sha(Path(__file__)),'retained_restart_keys':32,'short_proposals_replayed':6400,'selected_key_sha256':hashes,'plaintext_sha256':digest(plain),'summary':summary,
        'scope':'Independent source/wheel/Counter scoring, tiny assignment/patch certificates, every short block move, all retained best-final keys/selection/schedules. Full8m trajectories not replayed; short independent replay AFTER fits, a protocol timing deviation.'}
    (P/'check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
