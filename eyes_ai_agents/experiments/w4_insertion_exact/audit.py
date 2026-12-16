from test import HERE,ROOT,load_corpus,plain_replay
from pathlib import Path
import hashlib,json
def undo(key,prior,k,R,G):
    states={tuple(key)}
    inverse=[[f.index(i) for i in range(83)] for f in (R,G)]
    replayed=0
    for c in reversed(prior):
        following=set()
        for v in states:
            for switch,perm in enumerate(inverse):
                deck=tuple(v[x] for x in perm)
                h=deck.index(c)
                if h<k and (h==0)==bool(switch):following.add(deck)
        if not following:break
        states=following;replayed+=1
    return replayed,states if replayed==len(prior) else set()
def independent(key,ct,R,G,k):
    deck=key[:];out=[];word=[]
    for c in ct:
        h=deck.index(c)
        if h>=k:break
        word.append(h);out.append(deck[h]);deck=[deck[x] for x in (G if h==0 else R)]
    assert out==ct[:len(out)]
    return out,word,deck
def main():
    c=load_corpus();configs={int(parts[0]):tuple(map(int,parts[3:])) for l in (ROOT/'experiments/r3_local_schedule/eyes.jobs').read_text().splitlines() if (parts:=l.split())[1]=='37'}
    summary=[]
    for p in sorted(HERE.glob('eyes*.json')):
        r=json.loads(p.read_text());assert r['exact']
        i,k,s=(r[k] for k in ('family','k','s'));G=configs[i];R=[(x+s)%83 for x in range(83)]
        w=r['witness'];assert sorted(w['w4'])==sorted(w['e5'])==list(range(83))
        W,E=r['w4'],r['e5']
        assert W==c['W4'][34:101] and E==c['E5'][33:99]
        a,b,d=independent(w['w4'],W,R,G,k);u,v,e=independent(w['e5'],E,R,G,k)
        assert a==W and u==E and b[:33]+b[34:]==v and (b[33]==0)==r['trigger']
        after=[len(independent(d,c['W4'][101:],R,G,k)[0]),len(independent(e,c['E5'][99:],R,G,k)[0])]
        x,h=undo(w['w4'],c['W4'][21:34],k,R,G);y,z=undo(w['e5'],c['E5'][21:33],k,R,G)
        summary.append(dict(family=i,trigger=r['trigger'],head=b[33],forward_extensions=after,
                           backward_extensions=[x,y],at_fork_shared=len(h&z),entry_key_sha256=[hashlib.sha256(bytes(w[t])).hexdigest() for t in ('w4','e5')]))
    assert len(summary)==8
    for p in HERE.glob('plant[1-4]*.json'):
        r=json.loads(p.read_text())
        if not r['exact']:continue
        i,k,s=(r[k] for k in ('family','k','s'))
        G=configs[i];w=r['witness'];R=[(x+s)%83 for x in range(83)]
        a,b,_=independent(w['w4'],r['w4'],R,G,k);u,v,_=independent(w['e5'],r['e5'],R,G,k)
        assert a==r['w4'] and u==r['e5'] and b[:33]+b[34:]==v
    common=[json.loads(f.read_text()) for f in sorted(HERE.glob('common*.json'))]
    assert len(common)==6
    for f in ('common1.json','common2.json','common3.json','common4.json','common_plant1.json'):
        d=json.loads((HERE/f).read_text())
        assert len(d['results'])==2 and all(r['status'] is None for r in d['results'])
    oracle=json.loads((HERE/'common_oracle1.json').read_text())
    q=oracle['results'][-1]
    for row,word in zip(oracle['control_cipher'],oracle['control_words'],strict=True):
        assert independent(q['key'],row,[(x+37)%83 for x in range(83)],configs[1],37)[1]==word
    files=[p for p in HERE.iterdir() if p.is_file() and p.suffix in ('.py','.json') and p.name not in ('result.json','registration.json')]
    files.extend([ROOT/'data/corpus.json',ROOT/'experiments/r3_global_tracks/track.py',ROOT/'experiments/r3_local_schedule/eyes.jobs'])
    (HERE/'result.json').write_text(json.dumps(dict(compatible=summary,common=common,
        coordinates='zero-based header-inclusive half-open',sha256={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))
    print(summary)
if __name__=='__main__':main()

