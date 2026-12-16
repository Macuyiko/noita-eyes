import collections,hashlib,importlib.util,json,math,random,re
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()
digest=lambda o:hashlib.sha256(canonical(o)).hexdigest()
wordhelper=R/'experiments/word_homophony/check.py';old=json.loads((wordhelper.parent/'check.json').read_bytes());assert sha(wordhelper)==old['checker_sha256']
spec=importlib.util.spec_from_file_location('counter_lexical_audit',wordhelper);prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)

def physical(shape):
    rows={};active=None
    for line in (R/'data/raw/messages.txt').read_text(encoding='utf-8').splitlines():
        s=line.strip();match=re.fullmatch(r'Message (\d+) \((East|West) (\d+)\)',s)
        if match:active=match[2][0]+match[3];rows[active]=[]
        elif not s:active=None
        elif active:
            assert s[-1]=='5' and all(c in '01234' for c in s[:-1]);rows[active].append([int(c) for c in s[:-1]])
    cells=0
    for name in shape:
        output=[]
        for top,bottom in zip(rows[name][::2],rows[name][1::2]):
            i=j=0;up=True
            while i<len(top) or j<len(bottom):
                assert up==(len(output)%2==0)
                if up:a,b,c=top[i],top[i+1],bottom[j];i+=2;j+=1
                else:a,b,c=bottom[j+1],bottom[j],top[i];i+=1;j+=2
                output.append(25*a+5*b+c);up=not up;cells+=1
        assert output==shape[name]
    assert cells==1036;return cells

def repeated(rows):
    count=collections.Counter(tuple(row[i:i+4]) for row in rows.values() for i in range(len(row)-3));return {k:v for k,v in count.items() if v>1}

