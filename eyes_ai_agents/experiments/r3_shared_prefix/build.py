from pathlib import Path
HERE=Path(__file__).resolve().parent
root=HERE.parent
s=(root/'r3_front_probe/probe.cpp').read_text()
a=s.index('int main(int argc,char**argv)')
s=s[:a]+'''int main(int argc,char**argv){
    string tag=argv[1];bool backward=argc>2;int clip=argc>3?stoi(argv[3]):1000;int mask=argc>4?stoi(argv[4]):511;
    Rows rows;ifstream in(tag+".in");
    for(int p=0;p<9;p++){
        int n;in>>n;vector<int> r(n);for(int& c:r)in>>c;
        if(!(mask>>p&1))continue;
        if(int(r.size())>clip)r.resize(clip);
        rows.push_back(move(r));
    }
    vector<Job> jobs;ifstream f(tag+".jobs");Job j;
    while(f>>j.id>>j.s>>j.k){
        for(int& x:j.perm)f>>x;jobs.push_back(j);
    }
    #pragma omp parallel for schedule(dynamic,1) num_threads(8)
    for(int i=0;i<int(jobs.size());i++){
        auto& j=jobs[i];Perm inv;for(int x=0;x<N;x++)inv[j.perm[x]]=x;
        Search solver{rows,j.s,j.k,1,0,0,Move(j.perm),Move(inv),{},backward};
        State full;full.fill(ALL);Data state;
        for(auto& r:rows){
            state.emplace_back(r.size()+1,full);
            for(int t=0;t<int(r.size());t++)state.back()[t][r[t]]=(Mask(1)<<j.k)-1;
        }
        Perm chart;
        bool ok=solver.propagate(state,chart);
        #pragma omp critical
        cout<<j.id<<" "<<j.s<<" "<<j.k<<" "<<ok<<endl;
    }
}
'''
(HERE/'scan.cpp').write_text(s)
old=root/'r3_trigger_domains'
(HERE/'eyes.in').write_bytes((old/'eyes.in').read_bytes())
(HERE/'eyes.jobs').write_text('\n'.join(l for l in (old/'eyes.jobs').read_text().splitlines() if not l.startswith('0 ')))
for src in old.glob('plant*.jobs'):
    (HERE/src.name).write_bytes(src.read_bytes())
    dest=src.with_suffix('.in')
    (HERE/dest.name).write_bytes(dest.read_bytes())
