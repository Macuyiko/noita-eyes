using System;
using System.Collections.Generic;
using System.Threading.Tasks;
using U = System.UInt128;

public class OrdinalScan {
    static U all = ((U)1<<83)-1;
    static U rot(U x,int n){n=(n+166)%83;return ((x<<n)&all)|(x>>(83-n));}
    static U bit(int h){return (U)1<<h;}
    static U swap(U x,int h,int m){return (((x>>h)^(x>>m))&1)!=0 ? x^(bit(h)|bit(m)):x;}
    public class Report {
        public int Count,Tagged,RootMatched;
        public List<int[]> Live = new List<int[]>();
    }
    static bool match(U[] domains,int c,int[] owners,bool[] seen){
        for(int i=0;i<83;i++) if(!seen[i] && (domains[c]&bit(i))!=0){
            seen[i]=true;
            if(owners[i]<0 || match(domains,owners[i],owners,seen)){owners[i]=c;return true;}
        }
        return false;
    }
    static bool forward(int[][] data,int d,int s,int k,int a,int g){
        U w=bit(k)-1;
        U[] root=new U[83];Array.Fill(root,all);
        U free=all;
        for(int j=0;j<9;j++)free ^= bit(a+j*g);
        Array.Fill(root,free);
        for(int j=0;j<9;j++)root[data[j][0]]=bit(a+j*g);
        foreach(var row in data){
            U[] v=(U[])root.Clone();
            foreach(int c in row){
                U heads=v[c]&w;
                if(heads==0)return false;
                U passive=rot(heads,d);
                U stay=all;
                if(U.PopCount(heads)<=2){
                    U forbidden=all;
                    for(U b=heads;b!=0;b&=b-1){U h=b & (~b+1);forbidden &= h | rot(h,d);}
                    stay ^= forbidden;
                }
                U singles=0,occupation=0;
                for(int l=0;l<83;l++){
                    U z=l==c?rot(heads,d+s):rot((v[l]&stay)|rot(v[l]&passive,-d),s);
                    if(z==0)return false;
                    if((z&(z-1))==0){if((singles&z)!=0)return false;singles |= z;}
                    occupation |= z;v[l]=z;
                }
                if(occupation!=all)return false;
                for(int l=0;l<83;l++)if((v[l]&(v[l]-1))!=0){v[l]&=~singles;if(v[l]==0)return false;}
            }
        }
        return true;
    }
    public static Report Run(int[][] data,int d,int s){
        var r=new Report();
        int t=(d+s)%83,k=Math.Min(t,83-t);
        if(k<9)return r;
        U w=bit(k)-1;
        U[,] before=new U[9,83];
        for(int j=0;j<9;j++){
            for(int c=0;c<83;c++){
                U x=all;
                for(int n=data[j].Length-1;n>=1 && x!=0;n--){
                    x=rot(x,-s);
                    x=data[j][n]==c ? rot(x,-d)&w : x|rot(x&w,d);
                }
                before[j,c]=rot(x,-s);
            }
        }
        for(int g=1;8*g<k;g++)for(int a=0;a+8*g<k;a++){
            r.Count++;
            bool ok=true;
            for(int l=0;l<9 && ok;l++)for(int j=0;j<9 && ok;j++){
                int h=a+j*g,m=(h+d)%83;
                ok=(swap(before[j,data[l][0]],h,m)&bit(a+l*g))!=0;
            }
            if(!ok)continue;r.Tagged++;
            U[] dom=new U[83];Array.Fill(dom,all);
            for(int j=0;j<9;j++){
                int h=a+j*g,m=(h+d)%83;
                dom[data[j][0]] &= bit(h);
                for(int c=0;c<83;c++)dom[c] &= swap(before[j,c],h,m);
            }
            int[] owners=new int[83];Array.Fill(owners,-1);
            for(int c=0;c<83 && ok;c++)ok=match(dom,c,owners,new bool[83]);
            if(!ok)continue;r.RootMatched++;
            if(forward(data,d,s,k,a,g))r.Live.Add(new[]{d,s,k,a,g});
        }
        return r;
    }
    public static Report Grid(int[][] data){
        var total=new Report();
        Parallel.For(1,83,new ParallelOptions{MaxDegreeOfParallelism=12},d=>{
            for(int s=0;s<83;s++){
                var r=Run(data,d,s);
                lock(total){total.Count+=r.Count;total.Tagged+=r.Tagged;total.RootMatched+=r.RootMatched;total.Live.AddRange(r.Live);}
            }
        });
        total.Live.Sort((a,b)=>{for(int j=0;j<5;j++)if(a[j]!=b[j])return a[j]-b[j];return 0;});
        return total;
    }
}
