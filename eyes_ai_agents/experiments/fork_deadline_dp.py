from fork_deadline_cost import *
from functools import lru_cache
from collections import Counter
def dp(rows,start,clock,horizon,kind,details=False):
    keys=list(rows);n=len(keys)
    due={}
    for i,j in combinations(range(n),2):
        a,b=rows[keys[i]],rows[keys[j]]
        due[i,j]=next((t for t in range(start,min(len(a),len(b))-1) if t<=horizon and (a[t]==b[t+1] or b[t]==a[t+1])),999)
    req=[]
    if clock:
        for i,k in enumerate(keys):
            r=rows[k]
            for d in (82,84):
                for t in range(start,len(r)-d):
                    if r[t]==r[t+d] and t+d-1+(d==82)<=horizon:req.append((i,t,t+d-1+(d==82)))
    @lru_cache(None)
    def cost(group,t,flags,used):
        if not group:return 0
        if any(flags>>j&1 and i in group and hi<t for j,(i,lo,hi) in enumerate(req)):return 999
        if t>horizon:return 0
        if len(group)==1 and not flags:return 0
        choices=options(group,t,flags,used)
        return min(choices.values(),default=999)
    def options(group,t,flags,used):
        choices={}
        mandatory=any(due[i,j]==t for i,j in combinations(group,2))
        if not mandatory:choices[None]=cost(group,t+1,flags,used)
        for label in {rows[keys[i]][t] for i in group if t<len(rows[keys[i]])}:
            yes=tuple(i for i in group if t<len(rows[keys[i]]) and rows[keys[i]][t]==label)
            no=tuple(i for i in group if i not in yes)
            if any(due[i,j]==t for g in [yes,no] for i,j in combinations(g,2)):continue
            if kind=='one' and used:continue
            def flagsfor(g):
                return sum(1<<j for j,(i,lo,hi) in enumerate(req) if flags>>j&1 and i in g and not (g==yes and lo<=t<=hi))
            price=len(yes)*(kind!='twice' or used==1)
            choices[label]=price+cost(yes,t+1,flagsfor(yes),min(used+1,2))+cost(no,t+1,flagsfor(no),used)
        return choices
    group=tuple(range(n));mask=(1<<len(req))-1
    val=cost(group,start,mask,0)
    if not details:return val
    possible=[]
    for t in range(start,8):
        choices=options(group,t,mask,0)
        possible.extend((t,k) for k,v in choices.items() if k!=None and v==val)
        if choices.get(None)!=val:break
    return val,possible
def main():
    report=[];src=P.with_name('fork_deadline_cost.json')
    for start in (0,1):
        for clock in (False,True):
            row=next(z for z in json.loads(src.read_text())['records'] if z['policy']==0 and z['start']==start and z['clock']==clock)
            val,possible=dp(data,start,clock,120,'total',True)
            assert val==row['score']==row['lower']
            two=dp(data,start,clock,120,'twice')
            lo=start-1;hi=120
            while lo+1<hi:
                mid=(lo+hi)//2
                if dp(data,start,clock,mid,'one')>=999:hi=mid
                else:lo=mid
            report.append(dict(start=start,clock=clock,minimum=val,first=possible,panels2=two,second_by=hi))
            print(report[-1],flush=True)
    path=Path(__file__)
    files=[path,CORPUS,src,P,Path(__file__).with_name('fork_deadline_cost.py')]
    path.with_suffix('.json').write_text(json.dumps(dict(records=report,coordinates='raw zero-based header inclusive. deadline includes update at t, may use output at t+1',hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
if __name__=='__main__':main()
