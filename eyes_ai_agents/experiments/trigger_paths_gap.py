"""For a double-speed trigger, bound same-time cumulative class differences."""
from trigger_paths import *
def main():
    data=json.loads(CORPUS.read_bytes())['full']
    e=ties(data)
    p=Path(__file__)
    parent=p.with_name('trigger_paths.json')
    results=[]
    for row in json.loads(parent.read_bytes())['profiles'][:4]:
        lo,hi=row['min_gap'],row['max_gap']
        m=cp_model.CpModel()
        b={k:[0]+[m.new_bool_var(f'{k}_{t}') for t in range(1,len(data[k]))] for k in ('E4','W4')}
        def n(k,t):return sum(b[k][1:t])
        for k,r in b.items():
            for i in range(1,len(r)-lo+1):m.add(sum(r[i:i+lo])<=1)
            if hi:
                for i in range(1,len(r)-hi+1):m.add(sum(r[i:i+hi])>=1)
        for t in range(1,21):m.add(b['E4'][t]==b['W4'][t])
        diff={}
        for (k,i),(j,t) in e['H3']:
            m.add(b[k][i]==b[j][t])
            v=data[k][i]
            d=n(j,t)-n(k,i)
            if v in diff:m.add(d==diff[v])
            diff[v]=d
        a=m.new_int_var(*row['A'],'a')
        m.add(a+diff[26]+diff[40]==19+83*m.new_int_var(-4,4,'w'))
        distances=[]
        for t in [68,84,90]:
            gap=n('W4',t)-n('E4',t)
            v=m.new_int_var(0,120,'abs')
            m.add_abs_equality(v,gap)
            m.minimize(v)
            s=cp_model.CpSolver()
            s.parameters.num_search_workers=8
            s.parameters.max_time_in_seconds=10
            assert s.solve(m)==cp_model.OPTIMAL
            distances.append(s.value(v))
        print(lo,hi,distances)
        results.append([lo,hi,distances])
    p.with_suffix('.json').write_text(json.dumps(dict(bounds=results,positions=[68,84,90],coordinates='raw zero-based header-inclusive, prior trigger count',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in [p,CORPUS,parent]}),indent=1))
if __name__=='__main__':main()
