from pathlib import Path
import collections,hashlib,itertools,json,math,time

P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=json.loads((P/'result.json').read_text())
for name,digest in r['hashes'].items():assert sha(R/name)==digest
rows=json.loads((R/'data/corpus.json').read_text())['full'];assert sum(map(len,rows.values()))==1036
engine=list(rows)
marker=json.loads((R/'experiments/marker_trail/result.json').read_text())
trail=[engine[i] for i in marker['chosen']['order']]
controljson=json.loads((R/'experiments/omission_actual/inputs.json').read_text())
control=dict(zip(rows,next(c['full'] for c in controljson['cases'] if c['name']=='control')))

def check_lf(last,record):
    ranked=sorted((v,i) for i,v in enumerate(last));lf=[None]*len(last)
    for row,(_,source) in enumerate(ranked):lf[source]=row
    assert lf==record['lf'] and sorted(lf)==list(range(len(last)))
    covered=[]
    for cycle in record['cycles']:
        assert all(lf[a]==b for a,b in zip(cycle,cycle[1:]+cycle[:1]));covered+=cycle
    assert sorted(covered)==list(range(len(last)))
    gcd=math.gcd(*collections.Counter(last).values());assert gcd==record['count_gcd']
    expected='UNKNOWN_PERIODIC_COUNTS' if gcd!=1 else ('FORMAT_COMPATIBLE' if len(record['cycles'])==1 else 'INVALID_ALL_PRIMARIES')
    assert expected==record['status']
    assert hashlib.sha256(bytes(last)).hexdigest()==record['column_sha256']
    return lf

def inverse_table(last):
    cells=[bytes([c]) for c in last];table=[b'']*len(last)
    for _ in last:table=sorted(c+suffix for c,suffix in zip(cells,table))
    return table
def verify_all_primaries(last):
    raw=bytes(last);table=inverse_table(last);counts=collections.Counter(raw)
    valid=[];forward_checks=0
    for primary,text in enumerate(table):
        if collections.Counter(text)!=counts:continue
        forward_checks+=1
        matrix=sorted(text[i:]+text[:i] for i in range(len(text)))
        if bytes(row[-1] for row in matrix)==raw and matrix[primary]==text:valid.append(primary)
    return valid,forward_checks

for plant in r['plants']:
    last=plant['last'];lf=check_lf(last,plant['result']);text=bytes(plant['text']);p=plant['primary']
    assert hashlib.sha256(text).hexdigest()==plant['input_sha256']
    matrix=sorted(text[i:]+text[:i] for i in range(len(text)))
    assert list(bytes(row[-1] for row in matrix))==last and matrix[p]==text
    out=[];at=p
    for _ in last:out.append(last[at]);at=lf[at]
    assert bytes(reversed(out))==text
for item in r['periodic']:
    check_lf(item['last'],item['result'])
    valid,_=verify_all_primaries(item['last']);assert valid==list(range(6))
count=0
for n in range(1,7):
    for last in itertools.product(range(3),repeat=n):
        ranked=sorted((v,i) for i,v in enumerate(last));lf=[0]*n
        for j,(_,i) in enumerate(ranked):lf[i]=j
        seen=set();cycles=0
        for start in range(n):
            if start in seen:continue
            cycles+=1;i=start
            while i not in seen:seen.add(i);i=lf[i]
        valid,_=verify_all_primaries(last)
        if math.gcd(*collections.Counter(last).values())==1:assert bool(valid)==(cycles==1)
        count+=1
assert count==r['tiny_columns']==1092
summary={};singletons=[]
for name,data in [('actual',rows),('control',control)]:
    assert len(r[name])==4;out=[]
    for saved in r[name]:
        order=engine if saved['order_name']=='engine' else trail
        assert saved['order']==order;h=saved['h'];column=[];spans=[];source=[]
        for panel in order:
            start=len(column);column+=data[panel][h:]
            source.extend((panel,i) for i in range(h,len(data[panel])))
            spans.append(dict(panel=panel,raw_interval=[h,len(data[panel])],joined_interval=[start,len(column)]))
        assert saved['spans']==spans and len(column)==1036-9*h
        check_lf(column,saved['result']);valid,forward_checks=verify_all_primaries(column)
        assert (bool(valid))==(saved['result']['status']=='FORMAT_COMPATIBLE')
        assert not valid
        out.append(dict(order=saved['order_name'],h=h,primary_checks=len(column),
                        direct_forward_checks_after_count_filter=forward_checks,valid_primaries=valid))
        if name=='actual':
            for cycle in saved['result']['cycles']:
                if len(cycle)==1:
                    at=cycle[0];panel,pos=source[at]
                    singletons.append(dict(order=saved['order_name'],h=h,joined_index=at,
                                           panel=panel,raw_position=pos,value=column[at]))
    summary[name]=out;print(name,'all primaries verified',flush=True)
receipt=dict(status='PASS',summary=summary,actual_singleton_cycle_coordinates=singletons,
             result_sha256=sha(P/'result.json'),checker_sha256=sha(Path(__file__)))
(P/'check.json').write_text(json.dumps(receipt,indent=2)+'\n')
print('Singleton coordinates',singletons)
