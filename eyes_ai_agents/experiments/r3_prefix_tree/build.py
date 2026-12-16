from pathlib import Path
p=Path(__file__).resolve().parent
scan=(p.parent/'r3_shared_prefix/scan.cpp').read_text()
tree=(p/'tree.cpp').read_text()
tree=tree[tree.index('#include <map>'):]
a=tree.index('int low(');b=tree.index('struct Node{',a)
tree=tree[:a]+tree[b:]
tree=tree.replace('    int depth;','    int depth;\n    vector<int> panels;\n    State limits;')
tree=tree.replace('        Mask z=Mask(1)<<a.origins[0];\n        for(bool space', '''        for(int c=0;c<N;c++){
            Mask notallowed=ALL^trie[a.node].limits[c];
            while(notallowed){
                Mask bit=notallowed&-notallowed;notallowed^=bit;
                root[c]&=~(Mask(1)<<a.origins[low(bit)]);
            }
            if(!root[c])return 0;
        }
        Perm temp;
        if(!matching(root,temp))return 0;
        Mask z=Mask(1)<<a.origins[0];
        for(bool space''')
tree=tree.replace('    Rows rows(9);','    Rows rows(9),body(9);\n    int panel=0;')
tree=tree.replace('int c;in>>c;if(t<clip)r.push_back(c);','int c;in>>c;body[panel].push_back(c);if(t<clip)r.push_back(c);')
tree=tree.replace('            p=nodes[p].next[c];','            p=nodes[p].next[c];nodes[p].panels.push_back(panel);')
tree=tree.replace('        }\n    }\n    vector<Job> jobs;', '        }\n        panel++;\n    }\n    vector<Job> jobs;')
tree=tree.replace('        State state;state.fill(ALL);Perm id;', '''        auto j=jobs[i];Perm inv;for(int x=0;x<N;x++)inv[j.perm[x]]=x;
        Search sweep{body,j.s,j.k,1,0,0,Move(j.perm),Move(inv),{},false};
        State state;state.fill(ALL);
        Data domains;
        for(auto& r:body){
            domains.emplace_back(r.size()+1,state);
            for(int t=0;t<int(r.size());t++)domains.back()[t][r[t]]=(Mask(1)<<j.k)-1;
        }
        Perm temp;bool pass=sweep.propagate(domains,temp);
        for(auto& node:search.trie){
            node.limits=state;
            if(!node.depth)continue;
            for(int panel:node.panels)for(int c=0;c<N;c++)node.limits[c]&=domains[panel][node.depth-1][c];
        }
        for(auto& v:domains)for(int c=0;c<N;c++)state[c]&=v[0][c];
        Perm id;''')
tree=tree.replace('int status=search.walk(state,todo);auto j=jobs[i];','int status=pass?search.walk(state,todo):0;')
(p/'seeded.cpp').write_text(scan[:scan.index('int main(int argc,char**argv)')]+tree)
