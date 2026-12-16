"""Congruence constraints for anonymous aligned reads, private window entries and one trigger."""
from pathlib import Path
import hashlib
import json
from itertools import combinations
import numpy as np
from numba import njit

HERE=Path(__file__).resolve().parent

@njit
def fold(ct,begin,end,group,tokens,guard):
    # Times for private windows occupy separate ranges with a terminal state each.
    n=83;size=len(ct)*n
    par=np.arange(size);tail=np.arange(size);nxt=np.full(size,-1)
    role=np.zeros(size,np.int8) # ordinary, trigger, or reserve
    step=np.full(len(ct),-1)
    last=np.full(49,-1)
    work=[(0,0)]
    for start,stop in zip(begin,end):
        for t in range(start,stop):
            step[t]=group[t];q=t*n+ct[t]
            role[q]|=1<<group[t]
            if guard:role[q+n]|=4
            if role[q] not in (1,2):return False
            token=tokens[t]
            if last[token]>=0:work.append((q,last[token]))
            last[token]=q
    while work:
        x,y=work.pop()
        while x!=par[x]:
            par[x]=par[par[x]];x=par[x]
        while y!=par[y]:
            par[y]=par[par[y]];y=par[y]
        if x==y:continue
        merged=role[x]|role[y]
        if merged not in (0,1,2,4):return False
        u=x
        while u>=0:
            t=u//n
            v=y
            while v>=0:
                s=v//n
                if s==t:return False
                if step[t]>=0 and step[t]==step[s]:work.append((u+n,v+n))
                if t and s and step[t-1]>=0 and step[t-1]==step[s-1]:work.append((u-n,v-n))
                v=nxt[v]
            u=nxt[u]
        par[y]=x;nxt[tail[x]]=y;tail[x]=tail[y];role[x]=merged
    return True


def make(rows,edits,insert,extra=None):
    edits={tuple(e) for e in edits}
    raw=[];cs=[];tokens=[];starts=[];ends=[]
    for p,row in enumerate(rows):
        starts.append(len(raw))
        for t,c in enumerate(row):
            a=t-(p==1 and t>8)
            gap=p==1 and t==8
            special=(gap and insert) or (not gap and (a,p) in edits)
            code=46 if special else 45 if gap else a
            if extra and code==extra[1]:code=extra[0]
            raw.append(c);cs.append(int(special));tokens.append(code)
        ends.append(len(raw))
        raw.append(-1);cs.append(-1);tokens.append(-1)
    return tuple(np.array(x) for x in (raw,starts,ends,cs,tokens))


def main():
    source=HERE.parent/'data/corpus.json';data=json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    rows=[data['E4'][57:102],data['W4'][59:105],data['E5'][58:103]]
    prior=HERE/'triple_branch_gap.json'
    cases=next(r['solutions'] for r in json.loads(prior.read_bytes())['results'] if r['w4_omitted']==67)
    assert len(cases)==120
    results=[]
    for edits in cases:
        for insert in (False,True):
            args=make(rows,edits,insert)
            clean=fold(*args,False)
            ok=fold(*args,True) if clean else False
            results.append(dict(edits=edits,insert=insert,unguarded=clean,guarded=ok))
    good=[r for r in results if r['guarded']]
    assert any({tuple(e) for e in r['edits']}=={(10,0),(41,2)} and not r['insert'] for r in good)
    print('surviving',[(ins,sum(r['unguarded'] for r in results if r['insert']==ins),sum(r['guarded'] for r in results if r['insert']==ins)) for ins in (False,True)],flush=True)
    # A proposed repeat in the common 45-position input is impossible if even
    # one new head tie contradicts every surviving schedule.
    universal=set(combinations(range(45),2))
    for r in good:
        edits=r['edits']
        universal={pair for pair in universal if not fold(*make(rows,edits,r['insert'],pair),True)}
        if not universal:break
    print('universal forbidden head ties',len(universal),sorted(universal)[:30],flush=True)
    # Independent two-card certificate; all times below are raw indices.
    assert data['E4'][67]==data['E4'][90]==data['E4'][94]==26
    assert data['W4'][67]==data['W4'][93]==21
    assert 90-57==93-59-1  # Same aligned input, after West insertion.
    exponents=[t-67-1 for t in (90,93,94)]
    possible_periods=[m for m in range(1,84) if (exponents[1]-exponents[0])%m==0]
    assert possible_periods==[1,3]
    assert all((exponents[2]-exponents[0]-1)%m==0 for m in possible_periods)
    certificate=dict(E4=[67,90,94],W4=[67,93],postTriggerOrdinaryUpdates=exponents,
                     possiblePeriods=possible_periods)
    files=(source,prior,Path(__file__))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,forbidden=sorted(universal),twoCardCertificate=certificate,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()
