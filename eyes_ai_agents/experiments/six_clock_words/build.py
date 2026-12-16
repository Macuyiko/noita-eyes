from data import HERE
s=(HERE/'scan.cpp').read_text()
s=s.replace('int main(int argc','#include "bound.inc"\nint main(int argc')
s=s.replace('long long counts[8]{};','int best[3]={34,28,32}; long long counts[8]{};')
a=s.index('                if(g.possible')
b=s.index('    for(int j=0;j<8;j++){cout',a)
s=s[:a]+'''                Bits kept=0,all=(Bits(1)<<edges.size())-1;
                while(best[m]>0 && repair(edges,all,best[m]-1,kept)){
                    best[m]=int(edges.size())-__builtin_popcountll(kept);
                    cout<<m<<" "<<best[m]<<" "<<a<<" "<<b<<" "<<kept;
                    for(int i=0;i<9;i++)cout<<" "<<(i==z[0]?p:i==z[2]?q:phases[i][0]);cout<<endl;
                }
            }
        }
    }
}
'''
(HERE/'bound.cpp').write_text(s)
