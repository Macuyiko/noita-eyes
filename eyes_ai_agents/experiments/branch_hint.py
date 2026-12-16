from branch_swap import *
import inspect
f=Path(__file__)
src=f.with_suffix('.cpp').with_name('branch_swap.cpp').read_text()
src=src.replace(' int bound(){',' int bound(string mask){').replace('s->bound()', 's->bound(m)').replace('  vector<pair<int,vector<int>>> order;', """
  auto hint=mask.substr(mask.size()-13,12);
  for(int j=0;j<3;j++){
   auto &a=events[j];
   int x=stoi(hint.substr(j*4,2)),y=stoi(hint.substr(j*4+2,2));
   a={a[x],a[y]};
  }
  for(int j=0;j<3;j++){
   auto &a=events[j];int start=a[0]/N*N;
   for(int i=start;i<start+N;i++)if(i!=a[0]&&i!=a[1])a.push_back(i);
  }
  // Try the true pairs first.
  """).replace('for(auto &a:events){int k=pack(a);order.emplace_back(k,a);}sort(order.rbegin(),order.rend());for(int j=0;j<3;j++)events[j]=order[j].second;', '')
Path('tmp/branch_hint.cpp').write_text(src)
subprocess.run(['g++','-O3','-march=native','-static','tmp/branch_hint.cpp','-o','tmp/branch_hint.exe'],check=True)
exec(inspect.getsource(plant).replace('if z==72:deck','if z==72:hint[k,i]=[deck[a],deck[b]];deck'))
data=json.loads(f.with_name('branch_swap.json').read_text())
rng=random.Random(2225)
tiny=[frozenset(map(tuple,e)) for e,a in zip(data['kept'],data['bounds'])if a<=2]
out=[]
for e,(ev,key,r,s) in zip(rng.sample(tiny,12),data['controls']):
    hint={}
    ex.D,digest=plant(rng,e)
    assert digest==key
    mask=''.join('%02d'%c for k in ('W1','E1','E2')for u in sorted(hint)if u[0]==k for c in hint[u])+'2'
    assert run([e],'hint',mask)==[1]
    out.append([key,s,mask])
print(Counter(t[1] for t in out),len(out))
f.with_suffix('.json').write_text(json.dumps(dict(results=out,sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in (f,Path('tmp/branch_hint.cpp'),f.with_name('branch_swap.json'))})))
