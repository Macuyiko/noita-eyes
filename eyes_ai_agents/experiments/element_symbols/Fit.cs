using System;
using System.Collections.Generic;
using System.Diagnostics;
public class CoordinateRestart { public int[] Key; public double Score; public int Cleanup; }
public class CoordinateResult { public string Status;public double Seconds;public long Proposals;public List<CoordinateRestart> Restarts=new List<CoordinateRestart>(); }
public class CoordinateFit {
    static double At(int[] c,int[] k,double[] table,int i) {
        if(c[i]<0||c[i+1]<0||c[i+2]<0||c[i+3]<0)return 0;
        return table[((k[c[i]]*25+k[c[i+1]])*25+k[c[i+2]])*25+k[c[i+3]]];
    }
    public static double Score(int[] c,int[] k,double[] table) {
        double score=0;for(int i=0;i<c.Length-3;i++)score+=At(c,k,table,i);return score;
    }
    public static CoordinateResult Run(int[] c,double[] table,int[] referenceOrder,int seed) {
        int[][] affected=new int[625][];
        for(int a=0;a<25;a++)for(int b=a+1;b<25;b++) {
            List<int> rows=new List<int>();
            for(int i=0;i<c.Length-3;i++) {
                bool hit=false;for(int j=0;j<4;j++)if(c[i+j]==a||c[i+j]==b)hit=true;
                if(hit)rows.Add(i);
            }
            affected[a*25+b]=rows.ToArray();affected[b*25+a]=affected[a*25+b];
        }
        var result=new CoordinateResult{Status="RUNNING"};var watch=Stopwatch.StartNew();
        for(int restart=0;restart<8;restart++) {
            var random=new Random(seed+restart);int[] key=new int[25];
            for(int i=0;i<25;i++)key[i]=i;
            if(restart==0) {
                int[] counts=new int[25];foreach(int x in c)if(x>=0)counts[x]++;
                int[] order=new int[25];for(int i=0;i<25;i++)order[i]=i;
                Array.Sort(order,(a,b)=>counts[a]!=counts[b]?counts[b].CompareTo(counts[a]):a.CompareTo(b));
                for(int i=0;i<25;i++)key[order[i]]=referenceOrder[i];
            } else for(int i=24;i>0;i--){int j=random.Next(i+1),v=key[i];key[i]=key[j];key[j]=v;}
            double score=Score(c,key,table),bestScore=score;int[] best=(int[])key.Clone();
            for(int proposal=0;proposal<200000;proposal++) {
                if((proposal&1023)==0&&watch.Elapsed.TotalSeconds>55){result.Status="UNKNOWN_TIME";result.Seconds=watch.Elapsed.TotalSeconds;return result;}
                int a=random.Next(25),b=(a+1+random.Next(24))%25;int[] rows=affected[a*25+b];
                double delta=0;foreach(int i in rows)delta-=At(c,key,table,i);
                int v=key[a];key[a]=key[b];key[b]=v;
                foreach(int i in rows)delta+=At(c,key,table,i);
                double temperature=20.0-19.8*proposal/199999.0;
                if(delta>=0||random.NextDouble()<Math.Exp(delta/temperature)) {
                    score+=delta;if(score>bestScore){bestScore=score;best=(int[])key.Clone();}
                } else {v=key[a];key[a]=key[b];key[b]=v;}
                result.Proposals++;
            }
            key=best;int cleanup=0;
            for(;cleanup<50;cleanup++) {
                double improvement=0;int aa=-1,bb=-1;
                for(int a=0;a<25;a++)for(int b=a+1;b<25;b++) {
                    double delta=0;foreach(int i in affected[a*25+b])delta-=At(c,key,table,i);
                    int v=key[a];key[a]=key[b];key[b]=v;
                    foreach(int i in affected[a*25+b])delta+=At(c,key,table,i);
                    v=key[a];key[a]=key[b];key[b]=v;
                    if(delta>improvement+1e-8){improvement=delta;aa=a;bb=b;}
                }
                if(aa<0)break;
                int old=key[aa];key[aa]=key[bb];key[bb]=old;
            }
            result.Restarts.Add(new CoordinateRestart{Key=key,Score=Score(c,key,table),Cleanup=cleanup});
        }
        result.Status="COMPLETE";result.Seconds=watch.Elapsed.TotalSeconds;return result;
    }
}
