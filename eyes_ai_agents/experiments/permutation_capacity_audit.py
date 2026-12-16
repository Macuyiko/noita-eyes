"""Independent mask-set oracle and full replay without the pairwise preliminary costs."""
from itertools import combinations
from hashlib import sha256
import json, random
from pathlib import Path
from permutation_subset_capacity import trial

def main():
    rng=random.Random(2087)
    for _ in range(250):
        n=rng.randrange(1,10)
        times=[set(rng.choices(range(20),k=rng.randrange(1,8))) for _ in range(n+3)]
        k=rng.randrange(1,n+1)
        def supports(H,T):
            return any(all((p-t)%n in H for t in T) for p in range(n))
        possible=any(sum(supports(set(h),t) for t in times)>=n for h in combinations(range(n),k))
        assert trial(times,n,k,1000000)[0]==int(possible)
    p=Path(__file__);corpus=p.parent.parent/'data/corpus.json'
    data=json.loads(corpus.read_bytes())['full']
    ts=[{i for r in data.values() for i,c in enumerate(r[1:]) if c==x} for x in range(83)]
    prior=p.with_name('permutation_subset_capacity.json')
    costs=json.loads(prior.read_bytes())['costs']
    checks={}
    for n in range(1,84):
        status,nodes=trial(ts,n,costs[n]-1,2000000)
        checks[n]=(status,nodes)
        assert status==0,(n,status)
    # Improve a bound only on a completed exhaustive failure.
    for n in range(42,84):
        for k in range(costs[n],min(43,n)):
            status,nodes=trial(ts,n,k,2000000)
            if status!=0:break
            costs[n]=k+1
            checks[n]=(status,nodes)
    dp=[0]
    for j in range(1,84):dp.append(min(dp[j-n]+costs[n] for n in range(1,j+1)))
    print('independent capacity replay',dp[-1],sum(v[1] for v in checks.values()),flush=True)
    for n in (19,42,60,75,83):
        k=37 if n>=37 else 12
        used=rng.sample(range(n),k)
        plant=[{(x-rng.choice(used))%n for _ in range(25)} for x in range(n)]
        assert all(len({(x-t)%n for t in group}-set(used))==0 for x,group in enumerate(plant))
        # Search caps cannot certify an exclusion.
        assert trial(plant,n,k,25000)[0]!=0
    p.with_suffix('.json').write_text(json.dumps(dict(seed=2087,oracle_cases=250,checks=checks,costs=costs,dp=dp,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in (p,corpus,prior,p.with_name('permutation_subset_capacity.py'),p.with_name('permutation_untied_capacity.py'))}),indent=1))

if __name__=='__main__':main()

