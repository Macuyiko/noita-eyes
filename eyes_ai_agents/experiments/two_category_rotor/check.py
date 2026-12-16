import collections,functools,hashlib,itertools,json,math,random,re,string,unicodedata
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
HEADS=list(range(1,72,2));ALPHA=string.ascii_lowercase+string.digits+' '
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def inverse_decode(raw,q,n,heads):
    positions=list(q);result=[]
    for t,c in enumerate(raw):
        h=positions[c]
        if h not in heads+[n-1]:return result,{'status':'INVALID_HEAD','body_position':t,'raw_position':t+1,'head':h}
        result.append(len(heads) if h==n-1 else heads.index(h))
        if h==n-1:positions=[n-1 if p==n-2 else n-2 if p==n-1 else p for p in positions]
        else:positions=[(p-1)%n for p in positions]
    return result,{'status':'COMPLETE'}
def encrypt(plain,deck,mapping):
    q=[deck.index(c) for c in range(83)];out=[]
    for char in plain:
        h=82 if mapping[char]==36 else HEADS[mapping[char]];out.append(q.index(h))
        if h==82:q=[82 if p==81 else 81 if p==82 else p for p in q]
        else:q=[(p-1)%83 for p in q]
    return out
def main():
    r=json.loads((P/'result.json').read_text());pre=json.loads((P/'preflight.json').read_text());truth=json.loads((P/'truth.json').read_text());readout=json.loads((P/'readout.json').read_text())
    assert r['terminal'] and pre['status']=='PASS' and pre['worker_sha256']==sha(P/'worker.py')
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h
    assert r['truth_sha256']==sha(P/'truth.json') and readout['result_sha256']==sha(P/'result.json') and readout['code_sha256']==sha(P/'readout.py')
    for case in pre['cases']:
        job=case['job'];keys=[]
        for q in itertools.permutations(range(5)):
            if all(inverse_decode(row,q,5,[1])[1]['status']=='COMPLETE' for row in job['prefixes']):keys.append(list(q))
        assert keys==case['keys']
    assert all((h-1)%83 not in HEADS+[82] for h in HEADS) and 81 not in HEADS+[82]
    assert sorted(pre['coverage'])==list(range(83))
    # C/Q conjugates yield every adjacent edge of the83-cycle, hence S83.
    c=list(range(1,83))+[0];q=list(range(83));q[81],q[82]=q[82],q[81]
    conjugate_edges={tuple(sorted(((81+k)%83,(82+k)%83))) for k in range(83)}
    assert len(conjugate_edges)==83
    for h in HEADS+[82]:
        perm=q if h==82 else c
        assert all(perm[next_h]!=h for next_h in HEADS+[82])
    data=(ROOT/'experiments/homophonic_language/resources/en.txt').read_text(encoding='utf-8-sig');a=re.search(r'^\*\*\* START OF .*\*\*\*\s*$',data,re.M);b=re.search(r'^\*\*\* END OF .*\*\*\*\s*$',data,re.M)
    body=unicodedata.normalize('NFC',data[a.end():b.start()]).lower();body=re.sub(' +',' ',''.join(ch if ch in ALPHA[:-1] else ' ' for ch in body)).strip();values=[ALPHA.index(ch) for ch in body]
    assert r['source_model']['normalized_sha256']==hashlib.sha256(body.encode()).hexdigest()
    rows=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,rows.values()))==1036
    reserve=values[8*len(values)//10:];at=len(reserve)//2;plain={}
    for name,row in rows.items():plain[name]=reserve[at:at+len(row)-1];at+=len(row)-1
    assert truth['plaintext']==plain
    rng=random.Random(336001);deck=list(range(83));rng.shuffle(deck);mapping=list(range(36));rng.shuffle(mapping);mapping.append(36)
    assert truth['deck']==deck and truth['positions']==[deck.index(c) for c in range(83)] and truth['character_to_head']==mapping
    raw={name:[rng.randrange(83)]+encrypt(text,deck,mapping) for name,text in plain.items()};assert truth['raw']==raw
    for name,row in raw.items():
        got,status=inverse_decode(row[1:],truth['positions'],83,HEADS)
        assert status['status']=='COMPLETE' and got==[mapping[v] for v in plain[name]]
    ci=json.loads((ROOT/'experiments/omission_actual/inputs.json').read_text());control=dict(zip(rows,next(c['full'] for c in ci['cases'] if c['name']=='control')))
    datasets={'plant':raw,'actual':rows,'control':control};assert [p['label'] for p in r['profiles']]==['plant','actual','control']
    for profile in r['profiles']:
        label=profile['label'];source=datasets[label];result=profile['result'];jobpath=P/f'{label}.job.json';job=json.loads(jobpath.read_text())
        assert job=={'n':83,'letter_heads':HEADS,'prefixes':[x[1:2*len(x)//3] for x in source.values()],'timeout_ms':90000}
        assert sum(map(len,job['prefixes']))==679 and profile['input_sha256']==digest(source)
        process=profile['process'];assert process['exit_code']==0 and process['reaped'] and not process['watchdog']
        assert result==json.loads((P/f'{label}.freeze.json').read_text())
        assert result['job_sha256']==sha(jobpath) and result['worker_sha256']==sha(P/'worker.py') and result['z3_version']=='4.15.3'
        formula=P/f'{label}.freeze.smt2';assert result['formula_sha256']==sha(formula) and result['formula_bytes']==formula.stat().st_size
        assert result['stats']['nodes']==len({tuple(x[:i+1]) for x in job['prefixes'] for i in range(len(x))})
        if result['positions'] is not None:
            assert sorted(result['positions'])==list(range(83)) and result['status']=='sat'
            assert all(inverse_decode(x,result['positions'],83,HEADS)[1]['status']=='COMPLETE' for x in job['prefixes'])
        else:assert result['status'] in ['unsat','unknown']
    # Independent scalar LM evaluation of all retained head-map candidates.
    train=values[:7*len(values)//10];counters={i:collections.Counter(tuple(train[j:j+i]) for j in range(len(train)-i+1)) for i in range(1,5)}
    contexts={i:collections.Counter(tuple(train[j:j+i-1]) for j in range(len(train)-i+1)) for i in range(2,5)}
    probs=[(counters[1][(v,)]+.5)/(len(train)+.5*37) for v in range(37)]
    @functools.lru_cache(None)
    def probability(word):
        if len(word)==1:return probs[word[0]]
        return (counters[len(word)][word]+20*probability(word[1:]))/(contexts[len(word)][word[:-1]]+20)
    def score(segments):
        markov=sum(math.log(probability(tuple(s[i:i+4]))) for s in segments for i in range(len(s)-3));chars=[v for s in segments for v in s];cnt=collections.Counter(chars)
        return markov-sum(n*math.log(n/(len(chars)*probs[v])) for v,n in cnt.items())
    assert [p['label'] for p in readout['profiles']]==[p['label'] for p in r['profiles'] if p['result']['positions'] is not None]
    partial=[]
    for entry in readout['profiles']:
        label=entry['label'];native=next(x for x in r['profiles'] if x['label']==label)['result'];source=datasets[label];positions=native['positions'];prefix={}
        for name,row in source.items():prefix[name]=inverse_decode(row[1:2*len(row)//3],positions,83,HEADS)[0]
        fit=entry['head_fit'];assert fit['status']=='HEURISTIC_CANDIDATE';freeze=fit['freeze'];assert freeze==json.loads((P/f'{label}.headfreeze.json').read_text())
        assert freeze['prefix_sha256']==digest(prefix) and len(freeze['restarts'])==8
        for i,restart in enumerate(freeze['restarts']):
            key=restart['mapping'];assert sorted(key[:36])==list(range(36)) and key[36]==36 and restart['seed']=={'plant':336100,'actual':336500,'control':336600}[label]+i
            assert abs(score([[key[h] for h in hs] for hs in prefix.values()])-restart['score'])<1e-6
        best=max(freeze['restarts'],key=lambda x:x['score']);assert freeze['mapping']==best['mapping'] and abs(freeze['score']-best['score'])<1e-6 and freeze['key_sha256']==digest(freeze['mapping'])
        all_complete=True;valid_reserve=correct_reserve=0
        for name,row in source.items():
            selectors,status=inverse_decode(row[1:],positions,83,HEADS);panel=entry['panels'][name]
            if status['status']=='COMPLETE':
                assert panel['status']=='COMPLETE' and panel['heads']==selectors and panel['text']==''.join(ALPHA[freeze['mapping'][h]] for h in selectors)
            else:assert panel==status;all_complete=False
            if label=='plant':
                cut=2*len(row)//3-1;valid_reserve+=max(0,len(selectors)-cut)
                correct_reserve+=sum(freeze['mapping'][h]==c for h,c in zip(selectors[cut:],plain[name][cut:]))
        if label=='plant':
            assert entry['original_position_matches']==sum(a==b for a,b in zip(positions,truth['positions']))
            partial.append({'profile':label,'valid_reserve_cells_before_invalid_head':valid_reserve,'correct_before_invalid_head':correct_reserve,'remaining_reserve_unknown':348-valid_reserve,'all_panels_complete':all_complete,
                            'note':'readout reserve_correct field counts only COMPLETE panels; not348 wrong predictions.'})
    out={'status':'PASS','result_sha256':sha(P/'result.json'),'readout_sha256':sha(P/'readout.json'),'checker_sha256':sha(Path(__file__)),'partial_replay':partial,
         'keys':{'source_deck_sha256':digest(truth['deck']),'source_positions_sha256':digest(truth['positions']),'source_character_heads_sha256':digest(truth['character_to_head']),
                 'source_plaintext_sha256':digest(truth['plaintext']),'fitted_positions_sha256':{p['label']:digest(p['result']['positions']) for p in r['profiles'] if p['result']['positions'] is not None}},
         'scope':'Independent physical tiny/all-key/source/SAT-prefix/full replay/head-map scalar audit and hashes; native UNSAT not independently certified; no key/plaintext identification.'}
    (P/'check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
