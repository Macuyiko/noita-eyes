import re
from model import *
from direct import fixed_inputs
def main():
    actual,planted,truth=source()
    ad,pd,td=fixed_inputs()
    assert ad==actual and pd==planted
    inp=dict(json.loads((HERE/'inputs.json').read_text()),**json.loads((HERE/'direct_inputs.json').read_text()))
    states={}
    for tag,meta in inp.items():
        rec=json.loads((HERE/(tag+'_result.json')).read_text());txt=(HERE/(tag+'.log')).read_text()
        assert sha(HERE/(tag+'.cnf'))==meta['cnf_sha256']
        assert sha(HERE/(tag+'.log'))==rec['log_sha256']
        seconds=float(re.search(r'Resolution time: ([\d.]+)',txt)[1])
        conflicts=[int(x) for x in re.findall(r'\| K\d\s*\|\s*(\d+)\s*\|',txt)]
        assert len(conflicts)==4 and all(conflicts)
        rc=rec['rc'];s=dict(native={0:'UNKNOWN',10:'SAT',20:'UNSAT'}[rc],seconds=seconds,conflicts=conflicts,cnf_sha256=meta['cnf_sha256'])
        assert 's '+{0:'UNKNOWN',10:'SATISFIABLE',20:'UNSATISFIABLE'}[rc] in txt
        if rc==10:
            positives={int(v) for line in txt.splitlines() if line.startswith('v ') for v in line[2:].split() if int(v)>0}
            key=[sum(1<<i for i in range(7) if p*7+1+i in positives) for p in range(83)]
            assert sorted(key)==list(range(83))
            control=tag.endswith('control');rows=planted if control else actual
            words=[];used=set()
            for row in rows:
                deck=key.copy();word=[]
                for c in row:
                    h=deck.index(c);word.append(h);used.add(h)
                    j=(h+33)%83;deck[h],deck[j]=deck[j],deck[h];deck=deck[-8:]+deck[:-8]
                words.append(word)
            if tag.startswith('direct'):
                assert used<=td[2] and 40 in used and 80 in used
                expected=td
            else:
                assert any(used<=H for H in masks()[tag.split('_')[0]])
                assert all(w[1]==0 for w in words)
                expected=truth
            s.update(replayed=sum(map(len,words)),root_sha256=hashlib.sha256(bytes(key)).hexdigest())
            if control:s.update(exact_root=expected[0]==key,exact_words=expected[1]==words)
            else:(HERE/(tag+'_witness.json')).write_text(json.dumps(dict(key=key,heads=words)))
        if rec.get('verified'):
            proof=(HERE/(tag+'_proof.log')).read_text()
            assert proof.count('s VERIFIED')==2 and 'verify_exit 20' in proof
            s['proof_sha256']=sha(HERE/(tag+'.lrat'))
        states[tag]=s
    old=json.loads((HERE.parent/'naugam_irregular_openings/actual.json').read_text());cancel=json.loads((HERE.parent/'naugam_irregular_pairs/opening.json').read_text())['singleton']
    existing={tuple(r['shape']):set(r['surviving_second']) for r in old['results']}
    for sig,q in cancel:existing[tuple(sig)].remove(q)
    assert sum(map(len,existing.values()))==9725
    anyproof=any('proof_sha256' in states[t] for t in ('focused_actual','direct_actual'))
    prior_focus=sorted(existing[(1,1,38)])
    cover=json.loads((HERE/'cover/result.json').read_text())
    selectors=list(range(24403,24443));positions=list(range(38))+[40,80]
    cdir=HERE/'cover'
    body=(cdir/'payload').read_bytes()
    formula=(HERE/'direct_actual.cnf').read_bytes()
    assert body==formula.split(b'\n',1)[1] and (' '.join(map(str,selectors))+' 0\n').encode() in body
    head=(cdir/'header').read_bytes()
    original=inp['direct_actual']
    assert head.decode().split()==['p','cnf',str(original['variables']),str(original['clauses']+1)]
    pre=hashlib.sha256(head);pre.update(body)
    assert len(cover)==8
    closed=[]
    for i,r in enumerate(cover):
        assert r['group']==i and r['heads']==positions[i*5:i*5+5]
        unit=(cdir/f'group{i}.unit').read_bytes()
        assert unit==(' '.join(map(str,selectors[i*5:i*5+5]))+' 0\n').encode()
        dig=pre.copy();dig.update(unit);assert dig.hexdigest()==r['cnf_sha256']
        log=(cdir/f'group{i}.log').read_text();assert log.startswith(dig.hexdigest())
        if r['verified']:
            assert r['rc']==20 and log.count('s VERIFIED')==2 and sha(cdir/f'group{i}.lrat')==r['proof_sha256']
            closed.extend(r['heads'])
        else:assert r['rc']==124
    if anyproof:existing[(1,1,38)].clear()
    else:existing[(1,1,38)].difference_update(closed)
    if 'proof_sha256' in states['broad_actual']:existing.clear()
    rep=dict(cover_heads=closed, whole_formula_verified=anyproof, remaining_focused_q=sorted(existing.get((1,1,38),set())),corpus_sha256=sha(ROOT/'data/corpus.json'),control_sha256=hashlib.sha256(bytes(sum(planted,[]))).hexdigest(),key_sha256=hashlib.sha256(bytes(truth[0])).hexdigest(),direct_key_sha256=hashlib.sha256(bytes(td[0])).hexdigest(),words_sha256=hashlib.sha256(bytes(sum(truth[1],[]))).hexdigest(),direct_words_sha256=hashlib.sha256(bytes(sum(td[1],[]))).hexdigest(),prior_focused_q=prior_focus,remaining_cases=sum(map(len,existing.values())),remaining_shapes=sum(bool(v) for v in existing.values()),states=states,hashes={n:sha(HERE/n) for n in ['model.py','solve.py','direct.py','audit.py','check.py','runs.py','extension.py','geometry.json','extension.json','inputs.json','direct_inputs.json','check_direct.py','cover/result.json','cover.py','coverage.py','coverage.json']})
    (HERE/'result.json').write_text(json.dumps(rep,indent=2))
    print([(k,v['native'],'proof_sha256' in v) for k,v in states.items()])
if __name__=='__main__':main()
