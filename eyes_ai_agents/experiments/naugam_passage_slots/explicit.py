from prepare import HERE
prim=(HERE/'sweep.cpp').read_text()
ref=(HERE/'reference.cpp').read_text()
body=ref[ref.index('M bit('):ref.index('int main')]
body=body.replace('int emitted,int d,int s,int K','int emitted,int d,int s').replace('for(int h=0;h<K;h++)','for(int h=0;h<83;h++)')
body=body.replace('S candidates;bool feasible=true;','S candidates;bool feasible=true;M used=0;')
body=body.replace('candidates[c]=choices;','if(!(choices&(choices-1))){if(used&choices){feasible=false;break;}used|=choices;}candidates[c]=choices;')
prim=prim[:prim.index('bool step(')]+'using M=Mask; using S=State;\n'+body+prim[prim.index('bool solve('):]
prim=prim.replace('!step(','!filter(')
src=(HERE/'finish.cpp').read_text().replace('#include "sweep.cpp"',prim)
(HERE/'explicit.cpp').write_text(src)
