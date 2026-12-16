"""Audit frozen receipts and physically replay saved per-label decks via card positions."""
import gzip,hashlib,json,random
from pathlib import Path

D=Path(__file__).resolve().parent
R=D.parents[1];H=lambda b:hashlib.sha256(b).hexdigest()


def main():
    raw=(R/'data/corpus.json').read_bytes();p=json.loads(raw)['full'];assert sum(map(len,p.values()))==1036
    base=json.loads((D/'result.json').read_bytes());result=json.loads((D/'opening_result.json').read_bytes());score=json.loads((D/'score.json').read_bytes());assert score['frozen_sha']==H((D/'opening_result.json').read_bytes())
    maps=[[(j+37)%83 for j in range(83)],list(range(82,-1,-2))+list(range(1,82,2))];inv=[[a.index(i) for i in range(83)] for a in maps]
    def read(pos,eyes):
        heads=[]
        for c in eyes:
            h=pos[c];assert 0<=h<37;heads.append(h);pos=[inv[int(h==0)][q] for q in pos]
        return pos,heads
    def validate(rec,rows,want,key):
        fork=data=key['fork'];assert sorted(fork)==list(range(83));pos=[fork.index(i) for i in range(83)];m=key['tape'];w,e=rows
        if key['initial'] is not None:
            init=key['initial'];assert sorted(init)==list(range(83));got,heads=read([init.index(i) for i in range(83)],rec['opening']);assert got==pos
        wpos,wh=read(pos,w[:13]);epos,eh=read(pos,e[:12]);assert [m>>12,m&4095]==[sum(1<<i for i,h in enumerate(arm) if h==0) for arm in (wh,eh)]
        wpos,wh=read(wpos,w[13:46]);epos,eh=read(epos,e[12:45]);assert wh==eh;wpos,_=read(wpos,w[46:]);_,right=read(epos,e[45:]);assert wpos.index(right[0])==want
    rng=random.Random(118890);rho=rng.sample(range(83),83);r2=random.Random(118891);r3=random.Random(118893);controls={}
    for idx in range(2):
        d=rng.sample(range(83),83);pos=[d.index(i) for i in range(83)];hs=[[0 if rng.random()<.2 else rng.randrange(1,37) for _ in range(n)] for n in (13,12)];l=[0 if r2.random()<.2 else r2.randrange(1,37) for _ in range(33)];rh=[0 if r3.random()<.2 else r3.randrange(1,37) for _ in range(33)];cc=[]
        for arm in [hs[0]+l+[0 if idx else 19]+rh,hs[1]+l+rh]:
            pp=pos[:];ct=[]
            for h in arm:ct.append(pp.index(h));pp=[inv[int(not h)][s] for s in pp]
            cc.append(ct)
        controls['plant'+str(idx)]=[cc[0][:47],cc[1]];assert score['held']['plant'+str(idx)]==cc[0][47]
    controls['Eyes']=[p['W4'][21:68],p['E5'][21:99]];controls['rename']=[[rho[c] for c in row] for row in controls['Eyes']]
    assert score['held']['Eyes']==p['W4'][68] and score['held']['rename']==rho[p['W4'][68]];replays=0
    for name,rec in result['cases'].items():
        for phases in (base['cases'][name]['phases'],rec['phases']):
            for k,v in phases.items():
                st=gzip.decompress((D/f'{name}_{k}.z').read_bytes());assert H(st)==v['status_sha'] and v['report'][:4]==[st.count(i) for i in range(4)]
        for kind,ws in rec['witnesses'].items():
            for c,key in ws.items():assert (key['initial'] is None)==(kind=='fork_only');validate(rec,controls[name],int(c),key);replays+=1
            assert score['in_witnesses'][name][kind]==(str(score['held'][name]) in ws)
    allowed=set(range(83))-{21,57};assert set(map(int,result['cases']['Eyes']['witnesses']['fork_only']))==allowed
    files=['result.json','opening_result.json','score.json','PLAN.md','OPENING_PLAN.md','solve.cpp','opening.inc','run.py','opening.py','check.py'];summary=dict(replays=replays,hashes={f:H((D/f).read_bytes()) for f in files});(D/'audit.json').write_text(json.dumps(summary,indent=2));print('Independent per-label replays:',replays)

if __name__=='__main__':main()
