from pathlib import Path
import collections,hashlib,json,math,random,re,sys,unicodedata
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def norm(q):
    s=pow((q[1]-q[0])%len(q),-1,len(q));return [((v-q[0])*s)%len(q) for v in q]
def ep(rows):return [(row[t-1],row[t]) for row in rows.values() for t in range(1,(2*len(row))//3)]
def score(pairs,q):
    c=collections.Counter((q[b]-q[a])%len(q) for a,b in pairs)
    return math.fsum(n*math.log(n) for n in c.values())
def spectrum(matrix,saved):
    n=len(matrix);values=np.array([complex(a,b) for a,b in zip(saved['eigenvalues_real'],saved['eigenvalues_imag'])])
    vectors=np.array([[complex(a,b) for a,b in zip(row,im)] for row,im in zip(saved['eigenvectors_real'],saved['eigenvectors_imag'])])
    assert np.max(np.abs(np.array(matrix)@vectors-vectors*values[None,:]))<1e-8
    assert np.max(np.abs(np.sum(np.abs(vectors)**2,axis=0)-1))<1e-8
    dc=min(range(n),key=lambda j:abs(values[j]-1));assert dc==saved['discarded_dc']
    indices=sorted((j for j in range(n) if j!=dc),key=lambda j:(-abs(values[j]),math.atan2(values[j].imag,values[j].real),j))
    assert [s['mode'] for s in saved['starts']]==indices
    for j,s in zip(indices,saved['starts']):
        order=sorted(range(n),key=lambda i:(math.atan2(saved['eigenvectors_imag'][i][j],saved['eigenvectors_real'][i][j]),i))
        q=[0]*n
        for rank,i in enumerate(order):q[i]=rank
        assert norm(q)==s['q']

def fit_audit(f,pairs,expected_starts,seed):
    assert f['status']=='HEURISTIC_CANDIDATE' and len(f['starts'])==82 and len(f['restarts'])==8
    for s,expect in zip(f['starts'],expected_starts):
        assert s['mode']==expect['mode'] and s['q']==expect['q']
        assert abs(score(pairs,s['q'])-s['score'])<1e-7
    selected=sorted(range(82),key=lambda i:(-f['starts'][i]['score'],i))[:8];assert selected==f['selected_starts']
    for j,r in enumerate(f['restarts']):
        assert r['start_index']==selected[j] and r['seed']==seed+1000*j and r['proposals']==250000
        for field in ('q','final_q'):
            assert sorted(r[field])==list(range(83)) and r[field][:2]==[0,1]
        assert abs(score(pairs,r['q'])-r['score'])<1e-7
        assert abs(score(pairs,r['final_q'])-r['final_score'])<1e-7
        assert r['score']+1e-7>=f['starts'][selected[j]]['score']
        rng=np.random.RandomState(r['seed']);first=rng.randint(81,size=250000).astype(np.int64)+2
        offsets=rng.randint(1,81,size=250000);second=2+((first-2+offsets)%81);u=rng.random_sample(250000)
        h=hashlib.sha256(first.astype('<i8').tobytes()+second.astype('<i8').tobytes()+u.astype('<f8').tobytes()).hexdigest()
        assert h==r['schedule_sha256']
    winner=max(range(8),key=lambda j:f['restarts'][j]['score']);assert winner==f['winner']
    assert f['q']==f['restarts'][winner]['q'] and f['score']==f['restarts'][winner]['score']

def main():
    r=json.loads((HERE/'result.json').read_text(encoding='utf-8'));assert r['terminal'] and r['actual_fits']==0 and not r['all_four_exact_gate']
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h
    corpus=json.loads((ROOT/'data/corpus.json').read_text(encoding='utf-8'));shape=corpus['full'];assert sum(map(len,shape.values()))==1036
    for fixture in r['ideal_preflight']:
        n=fixture['n'];q=fixture['q'];w=fixture['weights'];assert sorted(q)==list(range(n))
        matrix=[[w[(q[j]-q[i])%n] for j in range(n)] for i in range(n)]
        spectrum(matrix,fixture['spectral']);assert all(s['q']==norm(q) for s in fixture['spectral']['starts'])
    assert [f['language'] for f in r['fixtures']]==['en','fi']
    for index,f in enumerate(r['fixtures']):
        path=ROOT/'experiments/homophonic_language/resources'/f"{f['language']}.txt"
        assert sha(path)==f['source_sha256']
        text=path.read_text(encoding='utf-8-sig');lines=text.splitlines()
        a=next(i for i,line in enumerate(lines) if line.startswith('*** START OF '));b=next(i for i,line in enumerate(lines) if line.startswith('*** END OF '))
        alphabet=f['alphabet'];out=[];gap=False
        for c in unicodedata.normalize('NFC','\n'.join(lines[a+1:b])).lower():
            if c in alphabet[:-1]:
                if gap and out:out.append(' ')
                out.append(c);gap=False
            else:gap=True
        body=''.join(out);assert hashlib.sha256(body.encode()).hexdigest()==f['normalized_sha256']
        reserve=body[8*len(body)//10:];assert len(reserve)==f['reserved_length']
        offset=(len(reserve)-1027)*(index+1)//3;assert offset==f['offset']
        assert ''.join(f['plaintext'].values())==reserve[offset:offset+1027]
        q=f['q'];assert digest(q)==f['q_sha256'] and sorted(q)==list(range(83))
        assert len(set(f['increments']))==len(alphabet) and all(1<=x<83 for x in f['increments'])
        for name,row in f['raw'].items():
            assert len(row)==len(shape[name]) and len(f['plaintext'][name])==len(row)-1
            assert all(x!=y for x,y in zip(row,row[1:]))
            for t,ch in enumerate(f['plaintext'][name],1):
                assert (q[row[t]]-q[row[t-1]])%83==f['increments'][alphabet.index(ch)]
        rename=f['renaming'];assert sorted(rename)==list(range(83))
        assert f['renamed']=={n:[rename[v] for v in row] for n,row in f['raw'].items()}
        assert all(f['renamed_q'][rename[c]]==q[c] for c in range(83))
    assert len(r['pairs'])==1 and r['pairs'][0]['language']=='en' and not r['pairs'][0]['passed']
    pair=r['pairs'][0];source=r['fixtures'][0];fits=0
    for j,c in enumerate(pair['cases']):
        assert c['view']==('raw','renamed')[j]
        data=source[c['view']];p=ep(data);assert len(p)==679
        counts=collections.Counter(p);matrix=[]
        for a in range(83):
            total=sum(v for (x,y),v in counts.items() if x==a)
            matrix.append([counts[a,b]/total if total else 1/83 for b in range(83)])
        out=c['result'];assert np.max(np.abs(np.array(matrix)-out['matrix']))<1e-14
        spectrum(matrix,out['spectral_decomposition']);seed=327201+100*j
        random_starts=[{'mode':None,'q':[0,1]+random.Random(seed+200000+i).sample(range(2,83),81)} for i in range(82)]
        fit_audit(out['spectral_fit'],p,out['spectral_decomposition']['starts'],seed)
        fit_audit(out['random_fit'],p,random_starts,seed+100000);fits+=2
        truth=norm(source['q'] if j==0 else source['renamed_q'])
        for arm in ('spectral_fit','random_fit'):
            fit=out[arm];assert fit['exact_q_matches']==sum(a==b for a,b in zip(fit['q'],truth))
            assert abs(fit['true_train_score']-score(p,truth))<1e-7
    receipt={'status':'PASS','result_sha256':sha(HERE/'result.json'),'checker_sha256':sha(Path(__file__)),
             'completed_arms':fits,'completed_proposals':4*8*250000,'actual_fits':0,
             'scope':'Ideal/finite transition eigen-residuals and phase-ranks, source/key/encryption/renaming, all82starts/top8/selected-final scores and schedules. Shared unchanged N36kernel; full stochastic trajectories not independently replayed.'}
    (HERE/'check.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');print(json.dumps(receipt))

if __name__=='__main__':main()
