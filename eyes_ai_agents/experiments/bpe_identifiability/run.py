import collections,hashlib,json,random
from pathlib import Path
H=Path(__file__).resolve().parent;ROOT=H.parent.parent
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def digest(x):return hashlib.sha256(canonical(x)).hexdigest()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def replace(row,pair,new):
    out=[];i=0
    while i<len(row):
        if i+1<len(row) and (row[i],row[i+1])==pair:out.append(new);i+=2
        else:out.append(row[i]);i+=1
    return out
def train(weights,limit,until_single=False):
    rows=[[0]*i+[1] for i in range(1,len(weights)+1)];rules=[];trace=[]
    for step in range(limit):
        pairs=collections.Counter()
        for row,weight in zip(rows,weights):
            for pair in zip(row,row[1:]):pairs[pair]+=weight
        if not pairs:break
        pair=min(pairs,key=lambda p:(-pairs[p],p));new=step+2
        trace.append(dict(step=step,pair=list(pair),new=new,count=pairs[pair],weighted_pairs=[[a,b,c] for (a,b),c in sorted(pairs.items())]))
        rules.append([pair[0],pair[1],new]);rows=[replace(row,pair,new) for row in rows]
        if until_single and all(len(row)==1 for row in rows):break
    return dict(weights=weights,rules=rules,trace=trace,word_tokens=rows,vocab_size=2+len(rules))
def encode(row,rules):
    for a,b,c in rules:row=replace(row,(a,b),c)
    return row
def expansion(rules):
    words={0:'a',1:'b'}
    for a,b,c in rules:assert a in words and b in words and c==len(words);words[c]=words[a]+words[b]
    return words
def chain_check(k):
    result=train([3**(k-i) for i in range(1,k+1)],k)
    for index,record in enumerate(result['trace']):
        t=index+1;tail=1 if t==1 else t
        assert record['pair']==[0,tail] and record['new']==t+1
        expected=sum(3**(k-i) for i in range(t,k+1));aa=sum((i-t)*3**(k-i) for i in range(t+1,k+1))
        assert record['count']==expected and expected>aa
    assert result['word_tokens']==[[i+1] for i in range(1,k+1)]
    return result
def replay(rows,grammar):
    spellings=expansion(grammar['rules']);final=[row[0] for row in grammar['word_tokens']];assert all(len(row)==1 for row in grammar['word_tokens']) and len(set(final))==83
    panels=[]
    for name,row in rows.items():
        text=''.join('a'*(v+1)+'b' for v in row);numeric=[0 if c=='a' else 1 for c in text];encoded=encode(numeric,grammar['rules']);expected=[final[v] for v in row]
        assert encoded==expected and ''.join(spellings[v] for v in encoded)==text
        panels.append(dict(name=name,raw=row,encoded=encoded,expanded_characters=len(text),expanded_sha256=hashlib.sha256(text.encode()).hexdigest()))
    return dict(grammar_sha256=digest(grammar),final_token_map=final,panels=panels,raw_cells=sum(len(row) for row in rows.values()))
def main():
    toy=[dict(size=k,grammar=chain_check(k)) for k in range(1,13)];fixed=chain_check(83)
    damaged=fixed['rules'][:];damaged[0],damaged[1]=damaged[1],damaged[0];assert encode([0,0,1],damaged)!=[3]
    corpus=json.loads((ROOT/'data/corpus.json').read_bytes());names=corpus['names'];actual={n:corpus['full'][n] for n in names};assert sum(map(len,actual.values()))==1036
    controlfile=ROOT/'experiments/orientation_words/control.json';control_data=json.loads(controlfile.read_bytes());assert control_data['status']=='ADMITTED';control={n:control_data['raw'][n] for n in names}
    histogram=lambda rows:collections.Counter(v for row in rows.values() for v in row)
    assert histogram(actual)==histogram(control)
    rng=random.Random(381001);random_case={n:[rng.randrange(83) for _ in actual[n]] for n in names};assert any(a==b for row in random_case.values() for a,b in zip(row,row[1:]))
    cases=[];learned={};unique_grammars={}
    for name,rows in [('actual',actual),('phase_control',control),('random',random_case)]:
        freq=histogram(rows);weights=[freq[i]+1 for i in range(83)];key=digest(weights)
        if key not in learned:learned[key]=train(weights,3486,until_single=True)
        grammar=learned[key];assert all(len(row)==1 for row in grammar['word_tokens'])
        unique_grammars[key]=grammar
        cases.append(dict(name=name,weights_sha256=key,fixed=replay(rows,fixed),self_trained=replay(rows,grammar)))
        print(name,'fixed83rules',True,'selfrules',len(grammar['rules']),'cells',1036,flush=True)
    assert cases[0]['weights_sha256']==cases[1]['weights_sha256'] and len(learned)==2
    paths=[H/'PLAN.md',H/'run.py',ROOT/'data/corpus.json',controlfile,ROOT/'experiments/construction_prior_art/RESULTS.md']
    result=dict(fixed_grammar=fixed,toy=toy,self_trained_grammars=unique_grammars,cases=cases,negative_damaged_order_aab_fails=True,source_scope='Artificial weighted unary words; NOT natural plaintext or a recovered historical grammar',coordinate_scope='all1036raw cells; zero-based/header-inclusive/half-open; expanded characters separate',hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths},terminal=True)
    (H/'result.json').write_bytes(canonical(result)+b'\n');print('No identification: all three datasets re-encode exactly; actual/control self-grammar identical',flush=True)

if __name__=='__main__':main()
