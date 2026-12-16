from joint import *


def build():
    src=compiled().replace('struct Both: Search {',(D/'look.inc').read_text()+'''struct Both: Search {
    bool project(int t,const P& f,const P& w,Domains& d){P iw,ie;for(int i=0;i<83;i++){iw[w[i]]=i;ie[f[i]]=i;}
        for(const auto& tab:look){int x=tab.e,y=tab.w,a=group[x],b=group[y];if(a<0||b<0)continue;M ma=d[a],mb=d[b];
        if(a==b){M keep=0;while(ma){int s=low(ma);ma&=ma-1;if(tab.p[t][iw[slot[y][s]]]&bit(ie[slot[x][s]]))keep|=bit(s);}if(!(d[a]=keep))return false;}
        else if(!(mb&(mb-1))){M allowed=tab.p[t][iw[slot[y][low(mb)]]],keep=0;while(ma){int s=low(ma);ma&=ma-1;if(allowed&bit(ie[slot[x][s]]))keep|=bit(s);}if(!(d[a]=keep))return false;}
        else if(!(ma&(ma-1))){M test=bit(ie[slot[x][low(ma)]]),keep=0;while(mb){int s=low(mb);mb&=mb-1;if(tab.p[t][iw[slot[y][s]]]&test)keep|=bit(s);}if(!(d[b]=keep))return false;}}
        return true;}
    ''').replace('initJoint();','initJoint();initLook();').replace('if(t==34&&!edges(d))','if(t<=33 && (t%4==0 || t>=30) && !project(t,f,w,d))return false;if(t==34&&!edges(d))');return src


def main():
    # Reuse the exact input assembly/physical verifier; change only the frontier,
    # the full-reveal budget and the result filenames. Preserve earlier receipts.
    text=(D/'joint.py').read_text();start=text.index('def main():');s=text[start:text.index("if __name__==",start)]
    s=s.replace("src=compiled()","src=build()").replace("'joint.json'","'look.json'").replace("f'joint_{name}_{n}_{cap}.z'","f'look_{name}_{n}_{cap}.z'").replace("D/'JOINT_PLAN.md'","D/'LOOK_PLAN.md'").replace("*,", "*,")
    s=s.replace("for n,cap in [(4,4096),(12,4096),(33,4096),(33,65536)]:",'''prior=json.loads((D/'joint.json').read_bytes())['cases'][name]
            for step,receipt in prior.items():
                if step=='initial_tapes':continue
                n0,cp=map(int,step.split('/'));g0=sorted(group);random.Random(118899).shuffle(g0);st=gzip.decompress((D/f'joint_{name}_{n0}_{cp}.z').read_bytes());assert H(st)==receipt['status_sha'] and H(array.array('I',g0).tobytes())==receipt['group_sha'];group=[m for m,v in zip(g0,st) if v]
            rec['input_tapes']=len(group)
            for n,cap in [(33,65536)]:''').replace("if not group or (cap>4096 and rec['33/4096']['witnesses']):break","if not group:break").replace("cap,180,12,0,-1","cap,240,12,0,-1").replace('timeout=220','timeout=280');env=dict(globals());exec(s,env);env['main']()

if __name__=='__main__':main()