def cert(before,after,proof,protected):
    start=proof['start'];flags=[False]*(len(before)-1)
    for i in range(len(before)-3):
        if tuple(before[i:i+4]) in protected:
            for j in range(i,i+3):flags[j]=True
    for i in range(min(3,len(flags))):flags[i]=True;flags[-1-i]=True
    parts=[];begin=0
    while begin<len(flags):
        end=begin+1
        if flags[begin]:
            while end<len(flags) and flags[end]:end+=1
        parts.append([begin,end]);begin=end
    assert parts==proof['parts'];order=proof['order'];assert sorted(order)==list(range(len(parts)))
    if parts:assert order[0]==0 and order[-1]==len(parts)-1
    expanded=[2*c+(start+i)%2 for i,c in enumerate(before)];values=[expanded[0]]
    for atom in order:
        a,b=parts[atom];assert values[-1]==expanded[a];values.extend(expanded[a+1:b+1])
    assert [v//2 for v in values]==after and all(v%2==(start+i)%2 for i,v in enumerate(values))
    assert before[:4]==after[:4] and before[-4:]==after[-4:]
    assert collections.Counter(expanded)==collections.Counter(values) and collections.Counter(zip(expanded,expanded[1:]))==collections.Counter(zip(values,values[1:]))
    assert collections.Counter(before)==collections.Counter(after) and collections.Counter(zip(before,before[1:]))==collections.Counter(zip(after,after[1:]));return len(parts)

def fixture(source,shape,names,values,index):
    assert source['seed']==370001+index and source['offset_final20percent']==33000+3000*index;at=8*len(values)//10+source['offset_final20percent'];plain={}
    for n in names:
        length=len(shape[n])-1;plain[n]=values[at:at+length];at+=length;assert source['plaintext'][n]==plain[n] and len(plain[n])==length
    rng=random.Random(source['seed']);key=[None]*166;pools={}
    for phase in (0,1):
        counts=collections.Counter(c for row in plain.values() for i,c in enumerate(row,1) if i%2==phase);groups={c:2 for c in counts}
        while sum(groups.values())<83:
            c=max(groups,key=lambda c:(counts[c]/(groups[c]+1),-c));groups[c]+=1
        labels=rng.sample(range(83),83);at=0
        for c in sorted(groups):
            pools[phase,c]=labels[at:at+groups[c]];at+=groups[c]
            for v in pools[phase,c]:key[2*v+phase]=c
    assert key==source['key'] and digest(key)==source['key_sha256'];raw={}
    for n in names:
        row=[rng.randrange(83)]
        for i,c in enumerate(plain[n],1):row.append(rng.choice([v for v in pools[i%2,c] if v!=row[-1]]))
        raw[n]=row;assert all(a!=b for a,b in zip(row,row[1:])) and [key[2*v+i%2] for i,v in enumerate(row) if i]==plain[n]
    assert raw==source['raw'] and source['prefix_coverage']==len({2*v+i%2 for row in raw.values() for i,v in enumerate(row) if 1<=i<2*len(row)//3})
    return sum(map(len,raw.values()))

def main():
    r=json.loads((P/'result.json').read_bytes());assert r['terminal']
    for file,h in r['hashes'].items():assert sha(R/file)==h
    assert (P/'kernel.py').read_text()==(R/'experiments/word_homophony/kernel.py').read_text().replace('83','166')
    alphabet,values,char_score=prior.audit.language('en',r['model']);_,lexical=prior.lexicon(values,alphabet,r['lexical'])
    def score(parts):
        s=char_score(parts);w=lexical(parts);return dict(total=s['total']+w,character=s['total'],lexical=w,chars=s['chars'],per_character=(s['total']+w)/s['chars'])
    def same(a,b):
        assert set(a)==set(b)
        for k in a:assert abs(a[k]-b[k])<1e-6
    corpus=json.loads((R/'data/corpus.json').read_bytes());names=corpus['names'];shape={n:corpus['full'][n] for n in names};cells=physical(shape);protected=repeated(shape);assert r['preflight']['orientation_cells']==1036
    assert len(r['preflight']['objectives'])==32 and len(r['preflight']['word_assignments'])==16 and len(r['preflight']['euler'])==16
    for f in r['preflight']['objectives']:
        assert len(f['key'])==166 and all(0<=c<37 for c in f['key']);same(score([[f['key'][v] for v in row] for row in f['raw']]),f['score'])
    for f in r['preflight']['word_assignments']:
        groups=collections.defaultdict(set)
        for v,c in zip(f['types'],f['text']):groups[v].add(alphabet.index(c))
        if any(len(cs)>1 for cs in groups.values()):assert f['answer'] is None
        else:
            key=f['key'][:]
            for v,cs in groups.items():key[v]=next(iter(cs))
            assert f['answer']==key
    atoms=0
    for f in r['preflight']['euler']:atoms+=cert(f['raw'],f['shuffled'],f['proof'],set())
    control=json.loads((P/'control.json').read_bytes());assert control['status']==r['control_status']=='ADMITTED' and control['seed']==370201
    assert len(control['attempts'])==1 and control['attempts'][0]['admitted'] and control['attempts'][0]['attempt']==1
    for n in names:
        row=shape[n];after=control['raw'][n];cut=2*len(row)//3;proof=control['proof'][n];assert proof[0]['start']==0 and proof[1]['start']==cut-1
        atoms+=cert(row[:cut],after[:cut],proof[0],protected);atoms+=cert(row[cut-1:],after[cut-1:],proof[1],protected)
        # Whole-panel and each disjoint split have the intended phase-labelled counts/edges.
        for a,b,start in [(row,after,0),(row[:cut],after[:cut],0),(row[cut:],after[cut:],cut)]:
            x=[2*c+(start+i)%2 for i,c in enumerate(a)];y=[2*c+(start+i)%2 for i,c in enumerate(b)];assert collections.Counter(x)==collections.Counter(y) and collections.Counter(zip(x,x[1:]))==collections.Counter(zip(y,y[1:]))
        assert all(a!=b for a,b in zip(after,after[1:]))
    changed=sum(a!=b for n,row in shape.items() for a,b in zip(row,control['raw'][n]));assert changed==control['attempts'][0]['changed']>=64 and repeated(control['raw'])==protected
    assert len(r['plants'])==2;fixture_cells=sum(fixture(s,shape,names,values,i) for i,s in enumerate(r['plants']));gate=all(x['passed'] for x in r['profiles'][:2]);assert r['gate']==gate and len(r['profiles'])==(4 if gate else 2)
    cases=[(f'plant{i}',{n:s['raw'][n] for n in names},370100+10*i) for i,s in enumerate(r['plants'])]
    if gate:cases.extend([('actual',shape,370500),('control',{n:control['raw'][n] for n in names},370600)])
    maps=0;stats=[0]*7;diagnostics=[];actual=[]
    for index,(entry,(name,raw,seed)) in enumerate(zip(r['profiles'],cases)):
        assert entry['name']==name;f=entry['fit'];assert f['status']=='HEURISTIC_CANDIDATE' and f['name']==name;types={n:[2*c+i%2 for i,c in enumerate(raw[n])] for n in names};prefix=[row[1:2*len(row)//3] for row in types.values()];suffix=[row[2*len(row)//3:] for row in types.values()];assert sum(map(len,prefix))==679 and sum(map(len,suffix))==348
        freeze=f['freeze'];assert freeze==json.loads((P/(name+'.frozen.json')).read_bytes()) and len(freeze['runs'])==8
        for j,run in enumerate(freeze['runs']):
            assert run['seed']==seed+j and len(run['checkpoint_keys'])==len(run['checkpoint_scores'])==25;s=run['stats'];assert len(s)==7 and sum(s[:3])==250000 and 0<=s[3]<=s[2] and s[6]==250000-s[3] and s[4]<=s[0]+s[1] and s[5]<=s[2]-s[3];stats=[a+b for a,b in zip(stats,s)]
            for key,value in [(run['key'],run['score']),(run['final_key'],run['final_score'])]+list(zip(run['checkpoint_keys'],run['checkpoint_scores'])):
                assert len(key)==166 and all(0<=c<37 for c in key);measured=score([[key[v] for v in row] for row in prefix])['total'];assert abs(measured-value)<1e-6 and run['score']>=value-1e-6;maps+=1
            assert run['checkpoint_keys'][-1]==run['final_key'] and abs(run['checkpoint_scores'][-1]-run['final_score'])<1e-6
        key=freeze['key'];assert digest(key)==freeze['key_sha256'] and key in [x['key'] for x in freeze['runs']];training=score([[key[v] for v in row] for row in prefix]);assert abs(training['total']-freeze['score'])<1e-6 and training['total']>=max(x['score'] for x in freeze['runs'])-1e-6;same(training,f['train_score']);same(score([[key[v] for v in row] for row in suffix]),f['reserve_score']);decoded={n:[key[v] for v in types[n][1:]] for n in names};assert decoded==f['decoded'] and f['texts']=={n:''.join(alphabet[c] for c in row) for n,row in decoded.items()}
        if index<2:
            source=r['plants'][index];correct=sum(a==b for n,row in raw.items() for a,b in zip(decoded[n][2*len(row)//3-1:],source['plaintext'][n][2*len(row)//3-1:]));assert entry['reserved_correct']==correct and entry['passed']==(correct>=314);truekey=source['key'];diagnostics.append(dict(name=name,reserved_correct=correct,total=348,passed=entry['passed'],prefix_coverage=source['prefix_coverage'],post_selection_true_training_score=score([[truekey[v] for v in row] for row in prefix]),selected_training_score=training))
        else:actual.append(dict(name=name,reserve=f['reserve_score']))
    receipt=dict(status='PASS',physical_orientation_cells=cells,preflight_objectives=32,preflight_word_assignments=16,preflight_phase_euler_cases=16,control_changed_cells=changed,control_atom_checks=atoms,fixture_raw_cells=fixture_cells,fits=len(cases),retained_maps_checked=maps,proposal_stats=stats,gate=gate,diagnostics=diagnostics,actual=actual,result_sha256=sha(P/'result.json'),checker_sha256=sha(Path(__file__)),word_helper_sha256=sha(wordhelper))
    (P/'check.json').write_bytes(json.dumps(receipt,indent=2).encode()+b'\n');print(json.dumps(receipt,indent=2))

if __name__=='__main__':main()
