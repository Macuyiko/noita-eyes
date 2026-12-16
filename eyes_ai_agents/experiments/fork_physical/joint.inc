int observed[33],nr;bool posOK[83][83][83];
void initJoint(){ifstream inn("reveal");inn>>nr;for(int i=0;i<nr;i++)inn>>observed[i];if(!inn)abort();
 for(int c=0;c<N;c++){bool prev[N][N],next[N][N];for(int p=0;p<N;p++)for(int q=0;q<N;q++)prev[p][q]=true;
 for(int t=66;t>=0;t--){bool inserted=t==33;int w=t<33?L[0][t]:inserted?ins:t-34<nr?observed[t-34]:-1;int e=t<33?L[1][t]:inserted?-1:post[t-34];
 for(int i=0;i<N;i++)for(int j=0;j<N;j++){bool ok=false;for(int z=0;z<2&&!ok;z++){
 // Intersect the allowed heads on this tick, including simultaneous captures.
 int forced=w==c?i:e==c?j:-1;if(w==c&&e==c&&i!=j)continue;
 if(forced>=0){if((z?forced!=0:forced<1||forced>=37)||(w>=0&&w!=c&&forced==i)||(e>=0&&e!=c&&forced==j))continue;}
 else if(z&&((w>=0&&i==0)||(e>=0&&j==0)))continue;
 int ip=z?gi[i]:ai[i],jp=inserted?j:z?gi[j]:ai[j];ok=prev[ip][jp];}next[i][j]=ok;}
 for(int i=0;i<N;i++)for(int j=0;j<N;j++)prev[i][j]=next[i][j];}
 for(int i=0;i<N;i++)for(int j=0;j<N;j++)posOK[c][i][j]=prev[i][j];}}
