"""Independent weighted-merge trace and unary-word proof check; no producer imports."""
import collections,hashlib,json,random
from pathlib import Path
H=Path(__file__).resolve().parent;ROOT=H.parent.parent
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def digest(x):return hashlib.sha256(canonical(x)).hexdigest()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def marked_replace(row,pair,new):
    # Select nonoverlapping starts first, then rebuild by marked positions.
    starts=[];covered=-1
    for i in range(len(row)-1):
        if i>covered and row[i:i+2]==pair:starts.append(i);covered=i+1
    first=set(starts);second={i+1 for i in starts}
    return [new if i in first else v for i,v in enumerate(row) if i not in second]
def grammar_check(g):
    k=len(g['weights']);rows=[[0]*i+[1] for i in range(1,k+1)];spell={0:'a',1:'b'}
    assert len(g['rules'])==len(g['trace']) and g['vocab_size']==len(g['rules'])+2
    for index,(rule,trace) in enumerate(zip(g['rules'],g['trace'])):
        counts=collections.Counter()
        for row,weight in zip(rows,g['weights']):
            for i in range(len(row)-1):counts[tuple(row[i:i+2])]+=weight
        expected=min(counts,key=lambda pair:(-counts[pair],pair));a,b,c=rule
        assert (a,b)==expected and c==index+2 and a<c and b<c
        assert trace==dict(step=index,pair=[a,b],new=c,count=counts[expected],weighted_pairs=[[u,v,w] for (u,v),w in sorted(counts.items())])
        # No training word contains b except at its end; thus no learned rule
        # can start with a token already containing b. No cross-word merges.
        assert 'b' not in spell[a]
        spell[c]=spell[a]+spell[b]
        rows=[marked_replace(row,[a,b],c) for row in rows]
    assert rows==g['word_tokens'] and all(len(row)==1 for row in rows)
    assert [spell[row[0]] for row in rows]==['a'*i+'b' for i in range(1,k+1)]
    return spell
def chain_proof(g):
    k=len(g['weights']);assert g['weights']==[3**j for j in range(k-1,-1,-1)]
    for j,trace in enumerate(g['trace']):
        r=k-j-1;winning=(3**(r+1)-1)//2;aa=(3**(r+1)-2*r-3)//4
        assert winning>aa and trace['count']==winning
        counts={(a,b):v for a,b,v in trace['weighted_pairs']}
        assert counts.get((0,0),0)==aa and trace['pair']==[0,1 if j==0 else j+1]
    assert g['word_tokens']==[[j+2] for j in range(k)]
def unary_parse(text):
    ids=[];run=0
    for c in text:
        if c=='a':run+=1
        else:
            assert c=='b' and 1<=run<=83;ids.append(run-1);run=0
    assert run==0;return ids
def repeated4(rows):
    counts=collections.Counter(tuple(row[i:i+4]) for row in rows.values() for i in range(len(row)-3));return {k:v for k,v in counts.items() if v>1}
def main():
    result=json.loads((H/'result.json').read_bytes());assert result['terminal']
    for file,h in result['hashes'].items():assert sha(ROOT/file)==h
    corpus=json.loads((ROOT/'data/corpus.json').read_bytes());names=corpus['names'];actual={n:corpus['full'][n] for n in names};assert sum(map(len,actual.values()))==1036
    control_data=json.loads((ROOT/'experiments/orientation_words/control.json').read_bytes());assert control_data['status']=='ADMITTED';control={n:control_data['raw'][n] for n in names}
    hist=lambda rows:collections.Counter(v for row in rows.values() for v in row)
    assert hist(actual)==hist(control) and repeated4(actual)==repeated4(control)
    for n in names:
        assert collections.Counter(zip(actual[n],actual[n][1:]))==collections.Counter(zip(control[n],control[n][1:]))
    rng=random.Random(381001);random_case={n:[rng.randrange(83) for _ in actual[n]] for n in names};doubles=sum(a==b for row in random_case.values() for a,b in zip(row,row[1:]));assert doubles>0
    spells={};steps=0
    for toy,k in zip(result['toy'],range(1,13)):
        assert toy['size']==k;grammar_check(toy['grammar']);chain_proof(toy['grammar']);steps+=k
    assert len(result['toy'])==12
    fixed=result['fixed_grammar'];spells[digest(fixed)]=grammar_check(fixed);chain_proof(fixed);steps+=len(fixed['rules'])
    assert fixed['vocab_size']==85 and len(fixed['rules'])==83
    for key,g in result['self_trained_grammars'].items():
        assert digest(g['weights'])==key and len(g['rules'])<=3486
        spells[digest(g)]=grammar_check(g);steps+=len(g['rules'])
    assert len(result['self_trained_grammars'])==2
    expected_cases=[('actual',actual),('phase_control',control),('random',random_case)];replayed=0;characters=0
    for case,(name,rows) in zip(result['cases'],expected_cases):
        assert case['name']==name;weights=[hist(rows)[i]+1 for i in range(83)];assert case['weights_sha256']==digest(weights)
        trained=result['self_trained_grammars'][case['weights_sha256']];assert trained['weights']==weights
        for mode,g in [('fixed',fixed),('self_trained',trained)]:
            report=case[mode];key=digest(g);assert report['grammar_sha256']==key and report['raw_cells']==1036
            final=[row[0] for row in g['word_tokens']];assert report['final_token_map']==final and len(set(final))==83
            assert len(report['panels'])==9
            for panel,n in zip(report['panels'],names):
                assert panel['name']==n and panel['raw']==rows[n] and panel['encoded']==[final[v] for v in rows[n]]
                decoded=''.join(spells[key][v] for v in panel['encoded']);assert unary_parse(decoded)==rows[n]
                assert len(decoded)==panel['expanded_characters'] and hashlib.sha256(decoded.encode()).hexdigest()==panel['expanded_sha256']
                # Training re-encodes EACH word to its singleton, and no learned
                # left parent contains b: concatenating words cannot create a
                # cross-boundary merge. This proves the full panel replay.
                replayed+=len(rows[n]);characters+=len(decoded)
    assert len(result['cases'])==3 and result['cases'][0]['weights_sha256']==result['cases'][1]['weights_sha256']
    # Aab with the second rule applied before the first remains a,c1.
    tokens=[0,0,1]
    for a,b,c in [fixed['rules'][1],fixed['rules'][0],*fixed['rules'][2:]]:tokens=marked_replace(tokens,[a,b],c)
    assert tokens==[0,2] and tokens!=[3] and result['negative_damaged_order_aab_fails']
    out=dict(status='PASS',merge_steps_checked=steps,corpus_cells=1036,target_mode_cells_replayed=replayed,expanded_mode_characters=characters,random_adjacent_doubles=doubles,fixed_vocab=85,fixed_merges=83,self_merges={c['name']:len(result['self_trained_grammars'][c['weights_sha256']]['rules']) for c in result['cases']},independent_self_training_inputs=2,actual_control_same_self_grammar=True,identifies_natural_plaintext=False,result_sha256=sha(H/'result.json'),checker_sha256=sha(H/'check.py'))
    (H/'check.json').write_bytes(canonical(out)+b'\n');print(json.dumps(out))

if __name__=='__main__':main()
