from all26 import *
from schedule import replay
from collections import Counter
import hashlib,json
from prepare import ROOT,load_corpus,spec
def rows(path):return [list(map(int,l.split())) for l in (HERE/path).read_text().splitlines()]
def mask(r):return (r[-2]<<64)|r[-1]
def main():
    data=exact();ct=list(load_corpus().values())
    assert [r[1:] for r in rows('eyes.in')]==ct
    assert all(r[0]==len(r)-1 for r in rows('eyes.in'))
    assert set(sum(ct,[]))==set(range(83))
    for (d,s),(k,v) in data.items():
        for m,other in zip(v,data[83-d,(-s)%83][1]):
            assert {(k-1-i)%83 for i in range(83) if (m>>i)&1}=={i for i in range(83) if (other>>i)&1}
    controls={}
    for tag in ['plant','other','narrow']:
        plant=json.loads((HERE/(tag+'.json')).read_text());key=plant['root'];d=plant['D'];s=plant['S']
        actual=[r[1:] for r in rows(tag+'.in')]
        for i,words in enumerate(plant['words']):
            deck=key.copy();out=[]
            for pos in words:
                out.append(deck[pos]);j=(pos+d)%83;deck[pos],deck[j]=deck[j],deck[pos];deck=deck[-s:]+deck[:-s]
            assert out==actual[i]
        for a,i,b,j,l in spec:assert plant['words'][a][i:i+l]==plant['words'][b][j:j+l]
        k,v=masks(tag+'.masks')[d,s];assert all((m>>key.index(77))&1 for m in v)
        controls[tag]=dict(width=k,true_root77=key.index(77),surviving_slots=[x.bit_count() for x in v])
    def replay_narrow(filename):
        key=rows(filename)[0];assert sorted(key)==list(range(83))
        ws=[]
        for r in rows('narrow.in'):
            deck=key.copy();w=[]
            for c in r[1:]:
                pos=deck.index(c);assert pos<26;w.append(pos);j=(pos+17)%83
                deck[pos],deck[j]=deck[j],deck[pos];deck=deck[-8:]+deck[:-8]
            ws.append(w)
        for a,i,b,j,l in spec:assert ws[a][i:i+l]==ws[b][j:j+l]
    for file in ['narrow.key','narrow.explicit.key']:replay_narrow(file)
    a=rows('all_second.out');b=rows('all_third.out')
    needed={(d,s,26,mode,x) for (d,s),(k,v) in data.items() for mode in [2,3] for x in range(83) if (v[mode-1]>>x)&1}
    assert len(a)==len(needed) and {tuple(r[:5]) for r in a}==needed
    next_jobs={(d,s,k,mode,x,y) for d,s,k,mode,x,hi,lo in a for y in range(83) if (((hi<<64)|lo)>>y)&1}
    jobs=rows('all_third.in')
    assert len(jobs)==len(b)==len(next_jobs) and set(map(tuple,jobs))==next_jobs
    for job,row in zip(jobs,b):
        assert job[:5]==row[:5] and mask(row) in [0,1<<job[-1]]
    final={(d,s,k,mode,x,y) for d,s,k,mode,x,hi,lo in b if s for y in range(83) if (((hi<<64)|lo)>>y)&1}
    for file in ['final.out','explicit.out']:
        results=rows(file)
        assert len(results)==len(final) and {tuple(r[:6]) for r in results}==final and all(r[6]==0 for r in results)
    assert all(r[3]==2 for r in final)
    specmaps=[dict(zip(ct[a][i:i+l],ct[b][j:j+l])) for a,i,b,j,l in spec]
    A,B=specmaps[:2];assert A[33]==77 and B[A[77]]==77 and B[A[33]]!=33
    t=json.loads((HERE/'timed.json').read_text());sched=json.loads((HERE/'schedules.json').read_text())
    for n,k in [('pair',2),('three',3)]:
        assert len(t[n])==83
        for s,r in enumerate(t[n]):
            assert r['sigma']==s and [list(x) for x in replay(ct,spec[:k],r)]==sched[n][s]
    summary={}
    for mode in [2,3]:
        summary[mode]=dict(after_77=sum(bool(v[mode-1]) for k,v in data.values()),
                           after_79=len({tuple(x[:2]) for x in a if x[3]==mode and mask(x)}),
                           after_66_nonzero_s=len({tuple(x[:2]) for x in b if x[3]==mode and x[1] and mask(x)}))
    wide=merged(37);sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
    out=dict(compact=summary,no_tie_77=sum(bool(v[0]) for k,v in data.values()),final_branches=len(final),
             final_nodes=sum(r[-1] for r in rows('final.out')),explicit_nodes=sum(r[-1] for r in rows('explicit.out')),
             controls=controls,unrestricted_balance_witnesses=166,cap37_universal=[sum(k==37 and bool(v[j]) for k,v in wide.values()) for j in range(3)],
             corpus_sha256=sha(ROOT/'data/corpus.json'),coordinate_convention='zero-based header-inclusive half-open',
             old_screen_sha256=sha(ROOT/'experiments/naugam_offsets/reset_result.json'),
             hashes={p.name:sha(p) for p in sorted(HERE.iterdir()) if p.is_file() and p.suffix!='.md' and p.name not in ['result.json','registration.json','ledger_before.bin','manifest_before.bin']})
    (HERE/'result.json').write_text(json.dumps(out,indent=2));print({k:v for k,v in out.items() if k not in ['hashes','controls','old_screen_sha256','corpus_sha256','coordinate_convention']})
if __name__=='__main__':main()
