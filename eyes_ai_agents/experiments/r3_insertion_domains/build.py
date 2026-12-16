from inputs import HERE
s=(HERE.parent/'r3_shared_prefix/scan.cpp').read_text()
s=s.replace('    int probes=0;','    int probes=0;\n    int policy=0;')
start=s.index('    bool propagate(')
s=s[:start]+'''    bool ties(Data& state){
        const int spec[][5]={{7,33,8,32,33},{7,67,8,65,33},{6,68,7,71,33}};
        for(int t=0;t<3;t++){
            if(t==2 && policy!=2 && policy!=3)continue;
            if(t<2 && policy!=1 && policy!=2)continue;
            const auto* v=spec[t];
            int a=v[0],x=v[1],b=v[2],y=v[3],n=v[4];
            array<int,N> heads;heads.fill(-1);
            for(int i=0;i<n;i++){
                int u=rows[a][x+i],w=rows[b][y+i];
                if(heads[u]!=-1 && heads[u]!=w)return false;
                heads[u]=w;
            }
            for(int i=0;i<=n;i++)for(int u=0;u<N;u++)if(heads[u]>=0){
                auto& A=state[a][x+i][u];auto& B=state[b][y+i][heads[u]];
                A&=B;B=A;if(!A)return false;
            }
        }
        return true;
    }
'''+s[start:]
s=s.replace('for(int round=0;round<5;round++){','for(int round=0;round<16;round++){\n            if(!ties(state))return false;')
s=s.replace('bool backward=argc>2;','int policy=stoi(argv[2]);bool backward=argc>3;').replace('argc>3?stoi(argv[3]):1000;int mask=argc>4?stoi(argv[4]):511','argc>4?stoi(argv[4]):1000;int mask=511')
s=s.replace('j.k,1,0,0,Move(j.perm)','j.k,1,0,0,policy,Move(j.perm)')
(p:=HERE/'scan.cpp').write_text(s)
