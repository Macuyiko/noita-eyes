from inputs import HERE
s=(HERE/'sweep.cpp').read_text()
s=s.replace('int reverse){','int reverse,int pinned){',1)
s=s.replace('    for(int n=0;n<28;n++){','    if(pinned>=0)for(auto& p:states)p[0][66]&=Mask(1)<<pinned;\n    for(int n=0;n<28;n++){',1)
s=s.replace('bool ok=solve(rows,key,reverse);','vector<int> live;for(int p=0;p<key.k;p++)if(solve(rows,key,reverse,p))live.push_back(p);')
s=s.replace('        cout<<key.id<<" "<<key.s<<" "<<key.k<<" "<<ok<<endl;','        {cout<<key.id<<" "<<key.s<<" "<<key.k<<" "<<live.size();for(int p:live)cout<<" "<<p;cout<<endl;}')
(HERE/'split.cpp').write_text(s)
jobs={tuple(map(int,l.split()[:3])):l for l in (HERE/'eyes.jobs').read_text().splitlines()}
keep=[tuple(map(int,l.split()[:3])) for l in (HERE/'eyes.out').read_text().splitlines() if l.endswith(' 1')]
(HERE/'fork.jobs').write_text('\n'.join(jobs[j] for j in keep))
(HERE/'fork.in').write_bytes((HERE/'eyes.in').read_bytes())
