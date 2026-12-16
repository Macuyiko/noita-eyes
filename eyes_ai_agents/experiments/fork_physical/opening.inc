int opening[20];P ai,gi;Domains preSlots;
void prepareOpening(){ifstream of("opening");for(auto &c:opening)of>>c;if(!of)abort();for(int i=0;i<N;i++){ai[A[i]]=i;gi[G[i]]=i;}
 for(int c=0;c<N;c++){M v=ALL;for(int x:opening){M u=0;while(v){int s=low(v);v&=v-1;if(c==x){if(s==0)u|=bit(gi[s]);if(s>0&&s<37)u|=bit(ai[s]);}else{u|=bit(ai[s]);if(s)u|=bit(gi[s]);}}v=u;}preSlots[c]=v;}}
struct Both: Search {
 bool setup(uint32_t code){if(!Search::setup(code))return false;for(int c:opening)if(group[c]<0){int g=n++;group[c]=g;members[g].push_back(c);start[g]=ALL;for(int j=0;j<N;j++){base[c][j]=slot[c][j]=j;footprint[g][j]=bit(j);}}
 for(int c=0;c<N;c++)if(group[c]>=0 && !narrow(start,c,preSlots[c]))return false;return true;}
 struct Options{M choices[2];int size;};
 Options options(int c,const P& f,Domains& d,bool back){int g=group[c];M v=d[g],a=0,b=0,win=0;int trig=f[back?41:0];for(int j=1;j<37;j++)win|=bit(f[back?ai[j]:j]);while(v){int k=low(v);v&=v-1;int p=slot[c][k];if(win&bit(p))a|=bit(k);else if(trig==p)b|=bit(k);}return {{a,b},pop(a|b)};}
 bool run(int t,int r,const P& f,const P& w,const P& rev,Domains& d){peak=max(peak,t+r);if(++nodes>cap){capped=true;return false;}if(!prune(d))return false;if(t==67&&r==20)return pack(d);
 int cf=t<33?L[1][t]:t==33?ins:t<67?post[t-34]:0,cr=r<20?opening[19-r]:0;Options forward{},back{};if(t<67)forward=options(cf,t==33?w:f,d,false);if(r<20)back=options(cr,rev,d,true);
 if((t<67&&!forward.size)||(r<20&&!back.size))return false;
 // Prefer a forced flag, then the read restricting the greatest fraction of origins.
 int nf=bool(forward.choices[0])+bool(forward.choices[1]), nb=bool(back.choices[0])+bool(back.choices[1]);
 bool backwards=t==67||(r<20&&(nb<nf||(nb==nf&&back.size*pop(d[group[cf]])<forward.size*pop(d[group[cr]]))));
 auto opts=backwards?back:forward;int c=backwards?cr:cf;
 for(int z=0;z<2&&!capped;z++)if(opts.choices[z]){auto next=d;next[group[c]]=opts.choices[z];const P& u=z?G:A;
 if(backwards){if(run(t,r+1,f,w,move(rev,z?gi:ai),next))return true;}
 else if(t<33){if(run(t+1,r,move(f,u),move(w,u),rev,next))return true;}
 else if(t==33){if(run(t+1,r,f,move(w,u),rev,next))return true;}
 else if(run(t+1,r,move(f,u),w,rev,next))return true;}
 return false;}
};
