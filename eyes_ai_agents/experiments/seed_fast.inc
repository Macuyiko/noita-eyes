bool f0(int*p,int*q){mask H=1,U=0;if(!p[0])return false;
int r1=60;if(U>>r1&1){return false;}U|=bit(r1);
{int h=m(r1-24);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r1-24);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r60=63;if(U>>r60&1){return false;}U|=bit(r60);
{int h=m(p[m(r60-63)]-51);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
static const unsigned char valid[83][84]={{41,0,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,32,37,39,41,44,47,48,51,52,56,57,65,67,68,69,70,71,72,74},{45,2,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,31,34,36,39,41,44,47,48,51,52,56,57,59,62,65,67,68,69,70,71,72,73,75,78},{41,2,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,32,34,37,39,41,48,52,57,59,62,65,67,68,69,70,71,72,73,74,76},{0},{48,0,5,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,31,34,36,37,39,41,44,47,48,51,52,56,57,59,62,65,67,68,69,70,71,72,73,74,75,76,78},{1,65},{42,0,2,7,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,31,32,36,39,41,44,47,52,56,57,59,62,67,69,70,71,72,73,74,75,76,78},{40,7,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,31,32,34,37,39,44,47,48,51,57,59,62,65,67,68,70,71,72,73,74,75,76,78},{37,2,9,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,31,32,34,41,47,48,51,52,56,59,65,68,69,71,72,73,74,75,76,78},{42,0,5,9,10,14,15,16,17,18,19,20,21,22,23,24,25,26,27,31,32,34,36,39,41,44,47,48,52,56,57,59,62,65,67,69,70,72,73,74,75,76,78},{36,10,11,15,16,17,18,19,20,21,22,23,24,25,26,27,31,32,34,36,37,47,48,51,56,57,62,65,67,68,70,71,73,74,75,76,78},{40,0,2,5,7,11,12,16,17,18,19,20,21,22,23,24,25,26,27,31,32,34,36,37,41,44,48,51,52,57,59,62,67,68,69,71,72,74,75,76,78},{37,0,12,13,17,18,19,20,21,22,23,24,25,26,27,31,32,34,36,37,39,44,47,51,52,56,59,62,65,67,68,69,70,72,73,75,76,78},{37,0,2,7,9,13,14,18,19,20,21,22,23,24,25,26,27,31,32,34,36,37,39,48,51,52,56,57,59,65,68,69,70,71,73,74,76,78},{37,0,2,5,10,14,15,19,20,21,22,23,24,25,26,27,31,32,34,36,37,39,41,44,47,51,52,57,62,65,67,69,70,71,72,74,75,78},{37,0,2,9,11,15,16,20,21,22,23,24,25,26,27,31,32,34,36,37,39,41,47,48,52,56,59,62,65,67,68,70,71,72,73,75,76,78},{36,0,2,5,7,10,12,16,17,21,22,23,24,25,26,27,31,32,34,36,37,39,41,48,51,56,57,59,62,67,68,69,71,72,73,74,76},{35,0,2,5,11,13,17,18,22,23,24,25,26,27,31,32,34,36,37,39,41,44,47,52,56,57,65,67,68,69,70,72,73,74,75,78},{38,0,2,5,7,9,12,14,18,19,23,24,25,26,27,31,32,34,36,37,39,41,44,48,51,56,57,59,62,65,68,69,70,71,73,74,75,76,78},{36,0,2,5,7,10,13,15,19,20,24,25,26,27,31,32,34,36,37,39,41,44,51,52,56,57,59,62,65,67,69,70,71,72,74,75,76},{34,0,2,5,7,9,11,14,16,20,21,25,26,27,31,32,34,36,37,39,41,44,47,52,57,59,67,68,70,71,72,73,75,76,78},{36,2,5,7,9,10,12,15,17,21,22,26,27,31,32,34,36,37,39,41,44,47,48,51,56,59,62,65,67,68,69,71,72,73,74,76,78},{36,0,2,5,7,9,10,11,13,16,18,22,23,27,31,32,34,36,37,39,41,44,47,48,52,57,59,62,65,68,69,70,72,73,74,75,78},{33,0,5,7,9,10,11,12,14,17,19,23,24,31,32,34,36,37,39,41,44,47,48,56,62,67,69,70,71,73,74,75,76,78},{37,2,5,7,9,10,11,12,13,15,18,20,24,25,31,32,34,36,37,39,41,44,47,48,51,56,57,59,62,65,67,68,70,71,72,74,75,76},{38,0,2,5,7,9,10,11,12,13,14,16,19,21,25,26,31,32,34,36,37,39,41,44,47,48,51,52,57,62,65,68,69,71,72,73,75,76,78},{37,0,7,9,10,11,12,13,14,15,17,20,22,26,27,31,32,34,36,37,39,41,44,47,48,51,52,56,59,65,67,69,70,72,73,74,76,78},{39,0,2,5,7,9,10,11,12,13,14,15,16,18,21,23,27,32,34,36,37,39,41,44,47,48,51,52,57,59,62,65,67,68,70,71,73,74,75,78},{35,0,2,5,9,10,11,12,13,14,15,16,17,19,22,24,34,36,37,39,41,44,47,48,51,52,65,67,68,69,71,72,74,75,76,78},{36,2,7,9,10,11,12,13,14,15,16,17,18,20,23,25,34,36,37,39,41,44,47,48,51,52,56,59,62,67,68,69,70,72,73,75,76},{40,0,2,5,7,10,11,12,13,14,15,16,17,18,19,21,24,26,31,36,37,39,41,44,47,48,51,52,56,57,62,65,67,68,69,70,71,73,74,76,78},{37,0,5,9,11,12,13,14,15,16,17,18,19,20,22,25,27,31,32,36,37,39,41,44,47,48,51,52,56,57,68,69,70,71,72,74,75,78},{41,0,2,5,7,9,10,12,13,14,15,16,17,18,19,20,21,23,26,32,37,39,41,44,47,48,51,52,56,57,59,62,65,67,69,70,71,72,73,75,76,78},{37,0,2,5,7,10,11,13,14,15,16,17,18,19,20,21,22,24,27,34,39,41,44,47,48,51,52,56,57,59,65,68,70,71,72,73,74,76},{35,2,7,9,11,12,14,15,16,17,18,19,20,21,22,23,25,34,39,41,44,47,48,51,52,56,57,59,67,69,71,72,73,74,75,78},{41,0,2,5,7,9,10,12,13,15,16,17,18,19,20,21,22,23,24,26,31,36,41,44,47,48,51,52,56,57,59,62,65,67,68,70,72,73,74,75,76,78},{0},{39,0,2,5,7,9,10,11,12,14,15,17,18,19,20,21,22,23,24,25,26,31,37,44,47,48,51,52,56,57,59,62,67,69,70,72,74,75,76,78},{39,2,5,7,10,11,12,13,15,16,18,19,20,21,22,23,24,25,26,27,32,34,39,44,47,48,51,52,56,57,59,62,65,68,70,71,73,75,76,78},{36,0,2,7,9,11,12,13,14,16,17,19,20,21,22,23,24,25,26,27,39,44,47,48,51,52,56,57,59,62,65,69,71,72,74,76,78},{38,0,5,7,9,10,12,13,14,15,17,18,20,21,22,23,24,25,26,27,31,34,36,41,47,48,51,52,56,57,59,62,65,67,70,72,73,75,78},{37,2,5,9,10,11,13,14,15,16,18,19,21,22,23,24,25,26,27,32,37,41,47,48,51,52,56,57,59,62,65,67,68,71,73,74,76,78},{37,0,2,5,7,9,10,11,12,14,15,16,17,19,20,22,23,24,25,26,27,31,36,47,48,51,52,56,57,59,62,65,67,68,69,72,74,75},{39,0,7,10,11,12,13,15,16,17,18,20,21,23,24,25,26,27,31,32,34,37,39,44,48,51,52,56,57,59,62,65,67,68,69,70,73,75,76,78},{36,0,2,5,7,9,11,12,13,14,16,17,18,19,21,22,24,25,26,27,31,32,44,51,52,56,57,59,62,65,67,68,69,70,71,74,76},{39,0,2,5,9,10,12,13,14,15,17,18,19,20,22,23,25,26,27,31,32,34,36,39,41,51,52,56,57,59,62,65,67,68,69,70,71,72,75,78},{39,0,2,7,9,10,11,13,14,15,16,18,19,20,21,23,24,26,27,31,32,34,37,47,51,52,56,57,59,62,65,67,68,69,70,71,72,73,76,78},{38,2,5,7,10,11,12,14,15,16,17,19,20,21,22,24,25,27,31,32,34,36,41,47,48,52,56,57,59,62,65,67,68,69,70,71,72,73,74},{40,0,2,5,9,11,12,13,15,16,17,18,20,21,22,23,25,26,31,32,34,36,37,39,44,48,56,57,59,62,65,67,68,69,70,71,72,73,74,75,78},{37,5,7,9,10,12,13,14,16,17,18,19,21,22,23,24,26,27,31,32,34,36,37,56,57,59,62,65,67,68,69,70,71,72,73,74,75,76},{42,0,2,5,7,10,11,13,14,15,17,18,19,20,22,23,24,25,27,31,32,34,36,37,39,41,44,51,56,57,59,62,65,67,68,69,70,71,72,73,74,75,76},{0},{0},{41,0,2,5,7,9,10,11,13,14,16,17,18,20,21,22,23,25,26,27,31,34,36,37,39,41,44,47,59,62,65,67,68,69,70,71,72,73,74,75,76,78},{37,9,10,11,12,14,15,17,18,19,21,22,23,24,26,27,31,32,34,36,37,39,41,48,59,62,65,67,68,69,70,71,72,73,74,75,76,78},{39,2,5,7,9,10,11,12,13,15,16,18,19,20,22,23,24,25,27,32,36,37,39,41,44,51,56,62,65,67,68,69,70,71,72,73,74,75,76,78},{40,0,5,10,11,12,13,14,16,17,19,20,21,23,24,25,26,31,34,36,37,39,41,44,47,52,56,57,62,65,67,68,69,70,71,72,73,74,75,76,78},{40,0,7,9,11,12,13,14,15,17,18,20,21,22,24,25,26,27,31,32,34,37,39,41,44,48,51,57,62,65,67,68,69,70,71,72,73,74,75,76,78},{39,0,2,5,7,10,12,13,14,15,16,18,19,21,22,23,25,26,27,31,32,36,39,41,44,47,52,59,65,67,68,69,70,71,72,73,74,75,76,78},{39,0,2,9,11,13,14,15,16,17,19,20,22,23,24,26,27,31,32,34,36,37,39,41,44,47,48,59,65,67,68,69,70,71,72,73,74,75,76,78},{38,0,2,7,9,10,12,14,15,16,17,18,20,21,23,24,25,27,32,34,37,41,44,47,48,51,56,65,67,68,69,70,71,72,73,74,75,76,78},{38,0,2,5,10,11,13,15,16,17,18,19,21,22,24,25,26,31,34,36,39,41,44,47,48,52,57,62,67,68,69,70,71,72,73,74,75,76,78},{40,0,2,5,9,11,12,14,16,17,18,19,20,22,23,25,26,27,31,32,34,36,37,39,44,47,48,51,56,62,67,68,69,70,71,72,73,74,75,76,78},{39,0,2,5,7,10,12,13,15,17,18,19,20,21,23,24,26,27,31,32,36,37,41,44,47,48,51,52,57,59,68,69,70,71,72,73,74,75,76,78},{38,0,2,5,7,11,13,14,16,18,19,20,21,22,24,25,27,31,32,34,36,37,39,41,44,47,48,51,52,65,69,70,71,72,73,74,75,76,78},{35,0,2,5,7,9,12,14,15,17,19,20,21,22,23,25,26,32,34,37,39,47,48,51,52,56,59,65,70,71,72,73,74,75,76,78},{37,0,2,5,7,9,10,13,15,16,18,20,21,22,23,24,26,27,31,34,36,39,41,44,47,48,51,52,57,62,67,71,72,73,74,75,76,78},{38,0,2,5,7,9,10,11,14,16,17,19,21,22,23,24,25,27,31,32,34,36,37,39,41,44,47,48,51,52,56,67,68,72,73,74,75,76,78},{36,0,2,5,7,9,10,11,12,15,17,18,20,22,23,24,25,26,31,32,36,37,41,48,51,52,56,57,59,62,68,69,73,74,75,76,78},{37,0,2,5,7,9,10,11,12,13,16,18,19,21,23,24,25,26,27,32,34,36,37,39,41,44,47,51,52,56,57,65,69,70,74,75,76,78},{35,0,2,5,7,9,10,11,12,13,14,17,19,20,22,24,25,26,27,31,34,37,39,44,47,48,51,52,56,57,59,70,71,75,76,78},{38,0,2,5,7,9,10,11,12,13,14,15,18,20,21,23,25,26,27,31,32,34,36,39,41,44,48,51,52,56,57,59,62,65,67,71,72,76,78},{33,0,2,5,7,9,10,11,12,13,14,15,16,19,21,22,24,26,27,32,36,37,39,41,44,47,52,56,57,59,68,72,73,78},{35,0,2,5,7,9,10,11,12,13,14,15,16,17,20,22,23,25,27,31,34,36,37,41,47,48,51,56,57,59,62,67,69,73,74,78},{38,0,2,5,7,9,10,11,12,13,14,15,16,17,18,21,23,24,26,31,32,34,37,39,41,44,47,48,51,52,56,57,59,62,65,68,70,74,75},{35,0,2,5,7,9,10,11,12,13,14,15,16,17,18,19,22,24,25,27,31,32,36,39,44,47,48,52,56,57,59,62,69,71,75,76},{38,0,2,5,7,9,10,11,12,13,14,15,16,17,18,19,20,23,25,26,31,32,34,36,37,39,41,44,48,51,56,57,59,62,65,67,70,72,76},{37,0,2,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,24,26,27,31,32,34,37,41,44,47,51,52,57,59,62,65,68,71,73,78},{38,0,2,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,25,27,32,34,36,39,41,47,48,51,52,56,59,62,65,67,69,72,74,78},{39,2,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,26,31,34,36,37,39,44,47,48,51,52,56,57,59,62,65,67,68,70,73,75},{38,2,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,27,32,34,36,37,41,44,47,48,52,57,62,65,67,68,69,71,74,76},{37,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,31,36,37,39,41,44,48,51,56,59,62,65,67,68,69,70,72,75},{43,0,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,31,32,34,36,37,39,47,51,52,56,57,59,62,65,67,68,69,70,71,73,76,78}};
mask H0=H,U0=U;auto v=valid[p[0]];for(int u=1;u<=v[0];u++){int z=v[u];H=H0;U=U0;
int w=m(z-55),e=m(z+5-63);
for(int i=0;i<3;i++){w=m(p[w]-29);e=q[m(e+39)];}
if(m(w-5-3)!=e)continue;
int r48=z;if(U>>r48&1){continue;}U|=bit(r48);
{int h=m(r48-3);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r48-42);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r48-45);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r48-3);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r48-29);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r64=m(m(r48-45)+50);if(U>>r64&1){continue;}U|=bit(r64);
{int h=m(r64-54);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r64-59);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r64-60)]-7);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r64-33);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r64-47);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r64-50);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r64-63)]-38);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r64!=m(m(r48-42)+47)){continue;}
if(r64!=m(m(r48-45)+50)){continue;}
if(r64!=m(m(r48-42)+47)){continue;}
int r62=m(q[m(m(r64-54)+23)]+60);if(U>>r62&1){continue;}U|=bit(r62);
{int h=m(r62-4);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r62-13);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r62-60)]-23);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r62-60)]-28);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r62-60)]-38);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r62-4);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r62-13);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r62!=m(q[m(m(r64-59)+28)]+60)){continue;}
if(r62!=m(q[m(m(r64-54)+23)]+60)){continue;}
int r26=m(q[m(m(r64-54)+30)]+63);if(U>>r26&1){continue;}U|=bit(r26);
{int h=m(r26-34);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r26-51);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r26-60);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r26-63)]-30);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r26-63)]-48);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r42=m(q[m(m(r26-51)+27)]+63);if(U>>r42&1){continue;}U|=bit(r42);
{int h=m(r42-10);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r42-43);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r42-10);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r42-63)]-10);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r42-63)]-27);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r42!=m(q[m(m(r26-34)+10)]+63)){continue;}
int r29=m(m(r42-43)+48);if(U>>r29&1){continue;}U|=bit(r29);
{int h=m(r29-7);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r29-21);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r29-25);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r29-7);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r29-21);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r29-48);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r21=m(m(p[m(r64-60)]-7)+38);if(U>>r21&1){continue;}U|=bit(r21);
{int h=m(r21-30);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r21-38);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r21-60)]-15);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r21-63)]-5);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r13=m(m(p[m(r21-60)]-15)+46);if(U>>r13&1){continue;}U|=bit(r13);
{int h=m(r13-5);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r13-22);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r13-46);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r13-60)]-13);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r13-60)]-17);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r13-5);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r13-22);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r13-46);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r13-55);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r44=m(m(r13-55)+50);if(U>>r44&1){continue;}U|=bit(r44);
{int h=m(r44-41);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r44-50);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r44-60)]-34);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r44-63)]-41);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r13!=m(m(r44-41)+46)){continue;}
if(r13!=m(m(r44-50)+55)){continue;}
if(r13!=m(m(r44-41)+46)){continue;}
int r19=m(m(p[m(r13-60)]-17)+48);if(U>>r19&1){continue;}U|=bit(r19);
{int h=m(r19-31);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r19-44);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r19-48);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r19-41);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r13!=m(q[m(m(r19-44)+13)]+60)){continue;}
if(r13!=m(q[m(m(r19-48)+17)]+60)){continue;}
if(r13!=m(q[m(m(r19-44)+13)]+60)){continue;}
int r49=m(m(r19-48)+53);if(U>>r49&1){continue;}U|=bit(r49);
{int h=m(r49-23);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r49-49);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r49-23);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r49-36);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r49-49);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r49-53);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r49!=m(m(r19-44)+49)){continue;}
if(r49!=m(m(r19-48)+53)){continue;}
if(r49!=m(m(r19-44)+49)){continue;}
if(r49!=m(m(r19-31)+36)){continue;}
int r72=m(q[m(m(r44-50)+26)]+63);if(U>>r72&1){continue;}U|=bit(r72);
{int h=m(r72-58);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r72-60)]-32);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r72-63)]-17);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r72-63)]-26);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r72!=m(q[m(m(r44-41)+17)]+63)){continue;}
if(r72!=m(q[m(m(r13-55)+26)]+63)){continue;}
if(r72!=m(q[m(m(r13-46)+17)]+63)){continue;}
int r57=m(q[m(m(r48-45)+21)]+63);if(U>>r57&1){continue;}U|=bit(r57);
{int h=m(p[m(r57-60)]-21);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r57-34);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r57-63)]-18);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r57-63)]-21);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r57!=m(q[m(m(r48-42)+18)]+63)){continue;}
if(r57!=m(q[m(m(r64-50)+21)]+63)){continue;}
if(r57!=m(q[m(m(r64-47)+18)]+63)){continue;}
int r24=m(m(r64-54)+59);if(U>>r24&1){continue;}U|=bit(r24);
{int h=m(r24-8);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r24-8);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r24-59);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r16=m(m(r26-51)+56);if(U>>r16&1){continue;}U|=bit(r16);
{int h=m(r16-39);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r16-56);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r16-63)]-40);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r42!=m(q[m(m(r16-56)+27)]+63)){continue;}
if(r42!=m(q[m(m(r16-39)+10)]+63)){continue;}
if(r16!=m(m(r26-34)+39)){continue;}
if(r16!=m(m(r26-51)+56)){continue;}
if(r16!=m(m(r26-34)+39)){continue;}
int r20=m(m(r19-41)+36);if(U>>r20&1){continue;}U|=bit(r20);
{int h=m(r20-36);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r20-63)]-19);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r20-63)]-44);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r20!=m(q[m(m(r42-43)+19)]+63)){continue;}
int r9=m(q[m(m(r49-49)+18)]+60);if(U>>r9&1){continue;}U|=bit(r9);
{int h=m(p[m(r9-60)]-18);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r9-60)]-39);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r9-28);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r23=m(q[m(m(r19-48)+24)]+63);if(U>>r23&1){continue;}U|=bit(r23);
{int h=m(p[m(r23-60)]-2);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r23-63)]-20);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r23-63)]-24);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r23!=m(q[m(m(r19-44)+20)]+63)){continue;}
if(r23!=m(q[m(m(p[m(r13-60)]-17)+24)]+63)){continue;}
if(r23!=m(q[m(m(p[m(r13-60)]-13)+20)]+63)){continue;}
if(r23!=m(q[m(m(r49-53)+24)]+63)){continue;}
if(r23!=m(q[m(m(r49-49)+20)]+63)){continue;}
int r25=m(m(p[m(r23-60)]-2)+33);if(U>>r25&1){continue;}U|=bit(r25);
{int h=m(r25-33);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r25-60)]-6);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r25-63)]-37);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r25-63)]-46);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r77=m(q[m(m(r25-33)+9)]+63);if(U>>r77&1){continue;}U|=bit(r77);
{int h=m(r77-53);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r77-61);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r77-63)]-9);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r77-63)]-36);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r34=m(q[m(m(r77-53)+22)]+60);if(U>>r34&1){continue;}U|=bit(r34);
{int h=m(p[m(r34-60)]-22);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r34-60)]-40);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r34-63)]-2);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r34-63)]-53);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r45=m(m(r77-53)+58);if(U>>r45&1){continue;}U|=bit(r45);
{int h=m(r45-58);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r45-63)]-35);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r45-63)]-49);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r14=m(m(p[m(r25-60)]-6)+37);if(U>>r14&1){continue;}U|=bit(r14);
{int h=m(r14-15);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r14-37);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r14-15);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r47=m(m(r14-37)+42);if(U>>r47&1){continue;}U|=bit(r47);
{int h=m(r47-40);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r47-47);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r47-42);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r6=m(m(r47-47)+52);if(U>>r6&1){continue;}U|=bit(r6);
{int h=m(p[m(r6-60)]-4);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r6-45);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r6-52);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r6!=m(m(r47-40)+45)){continue;}
if(r6!=m(m(r47-47)+52)){continue;}
if(r6!=m(m(r47-40)+45)){continue;}
int r54=m(m(p[m(r6-60)]-4)+35);if(U>>r54&1){continue;}U|=bit(r54);
{int h=m(r54-35);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r54-63)]-3);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r54-63)]-34);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r54-63)]-42);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r68=m(q[m(m(r47-47)+16)]+60);if(U>>r68&1){continue;}U|=bit(r68);
{int h=m(p[m(r68-60)]-9);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r68-60)]-16);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r68-60)]-37);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r68!=m(q[m(m(r47-40)+9)]+60)){continue;}
if(r68!=m(q[m(m(r47-47)+16)]+60)){continue;}
if(r68!=m(q[m(m(r47-40)+9)]+60)){continue;}
int r30=m(q[m(m(r20-36)+12)]+63);if(U>>r30&1){continue;}U|=bit(r30);
{int h=m(r30-27);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r30-60)]-0);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r30-63)]-12);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r52=m(m(r64-33)+27);if(U>>r52&1){continue;}U|=bit(r52);
{int h=m(r52-28);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r52-27);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r43=m(m(r26-60)+55);if(U>>r43&1){continue;}U|=bit(r43);
{int h=m(r43-55);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r43-60)]-36);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r78=m(q[m(m(r43-55)+31)]+63);if(U>>r78&1){continue;}U|=bit(r78);
{int h=m(r78-19);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r78-19);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r78-37);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r78-63)]-31);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r63=m(m(r13-46)+51);if(U>>r63&1){continue;}U|=bit(r63);
{int h=m(r63-51);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r63-63)]-45);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r40=m(m(r21-38)+43);if(U>>r40&1){continue;}U|=bit(r40);
{int h=m(r40-35);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r40-43);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r40!=m(m(r21-38)+43)){continue;}
if(r40!=m(m(r21-30)+35)){continue;}
int r3=m(m(r25-33)+38);if(U>>r3&1){continue;}U|=bit(r3);
{int h=m(r3-38);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r3-63)]-29);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r3!=m(q[m(m(r77-53)+29)]+63)){continue;}
int r0=m(m(r78-37)+32);if(U>>r0&1){continue;}U|=bit(r0);
{int h=m(r0-32);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r0-63)]-14);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r0!=m(q[m(m(r21-38)+14)]+63)){continue;}
int r66=m(q[m(m(r0-32)+8)]+63);if(U>>r66&1){continue;}U|=bit(r66);
{int h=m(r66-1);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r66-12);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r66-1);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r66-12);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r66-30);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r66-63)]-8);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r67=m(q[m(m(r26-51)+20)]+60);if(U>>r67&1){continue;}U|=bit(r67);
{int h=m(p[m(r67-60)]-3);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r67-60)]-20);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r42!=m(q[m(m(p[m(r67-60)]-20)+27)]+63)){continue;}
if(r42!=m(q[m(m(p[m(r67-60)]-3)+10)]+63)){continue;}
if(r67!=m(q[m(m(r26-34)+3)]+60)){continue;}
if(r67!=m(q[m(m(r26-51)+20)]+60)){continue;}
if(r67!=m(q[m(m(r26-34)+3)]+60)){continue;}
int r46=m(q[m(m(r44-50)+19)]+60);if(U>>r46&1){continue;}U|=bit(r46);
{int h=m(p[m(r46-60)]-10);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r46-60)]-19);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r72!=m(q[m(m(p[m(r46-60)]-19)+26)]+63)){continue;}
if(r72!=m(q[m(m(p[m(r46-60)]-10)+17)]+63)){continue;}
if(r46!=m(q[m(m(r44-41)+10)]+60)){continue;}
if(r46!=m(q[m(m(r44-50)+19)]+60)){continue;}
if(r46!=m(q[m(m(r44-41)+10)]+60)){continue;}
int r18=m(q[m(m(r49-49)+25)]+63);if(U>>r18&1){continue;}U|=bit(r18);
{int h=m(p[m(r18-60)]-41);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r18-63)]-25);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r41=m(q[m(m(r47-47)+23)]+63);if(U>>r41&1){continue;}U|=bit(r41);
{int h=m(p[m(r41-63)]-16);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r41-63)]-23);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r41!=m(q[m(m(r47-40)+16)]+63)){continue;}
if(r41!=m(q[m(m(p[m(r68-60)]-16)+23)]+63)){continue;}
if(r41!=m(q[m(m(p[m(r68-60)]-9)+16)]+63)){continue;}
if(r41!=m(q[m(m(r6-52)+23)]+63)){continue;}
if(r41!=m(q[m(m(r6-45)+16)]+63)){continue;}
int r65=m(q[m(m(r13-46)+22)]+63);if(U>>r65&1){continue;}U|=bit(r65);
{int h=m(p[m(r65-60)]-31);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r65-63)]-22);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r17=m(q[m(m(r48-45)+14)]+60);if(U>>r17&1){continue;}U|=bit(r17);
{int h=m(p[m(r17-60)]-11);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r17-60)]-14);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r57!=m(q[m(m(p[m(r17-60)]-14)+21)]+63)){continue;}
if(r57!=m(q[m(m(p[m(r17-60)]-11)+18)]+63)){continue;}
if(r17!=m(q[m(m(r48-42)+11)]+60)){continue;}
if(r17!=m(q[m(m(r48-45)+14)]+60)){continue;}
if(r17!=m(q[m(m(r48-42)+11)]+60)){continue;}
int r36=m(q[m(m(r42-43)+12)]+60);if(U>>r36&1){continue;}U|=bit(r36);
{int h=m(p[m(r36-60)]-12);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r36-0);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r22=m(q[m(m(r14-37)+13)]+63);if(U>>r22&1){continue;}U|=bit(r22);
{int h=m(r22-32);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r22-63)]-13);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r37=m(q[m(m(r54-35)+11)]+63);if(U>>r37&1){continue;}U|=bit(r37);
{int h=m(p[m(r37-60)]-33);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r37-63)]-11);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r73=m(q[m(m(r0-32)+1)]+60);if(U>>r73&1){continue;}U|=bit(r73);
{int h=m(p[m(r73-60)]-1);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r73-60)]-27);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r79=m(m(r77-61)+56);if(U>>r79&1){continue;}U|=bit(r79);
{int h=m(r79-56);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r15=m(q[m(m(r79-56)+25)]+60);if(U>>r15&1){continue;}U|=bit(r15);
{int h=m(r15-18);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r15-60)]-25);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r15-18);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r15-63)]-6);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r8=m(q[m(m(r79-56)+32)]+63);if(U>>r8&1){continue;}U|=bit(r8);
{int h=m(r8-17);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r8-17);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r8-63)]-32);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r59=m(m(p[m(r57-60)]-21)+52);if(U>>r59&1){continue;}U|=bit(r59);
{int h=m(r59-52);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r10=m(m(r59-52)+57);if(U>>r10&1){continue;}U|=bit(r10);
{int h=m(p[m(r10-60)]-26);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r10-60)]-35);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r10-57);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r10-62);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r5=m(q[m(m(r59-52)+28)]+63);if(U>>r5&1){continue;}U|=bit(r5);
{int h=m(r5-2);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r5-2);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r5-63)]-28);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r5-63)]-33);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r5!=m(q[m(m(r10-62)+33)]+63)){continue;}
if(r5!=m(q[m(m(r10-57)+28)]+63)){continue;}
int r31=m(m(r49-49)+54);if(U>>r31&1){continue;}U|=bit(r31);
{int h=m(r31-54);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r56=m(m(r54-35)+40);if(U>>r56&1){continue;}U|=bit(r56);
{int h=m(r56-40);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r82=m(q[m(m(r43-55)+24)]+60);if(U>>r82&1){continue;}U|=bit(r82);
{int h=m(p[m(r82-60)]-24);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r33=m(q[m(m(r20-36)+5)]+60);if(U>>r33&1){continue;}U|=bit(r33);
{int h=m(p[m(r33-60)]-5);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(pop(H)<=37)return true;
}
return false;}
bool f1(int*p,int*q){mask H=1,U=0;if(!p[0])return false;
int r1=60;if(U>>r1&1){return false;}U|=bit(r1);
{int h=m(r1-24);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r1-24);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r34=66;if(U>>r34&1){return false;}U|=bit(r34);
{int h=m(p[m(r34-60)]-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r34-60)]-40);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r34-66)]-50);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r77=m(m(p[m(r34-60)]-22)+53);if(U>>r77&1){return false;}U|=bit(r77);
{int h=m(r77-53);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r77-61);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r77-66)]-6);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r77-66)]-33);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r25=m(m(p[m(r77-66)]-6)+33);if(U>>r25&1){return false;}U|=bit(r25);
{int h=m(r25-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r25-60)]-6);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r25-66)]-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r25-66)]-43);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r45=m(m(r77-53)+58);if(U>>r45&1){return false;}U|=bit(r45);
{int h=m(r45-58);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r45-66)]-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r45-66)]-46);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r14=m(m(p[m(r25-60)]-6)+37);if(U>>r14&1){return false;}U|=bit(r14);
{int h=m(r14-15);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r14-37);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r14-15);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r47=m(m(r14-37)+42);if(U>>r47&1){return false;}U|=bit(r47);
{int h=m(r47-40);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r47-47);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r47-42);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r6=m(m(r47-47)+52);if(U>>r6&1){return false;}U|=bit(r6);
{int h=m(p[m(r6-60)]-4);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r6-45);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r6-52);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
if(r6!=m(m(r47-40)+45)){return false;}
if(r6!=m(m(r47-47)+52)){return false;}
if(r6!=m(m(r47-40)+45)){return false;}
int r54=m(m(p[m(r6-60)]-4)+35);if(U>>r54&1){return false;}U|=bit(r54);
{int h=m(r54-35);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r54-66)]-0);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r54-66)]-31);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r54-66)]-39);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r68=m(q[m(m(r47-47)+16)]+60);if(U>>r68&1){return false;}U|=bit(r68);
{int h=m(p[m(r68-60)]-9);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r68-60)]-16);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r68-60)]-37);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
if(r68!=m(q[m(m(r47-40)+9)]+60)){return false;}
if(r68!=m(q[m(m(r47-47)+16)]+60)){return false;}
if(r68!=m(q[m(m(r47-40)+9)]+60)){return false;}
int r23=m(q[m(m(r25-33)+2)]+60);if(U>>r23&1){return false;}U|=bit(r23);
{int h=m(p[m(r23-60)]-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r23-66)]-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r23-66)]-21);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r13=m(q[m(m(p[m(r23-66)]-21)+17)]+60);if(U>>r13&1){return false;}U|=bit(r13);
{int h=m(r13-5);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-46);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r13-60)]-13);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r13-60)]-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-5);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-46);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-55);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
if(r23!=m(q[m(m(p[m(r13-60)]-13)+17)]+66)){return false;}
int r49=m(m(p[m(r23-66)]-21)+53);if(U>>r49&1){return false;}U|=bit(r49);
{int h=m(r49-23);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-49);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-23);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-36);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-49);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-53);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
if(r23!=m(q[m(m(r49-49)+17)]+66)){return false;}
int r44=m(m(r13-55)+50);if(U>>r44&1){return false;}U|=bit(r44);
{int h=m(r44-41);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r44-50);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r44-60)]-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r44-66)]-38);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
if(r13!=m(m(r44-41)+46)){return false;}
if(r13!=m(m(r44-50)+55)){return false;}
if(r13!=m(m(r44-41)+46)){return false;}
int r19=m(m(p[m(r23-66)]-21)+48);if(U>>r19&1){return false;}U|=bit(r19);
{int h=m(r19-31);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r19-44);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r19-48);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r19-41);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
if(r13!=m(q[m(m(r19-48)+17)]+60)){return false;}
if(r13!=m(q[m(m(r19-44)+13)]+60)){return false;}
if(r13!=m(q[m(m(r19-48)+17)]+60)){return false;}
if(r13!=m(q[m(m(r19-44)+13)]+60)){return false;}
if(r49!=m(m(r19-48)+53)){return false;}
if(r49!=m(m(r19-44)+49)){return false;}
if(r49!=m(m(r19-48)+53)){return false;}
if(r49!=m(m(r19-44)+49)){return false;}
if(r49!=m(m(r19-31)+36)){return false;}
if(r23!=m(q[m(m(r19-44)+17)]+66)){return false;}
int r72=m(q[m(m(r44-50)+23)]+66);if(U>>r72&1){return false;}U|=bit(r72);
{int h=m(r72-58);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r72-60)]-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r72-66)]-14);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r72-66)]-23);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
if(r72!=m(q[m(m(r44-41)+14)]+66)){return false;}
if(r72!=m(q[m(m(r13-55)+23)]+66)){return false;}
if(r72!=m(q[m(m(r13-46)+14)]+66)){return false;}
int r21=m(q[m(m(r13-46)+15)]+60);if(U>>r21&1){return false;}U|=bit(r21);
{int h=m(r21-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r21-38);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r21-60)]-15);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r21-66)]-2);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r64=m(q[m(m(r21-38)+7)]+60);if(U>>r64&1){return false;}U|=bit(r64);
{int h=m(r64-54);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-59);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r64-60)]-7);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-47);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-50);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r64-66)]-35);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r48=m(m(r64-50)+45);if(U>>r48&1){return false;}U|=bit(r48);
{int h=m(r48-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-42);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-45);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-29);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r64!=m(m(r48-42)+47)){return false;}
if(r64!=m(m(r48-45)+50)){return false;}
if(r64!=m(m(r48-42)+47)){return false;}
int r62=m(q[m(m(r64-54)+23)]+60);if(U>>r62&1){return false;}U|=bit(r62);
{int h=m(r62-4);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r62-13);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r62-60)]-23);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r62-60)]-28);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r62-60)]-38);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r62-4);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r62-13);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r62!=m(q[m(m(r64-59)+28)]+60)){return false;}
if(r62!=m(q[m(m(r64-54)+23)]+60)){return false;}
int r26=m(q[m(m(r64-54)+27)]+66);if(U>>r26&1){return false;}U|=bit(r26);
{int h=m(r26-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r26-51);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r26-60);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r26-66)]-27);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r26-66)]-45);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r42=m(q[m(m(r26-51)+24)]+66);if(U>>r42&1){return false;}U|=bit(r42);
{int h=m(r42-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r42-43);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r42-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r42-66)]-7);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r42-66)]-24);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r42!=m(q[m(m(r26-34)+7)]+66)){return false;}
int r29=m(m(r42-43)+48);if(U>>r29&1){return false;}U|=bit(r29);
{int h=m(r29-7);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-25);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-7);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-48);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r57=m(q[m(m(r48-45)+18)]+66);if(U>>r57&1){return false;}U|=bit(r57);
{int h=m(p[m(r57-60)]-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r57-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r57-66)]-15);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r57-66)]-18);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r57!=m(q[m(m(r48-42)+15)]+66)){return false;}
if(r57!=m(q[m(m(r64-50)+18)]+66)){return false;}
if(r57!=m(q[m(m(r64-47)+15)]+66)){return false;}
int r24=m(m(r64-54)+59);if(U>>r24&1){return false;}U|=bit(r24);
{int h=m(r24-8);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r24-8);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r24-59);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r16=m(m(r26-51)+56);if(U>>r16&1){return false;}U|=bit(r16);
{int h=m(r16-39);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r16-56);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r16-66)]-37);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r42!=m(q[m(m(r16-56)+24)]+66)){return false;}
if(r42!=m(q[m(m(r16-39)+7)]+66)){return false;}
if(r16!=m(m(r26-34)+39)){return false;}
if(r16!=m(m(r26-51)+56)){return false;}
if(r16!=m(m(r26-34)+39)){return false;}
int r20=m(m(r19-41)+36);if(U>>r20&1){return false;}U|=bit(r20);
{int h=m(r20-36);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r20-66)]-16);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r20-66)]-41);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r20!=m(q[m(m(r42-43)+16)]+66)){return false;}
int r9=m(q[m(m(r49-49)+18)]+60);if(U>>r9&1){return false;}U|=bit(r9);
{int h=m(p[m(r9-60)]-18);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r9-60)]-39);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r9-28);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r30=m(q[m(m(r20-36)+9)]+66);if(U>>r30&1){return false;}U|=bit(r30);
{int h=m(r30-27);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r30-60)]-0);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r30-66)]-9);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r52=m(m(r64-33)+27);if(U>>r52&1){return false;}U|=bit(r52);
{int h=m(r52-28);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r52-27);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r43=m(m(r26-60)+55);if(U>>r43&1){return false;}U|=bit(r43);
{int h=m(r43-55);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r43-60)]-36);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r78=m(q[m(m(r43-55)+28)]+66);if(U>>r78&1){return false;}U|=bit(r78);
{int h=m(r78-19);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r78-19);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r78-37);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r78-66)]-28);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r63=m(m(r13-46)+51);if(U>>r63&1){return false;}U|=bit(r63);
{int h=m(r63-51);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r63-66)]-42);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r40=m(m(r21-38)+43);if(U>>r40&1){return false;}U|=bit(r40);
{int h=m(r40-35);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r40-43);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r40!=m(m(r21-38)+43)){return false;}
if(r40!=m(m(r21-30)+35)){return false;}
int r3=m(m(r25-33)+38);if(U>>r3&1){return false;}U|=bit(r3);
{int h=m(r3-38);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r3-66)]-26);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r3!=m(q[m(m(r77-53)+26)]+66)){return false;}
int r0=m(m(r78-37)+32);if(U>>r0&1){return false;}U|=bit(r0);
{int h=m(r0-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r0-66)]-11);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r0!=m(q[m(m(r21-38)+11)]+66)){return false;}
int r66=m(q[m(m(r0-32)+5)]+66);if(U>>r66&1){return false;}U|=bit(r66);
{int h=m(r66-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r66-66)]-5);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r67=m(q[m(m(r26-51)+20)]+60);if(U>>r67&1){return false;}U|=bit(r67);
{int h=m(p[m(r67-60)]-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r67-60)]-20);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r42!=m(q[m(m(p[m(r67-60)]-20)+24)]+66)){return false;}
if(r42!=m(q[m(m(p[m(r67-60)]-3)+7)]+66)){return false;}
if(r67!=m(q[m(m(r26-34)+3)]+60)){return false;}
if(r67!=m(q[m(m(r26-51)+20)]+60)){return false;}
if(r67!=m(q[m(m(r26-34)+3)]+60)){return false;}
int r46=m(q[m(m(r44-50)+19)]+60);if(U>>r46&1){return false;}U|=bit(r46);
{int h=m(p[m(r46-60)]-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r46-60)]-19);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r72!=m(q[m(m(p[m(r46-60)]-19)+23)]+66)){return false;}
if(r72!=m(q[m(m(p[m(r46-60)]-10)+14)]+66)){return false;}
if(r46!=m(q[m(m(r44-41)+10)]+60)){return false;}
if(r46!=m(q[m(m(r44-50)+19)]+60)){return false;}
if(r46!=m(q[m(m(r44-41)+10)]+60)){return false;}
int r18=m(q[m(m(r49-49)+22)]+66);if(U>>r18&1){return false;}U|=bit(r18);
{int h=m(p[m(r18-60)]-41);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r18-66)]-22);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r41=m(q[m(m(r47-47)+20)]+66);if(U>>r41&1){return false;}U|=bit(r41);
{int h=m(p[m(r41-66)]-13);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r41-66)]-20);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r41!=m(q[m(m(r47-40)+13)]+66)){return false;}
if(r41!=m(q[m(m(p[m(r68-60)]-16)+20)]+66)){return false;}
if(r41!=m(q[m(m(p[m(r68-60)]-9)+13)]+66)){return false;}
if(r41!=m(q[m(m(r6-52)+20)]+66)){return false;}
if(r41!=m(q[m(m(r6-45)+13)]+66)){return false;}
int r65=m(q[m(m(r13-46)+19)]+66);if(U>>r65&1){return false;}U|=bit(r65);
{int h=m(p[m(r65-60)]-31);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r65-66)]-19);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r17=m(q[m(m(r48-45)+14)]+60);if(U>>r17&1){return false;}U|=bit(r17);
{int h=m(p[m(r17-60)]-11);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r17-60)]-14);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r57!=m(q[m(m(p[m(r17-60)]-14)+18)]+66)){return false;}
if(r57!=m(q[m(m(p[m(r17-60)]-11)+15)]+66)){return false;}
if(r17!=m(q[m(m(r48-42)+11)]+60)){return false;}
if(r17!=m(q[m(m(r48-45)+14)]+60)){return false;}
if(r17!=m(q[m(m(r48-42)+11)]+60)){return false;}
int r36=m(q[m(m(r42-43)+12)]+60);if(U>>r36&1){return false;}U|=bit(r36);
{int h=m(p[m(r36-60)]-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r36-0);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r22=m(q[m(m(r14-37)+10)]+66);if(U>>r22&1){return false;}U|=bit(r22);
{int h=m(r22-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r22-66)]-10);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r37=m(q[m(m(r54-35)+8)]+66);if(U>>r37&1){return false;}U|=bit(r37);
{int h=m(p[m(r37-60)]-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r37-66)]-8);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r73=m(q[m(m(r0-32)+1)]+60);if(U>>r73&1){return false;}U|=bit(r73);
{int h=m(p[m(r73-60)]-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r73-60)]-27);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r79=m(m(r77-61)+56);if(U>>r79&1){return false;}U|=bit(r79);
{int h=m(r79-56);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r15=m(q[m(m(r79-56)+25)]+60);if(U>>r15&1){return false;}U|=bit(r15);
{int h=m(r15-18);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r15-60)]-25);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r15-18);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r15-66)]-3);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r8=m(q[m(m(r79-56)+29)]+66);if(U>>r8&1){return false;}U|=bit(r8);
{int h=m(r8-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r8-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r8-66)]-29);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r59=m(m(p[m(r57-60)]-21)+52);if(U>>r59&1){return false;}U|=bit(r59);
{int h=m(r59-52);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r10=m(m(r59-52)+57);if(U>>r10&1){return false;}U|=bit(r10);
{int h=m(p[m(r10-60)]-26);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r10-60)]-35);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r10-57);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r10-62);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r5=m(q[m(m(r59-52)+25)]+66);if(U>>r5&1){return false;}U|=bit(r5);
{int h=m(r5-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r5-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r5-66)]-25);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r5-66)]-30);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r5!=m(q[m(m(r10-62)+30)]+66)){return false;}
if(r5!=m(q[m(m(r10-57)+25)]+66)){return false;}
int r31=m(m(r49-49)+54);if(U>>r31&1){return false;}U|=bit(r31);
{int h=m(r31-54);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r56=m(m(r54-35)+40);if(U>>r56&1){return false;}U|=bit(r56);
{int h=m(r56-40);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r82=m(q[m(m(r43-55)+24)]+60);if(U>>r82&1){return false;}U|=bit(r82);
{int h=m(p[m(r82-60)]-24);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r33=m(q[m(m(r20-36)+5)]+60);if(U>>r33&1){return false;}U|=bit(r33);
{int h=m(p[m(r33-60)]-5);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(pop(H)<=37)return true;
return false;}
bool f2(int*p,int*q){mask H=1,U=0;if(!p[0])return false;
int r1=60;if(U>>r1&1){return false;}U|=bit(r1);
{int h=m(r1-24);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r1-24);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r54=67;if(U>>r54&1){return false;}U|=bit(r54);
{int h=m(r54-35);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r54-67)]-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r54-67)]-38);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r6=m(q[m(m(r54-35)+4)]+60);if(U>>r6&1){return false;}U|=bit(r6);
{int h=m(p[m(r6-60)]-4);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r6-45);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r6-52);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r47=m(m(r6-52)+47);if(U>>r47&1){return false;}U|=bit(r47);
{int h=m(r47-40);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r47-47);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r47-42);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
if(r6!=m(m(r47-40)+45)){return false;}
if(r6!=m(m(r47-47)+52)){return false;}
if(r6!=m(m(r47-40)+45)){return false;}
int r14=m(m(r47-42)+37);if(U>>r14&1){return false;}U|=bit(r14);
{int h=m(r14-15);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r14-37);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r14-15);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r25=m(q[m(m(r14-37)+6)]+60);if(U>>r25&1){return false;}U|=bit(r25);
{int h=m(r25-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r25-60)]-6);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r25-67)]-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r25-67)]-42);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r77=m(q[m(m(r25-33)+5)]+67);if(U>>r77&1){return false;}U|=bit(r77);
{int h=m(r77-53);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r77-61);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r77-67)]-5);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r77-67)]-32);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r34=m(q[m(m(r77-53)+22)]+60);if(U>>r34&1){return false;}U|=bit(r34);
{int h=m(p[m(r34-60)]-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r34-60)]-40);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r34-66);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r34-67)]-49);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r45=m(m(r77-53)+58);if(U>>r45&1){return false;}U|=bit(r45);
{int h=m(r45-58);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r45-67)]-31);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r45-67)]-45);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r68=m(q[m(m(r47-47)+16)]+60);if(U>>r68&1){return false;}U|=bit(r68);
{int h=m(p[m(r68-60)]-9);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r68-60)]-16);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r68-60)]-37);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
if(r68!=m(q[m(m(r47-40)+9)]+60)){return false;}
if(r68!=m(q[m(m(r47-47)+16)]+60)){return false;}
if(r68!=m(q[m(m(r47-40)+9)]+60)){return false;}
int r23=m(q[m(m(r25-33)+2)]+60);if(U>>r23&1){return false;}U|=bit(r23);
{int h=m(p[m(r23-60)]-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r23-67)]-16);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r23-67)]-20);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r13=m(q[m(m(p[m(r23-67)]-20)+17)]+60);if(U>>r13&1){return false;}U|=bit(r13);
{int h=m(r13-5);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-46);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r13-60)]-13);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r13-60)]-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-5);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-46);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-55);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
if(r23!=m(q[m(m(p[m(r13-60)]-13)+16)]+67)){return false;}
int r49=m(m(p[m(r23-67)]-20)+53);if(U>>r49&1){return false;}U|=bit(r49);
{int h=m(r49-23);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-49);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-23);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-36);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-49);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-53);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
if(r23!=m(q[m(m(r49-49)+16)]+67)){return false;}
int r44=m(m(r13-55)+50);if(U>>r44&1){return false;}U|=bit(r44);
{int h=m(r44-41);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r44-50);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r44-60)]-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r44-67)]-37);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
if(r13!=m(m(r44-41)+46)){return false;}
if(r13!=m(m(r44-50)+55)){return false;}
if(r13!=m(m(r44-41)+46)){return false;}
int r19=m(m(p[m(r23-67)]-20)+48);if(U>>r19&1){return false;}U|=bit(r19);
{int h=m(r19-31);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r19-44);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r19-48);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r19-41);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
if(r13!=m(q[m(m(r19-48)+17)]+60)){return false;}
if(r13!=m(q[m(m(r19-44)+13)]+60)){return false;}
if(r13!=m(q[m(m(r19-48)+17)]+60)){return false;}
if(r13!=m(q[m(m(r19-44)+13)]+60)){return false;}
if(r49!=m(m(r19-48)+53)){return false;}
if(r49!=m(m(r19-44)+49)){return false;}
if(r49!=m(m(r19-48)+53)){return false;}
if(r49!=m(m(r19-44)+49)){return false;}
if(r49!=m(m(r19-31)+36)){return false;}
if(r23!=m(q[m(m(r19-44)+16)]+67)){return false;}
int r72=m(q[m(m(r44-50)+22)]+67);if(U>>r72&1){return false;}U|=bit(r72);
{int h=m(r72-58);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r72-60)]-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r72-67)]-13);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r72-67)]-22);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
if(r72!=m(q[m(m(r44-41)+13)]+67)){return false;}
if(r72!=m(q[m(m(r13-55)+22)]+67)){return false;}
if(r72!=m(q[m(m(r13-46)+13)]+67)){return false;}
int r21=m(q[m(m(r13-46)+15)]+60);if(U>>r21&1){return false;}U|=bit(r21);
{int h=m(r21-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r21-38);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r21-60)]-15);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r21-67)]-1);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r64=m(q[m(m(r21-38)+7)]+60);if(U>>r64&1){return false;}U|=bit(r64);
{int h=m(r64-54);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-59);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r64-60)]-7);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-47);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-50);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r64-67)]-34);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r48=m(m(r64-50)+45);if(U>>r48&1){return false;}U|=bit(r48);
{int h=m(r48-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-42);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-45);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-29);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r64!=m(m(r48-42)+47)){return false;}
if(r64!=m(m(r48-45)+50)){return false;}
if(r64!=m(m(r48-42)+47)){return false;}
int r62=m(q[m(m(r64-54)+23)]+60);if(U>>r62&1){return false;}U|=bit(r62);
{int h=m(r62-4);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r62-13);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r62-60)]-23);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r62-60)]-28);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r62-60)]-38);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r62-4);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r62-13);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r62!=m(q[m(m(r64-59)+28)]+60)){return false;}
if(r62!=m(q[m(m(r64-54)+23)]+60)){return false;}
int r26=m(q[m(m(r64-54)+26)]+67);if(U>>r26&1){return false;}U|=bit(r26);
{int h=m(r26-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r26-51);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r26-60);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r26-67)]-26);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r26-67)]-44);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r42=m(q[m(m(r26-51)+23)]+67);if(U>>r42&1){return false;}U|=bit(r42);
{int h=m(r42-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r42-43);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r42-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r42-67)]-6);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r42-67)]-23);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r42!=m(q[m(m(r26-34)+6)]+67)){return false;}
int r29=m(m(r42-43)+48);if(U>>r29&1){return false;}U|=bit(r29);
{int h=m(r29-7);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-25);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-7);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-48);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r57=m(q[m(m(r48-45)+17)]+67);if(U>>r57&1){return false;}U|=bit(r57);
{int h=m(p[m(r57-60)]-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r57-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r57-67)]-14);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r57-67)]-17);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r57!=m(q[m(m(r48-42)+14)]+67)){return false;}
if(r57!=m(q[m(m(r64-50)+17)]+67)){return false;}
if(r57!=m(q[m(m(r64-47)+14)]+67)){return false;}
int r24=m(m(r64-54)+59);if(U>>r24&1){return false;}U|=bit(r24);
{int h=m(r24-8);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r24-8);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r24-59);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r16=m(m(r26-51)+56);if(U>>r16&1){return false;}U|=bit(r16);
{int h=m(r16-39);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r16-56);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r16-67)]-36);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r42!=m(q[m(m(r16-56)+23)]+67)){return false;}
if(r42!=m(q[m(m(r16-39)+6)]+67)){return false;}
if(r16!=m(m(r26-34)+39)){return false;}
if(r16!=m(m(r26-51)+56)){return false;}
if(r16!=m(m(r26-34)+39)){return false;}
int r20=m(m(r19-41)+36);if(U>>r20&1){return false;}U|=bit(r20);
{int h=m(r20-36);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r20-67)]-15);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r20-67)]-40);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r20!=m(q[m(m(r42-43)+15)]+67)){return false;}
int r9=m(q[m(m(r49-49)+18)]+60);if(U>>r9&1){return false;}U|=bit(r9);
{int h=m(p[m(r9-60)]-18);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r9-60)]-39);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r9-28);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r30=m(q[m(m(r20-36)+8)]+67);if(U>>r30&1){return false;}U|=bit(r30);
{int h=m(r30-27);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r30-60)]-0);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r30-67)]-8);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r52=m(m(r64-33)+27);if(U>>r52&1){return false;}U|=bit(r52);
{int h=m(r52-28);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r52-27);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r43=m(m(r26-60)+55);if(U>>r43&1){return false;}U|=bit(r43);
{int h=m(r43-55);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r43-60)]-36);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r78=m(q[m(m(r43-55)+27)]+67);if(U>>r78&1){return false;}U|=bit(r78);
{int h=m(r78-19);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r78-19);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r78-37);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r78-67)]-27);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r63=m(m(r13-46)+51);if(U>>r63&1){return false;}U|=bit(r63);
{int h=m(r63-51);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r63-67)]-41);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r40=m(m(r21-38)+43);if(U>>r40&1){return false;}U|=bit(r40);
{int h=m(r40-35);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r40-43);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r40!=m(m(r21-38)+43)){return false;}
if(r40!=m(m(r21-30)+35)){return false;}
int r3=m(m(r25-33)+38);if(U>>r3&1){return false;}U|=bit(r3);
{int h=m(r3-38);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r3-67)]-25);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r3!=m(q[m(m(r77-53)+25)]+67)){return false;}
int r0=m(m(r78-37)+32);if(U>>r0&1){return false;}U|=bit(r0);
{int h=m(r0-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r0-67)]-10);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r0!=m(q[m(m(r21-38)+10)]+67)){return false;}
int r66=m(q[m(m(r0-32)+4)]+67);if(U>>r66&1){return false;}U|=bit(r66);
{int h=m(r66-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r66-67)]-4);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r67=m(q[m(m(r26-51)+20)]+60);if(U>>r67&1){return false;}U|=bit(r67);
{int h=m(p[m(r67-60)]-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r67-60)]-20);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r42!=m(q[m(m(p[m(r67-60)]-20)+23)]+67)){return false;}
if(r42!=m(q[m(m(p[m(r67-60)]-3)+6)]+67)){return false;}
if(r67!=m(q[m(m(r26-34)+3)]+60)){return false;}
if(r67!=m(q[m(m(r26-51)+20)]+60)){return false;}
if(r67!=m(q[m(m(r26-34)+3)]+60)){return false;}
int r46=m(q[m(m(r44-50)+19)]+60);if(U>>r46&1){return false;}U|=bit(r46);
{int h=m(p[m(r46-60)]-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r46-60)]-19);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r72!=m(q[m(m(p[m(r46-60)]-19)+22)]+67)){return false;}
if(r72!=m(q[m(m(p[m(r46-60)]-10)+13)]+67)){return false;}
if(r46!=m(q[m(m(r44-41)+10)]+60)){return false;}
if(r46!=m(q[m(m(r44-50)+19)]+60)){return false;}
if(r46!=m(q[m(m(r44-41)+10)]+60)){return false;}
int r18=m(q[m(m(r49-49)+21)]+67);if(U>>r18&1){return false;}U|=bit(r18);
{int h=m(p[m(r18-60)]-41);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r18-67)]-21);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r41=m(q[m(m(r47-47)+19)]+67);if(U>>r41&1){return false;}U|=bit(r41);
{int h=m(p[m(r41-67)]-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r41-67)]-19);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r41!=m(q[m(m(r47-40)+12)]+67)){return false;}
if(r41!=m(q[m(m(p[m(r68-60)]-16)+19)]+67)){return false;}
if(r41!=m(q[m(m(p[m(r68-60)]-9)+12)]+67)){return false;}
if(r41!=m(q[m(m(r6-52)+19)]+67)){return false;}
if(r41!=m(q[m(m(r6-45)+12)]+67)){return false;}
int r65=m(q[m(m(r13-46)+18)]+67);if(U>>r65&1){return false;}U|=bit(r65);
{int h=m(p[m(r65-60)]-31);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r65-67)]-18);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r17=m(q[m(m(r48-45)+14)]+60);if(U>>r17&1){return false;}U|=bit(r17);
{int h=m(p[m(r17-60)]-11);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r17-60)]-14);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r57!=m(q[m(m(p[m(r17-60)]-14)+17)]+67)){return false;}
if(r57!=m(q[m(m(p[m(r17-60)]-11)+14)]+67)){return false;}
if(r17!=m(q[m(m(r48-42)+11)]+60)){return false;}
if(r17!=m(q[m(m(r48-45)+14)]+60)){return false;}
if(r17!=m(q[m(m(r48-42)+11)]+60)){return false;}
int r36=m(q[m(m(r42-43)+12)]+60);if(U>>r36&1){return false;}U|=bit(r36);
{int h=m(p[m(r36-60)]-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r36-0);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r22=m(q[m(m(r14-37)+9)]+67);if(U>>r22&1){return false;}U|=bit(r22);
{int h=m(r22-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r22-67)]-9);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r37=m(q[m(m(r54-35)+7)]+67);if(U>>r37&1){return false;}U|=bit(r37);
{int h=m(p[m(r37-60)]-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r37-67)]-7);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r73=m(q[m(m(r0-32)+1)]+60);if(U>>r73&1){return false;}U|=bit(r73);
{int h=m(p[m(r73-60)]-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r73-60)]-27);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r79=m(m(r77-61)+56);if(U>>r79&1){return false;}U|=bit(r79);
{int h=m(r79-56);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r15=m(q[m(m(r79-56)+25)]+60);if(U>>r15&1){return false;}U|=bit(r15);
{int h=m(r15-18);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r15-60)]-25);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r15-18);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r15-67)]-2);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r8=m(q[m(m(r79-56)+28)]+67);if(U>>r8&1){return false;}U|=bit(r8);
{int h=m(r8-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r8-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r8-67)]-28);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r59=m(m(p[m(r57-60)]-21)+52);if(U>>r59&1){return false;}U|=bit(r59);
{int h=m(r59-52);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r10=m(m(r59-52)+57);if(U>>r10&1){return false;}U|=bit(r10);
{int h=m(p[m(r10-60)]-26);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r10-60)]-35);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r10-57);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r10-62);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r5=m(q[m(m(r59-52)+24)]+67);if(U>>r5&1){return false;}U|=bit(r5);
{int h=m(r5-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r5-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r5-67)]-24);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r5-67)]-29);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r5!=m(q[m(m(r10-62)+29)]+67)){return false;}
if(r5!=m(q[m(m(r10-57)+24)]+67)){return false;}
int r31=m(m(r49-49)+54);if(U>>r31&1){return false;}U|=bit(r31);
{int h=m(r31-54);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r56=m(m(r54-35)+40);if(U>>r56&1){return false;}U|=bit(r56);
{int h=m(r56-40);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r82=m(q[m(m(r43-55)+24)]+60);if(U>>r82&1){return false;}U|=bit(r82);
{int h=m(p[m(r82-60)]-24);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r33=m(q[m(m(r20-36)+5)]+60);if(U>>r33&1){return false;}U|=bit(r33);
{int h=m(p[m(r33-60)]-5);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(pop(H)<=37)return true;
return false;}
bool f3(int*p,int*q){mask H=1,U=0;if(!p[0])return false;
int r1=60;if(U>>r1&1){return false;}U|=bit(r1);
{int h=m(r1-24);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r1-24);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r70=68;if(U>>r70&1){return false;}U|=bit(r70);
{int h=m(r70-11);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r70-39);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r70-11);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
static const unsigned char valid[83][84]={{36,0,2,5,7,9,10,11,12,13,14,16,19,21,23,25,32,34,36,37,39,41,44,47,48,51,52,53,57,62,64,65,67,71,74,76,78},{36,0,2,5,7,9,10,11,12,13,14,16,19,21,23,25,32,34,36,37,39,41,44,47,48,51,52,53,57,62,64,65,67,71,74,76,78},{31,2,7,9,10,11,12,13,14,16,19,21,23,25,32,34,36,37,39,41,48,52,53,57,62,64,65,67,71,74,76,78},{32,0,2,5,7,9,10,11,12,13,14,16,19,21,23,25,34,36,37,39,41,44,47,51,53,62,64,65,67,71,74,76,78},{32,0,5,9,10,11,12,13,14,16,19,21,23,25,34,36,37,39,41,44,47,48,51,52,57,62,64,65,67,71,74,76,78},{34,0,2,5,7,9,10,11,12,13,14,16,19,21,23,25,32,36,37,39,41,44,48,51,52,53,57,62,64,65,67,71,74,76,78},{32,0,2,5,7,10,11,12,13,14,16,19,21,23,25,32,36,37,39,41,44,47,52,53,57,62,64,65,67,71,74,76,78},{32,0,2,7,9,11,12,13,14,16,19,21,23,25,32,34,37,39,41,44,47,48,51,53,57,62,64,65,67,71,74,76,78},{30,0,2,5,7,9,10,12,13,14,16,19,21,23,25,32,34,39,41,44,47,48,51,52,64,65,67,71,74,76,78},{32,0,2,5,9,10,11,13,14,16,19,21,23,25,32,34,36,39,41,44,47,48,52,53,57,62,64,65,67,71,74,76,78},{32,0,2,5,7,9,10,11,12,14,16,19,21,23,25,32,34,36,37,41,44,47,48,51,53,57,62,65,67,71,74,76,78},{31,0,2,5,7,10,11,12,13,16,19,21,23,25,32,34,36,37,41,44,47,48,51,52,57,62,64,67,71,74,76,78},{33,0,2,5,7,9,11,12,13,14,16,19,21,23,25,32,34,36,37,39,44,47,48,51,52,53,62,64,65,67,71,74,76,78},{31,0,2,5,7,9,10,12,13,14,19,21,23,25,32,34,36,37,39,44,47,48,51,52,53,57,64,65,71,74,76,78},{35,0,2,5,7,9,10,11,13,14,16,19,21,23,25,32,34,36,37,39,41,44,47,48,51,52,53,57,62,64,65,67,71,74,76,78},{32,0,2,5,7,9,10,11,12,14,16,19,21,23,25,32,34,36,37,39,41,47,48,51,52,53,62,65,67,71,74,76,78},{32,0,2,5,7,9,10,11,12,13,16,21,23,25,32,34,36,37,39,41,47,48,51,52,53,57,62,64,67,71,74,76,78},{34,0,2,5,7,9,10,11,12,13,14,16,19,21,23,25,32,34,36,37,39,41,44,47,48,51,52,53,57,64,65,67,74,76,78},{32,0,2,5,7,9,10,11,12,13,14,19,23,25,32,34,36,37,39,41,44,48,51,52,53,57,62,64,65,71,74,76,78},{33,0,2,5,7,9,10,11,12,13,14,16,19,21,23,25,32,34,36,37,39,41,44,51,52,53,57,62,65,67,71,74,76,78},{31,0,2,5,7,9,10,11,12,13,14,16,19,21,25,32,34,36,37,39,41,44,47,51,52,53,57,64,67,71,76,78},{35,0,2,5,7,9,10,11,12,13,14,16,21,23,25,32,34,36,37,39,41,44,47,48,51,52,53,57,62,64,65,67,71,74,76,78},{30,0,2,5,7,9,10,11,12,13,14,16,19,21,23,32,34,36,37,39,41,44,47,48,52,53,57,62,65,74,78},{32,0,2,5,7,9,10,11,12,13,14,16,19,23,25,32,34,36,37,39,41,44,47,48,53,57,62,64,67,71,74,76,78},{33,0,2,5,7,9,10,11,12,13,14,16,19,21,23,25,32,34,36,37,39,41,44,47,48,51,57,62,64,65,67,71,74,76},{32,0,2,5,7,9,10,11,12,13,14,16,19,21,25,32,34,36,37,39,41,44,47,48,51,52,57,62,64,65,71,76,78},{35,0,2,5,7,9,10,11,12,13,14,16,19,21,23,25,32,34,36,37,39,41,44,47,48,51,52,53,57,62,64,65,67,74,76,78},{34,0,2,5,7,9,10,11,12,13,14,16,19,21,23,32,34,36,37,39,41,44,47,48,51,52,53,57,62,64,65,67,71,74,78},{35,0,2,5,7,9,10,11,12,13,14,16,19,21,23,25,32,34,36,37,39,41,44,47,48,51,52,53,62,64,65,67,71,74,76,78},{0},{36,0,2,5,7,9,10,11,12,13,14,16,19,21,23,25,32,34,36,37,39,41,44,47,48,51,52,53,57,62,64,65,67,71,74,76,78},{33,0,5,7,9,10,11,12,13,14,16,19,21,23,25,32,36,37,39,41,44,47,48,51,52,53,57,62,64,65,67,71,74,78},{35,0,2,5,7,9,10,11,12,13,14,16,19,21,23,25,32,34,36,37,39,41,44,47,48,51,52,53,57,62,64,65,67,71,76,78},{33,0,2,5,7,9,10,11,12,13,14,16,19,21,23,25,32,34,37,39,41,44,47,48,51,52,53,57,64,65,67,71,74,76},{30,2,7,9,10,11,12,13,14,16,19,21,23,25,34,36,39,41,44,47,48,51,52,53,57,64,65,67,71,74,78},{35,0,2,5,7,9,10,11,12,13,14,16,19,21,23,25,32,34,36,37,39,41,44,47,48,51,52,53,57,62,65,67,71,74,76,78},{0},{35,0,2,5,7,9,10,11,12,13,14,16,19,21,23,25,32,34,36,37,39,41,44,47,48,51,52,53,57,62,64,67,71,74,76,78},{31,2,5,7,10,11,12,13,14,16,19,21,23,25,32,34,37,39,44,47,48,51,52,53,57,62,64,65,71,74,76,78},{32,0,2,7,9,11,12,13,14,16,19,21,23,25,32,34,36,39,41,44,47,48,51,52,53,57,62,64,65,71,74,76,78},{34,0,5,7,9,10,12,13,14,16,19,21,23,25,32,34,36,37,39,41,44,47,48,51,52,53,57,62,64,65,67,71,74,76,78},{31,2,5,9,10,11,13,14,16,19,21,23,25,32,34,36,37,41,47,48,51,52,53,57,62,64,65,67,71,74,76,78},{34,0,2,5,7,9,10,11,12,14,16,19,21,23,25,32,34,36,37,39,41,44,47,48,51,52,53,57,62,64,65,67,74,76,78},{30,0,7,10,11,12,13,16,19,21,23,25,32,34,36,37,39,44,47,48,51,52,53,57,62,64,65,67,74,76,78},{34,0,2,5,7,9,11,12,13,14,16,19,21,23,25,32,34,36,37,39,41,44,48,51,52,53,57,62,64,65,67,71,74,76,78},{31,0,2,5,9,10,12,13,14,19,21,23,25,32,34,36,37,39,41,44,47,51,52,53,57,62,64,65,67,71,76,78},{32,0,2,7,9,10,11,13,14,16,19,21,23,25,32,34,36,37,39,41,47,48,51,52,53,57,62,64,65,67,71,76,78},{33,0,2,5,7,10,11,12,14,16,19,21,23,25,32,34,36,37,39,41,44,47,48,51,52,53,57,62,64,65,67,71,74,78},{30,0,2,5,9,11,12,13,16,21,23,25,32,34,36,37,39,41,44,47,48,52,53,57,62,64,65,67,71,74,78},{32,0,2,5,7,9,10,12,13,14,16,19,21,23,25,32,34,36,37,39,41,44,48,51,53,57,62,64,65,67,71,74,76},{29,0,2,5,7,10,11,13,14,19,23,25,32,34,36,37,39,41,44,47,51,52,57,62,64,65,67,71,74,76},{34,0,2,5,7,9,11,12,14,16,19,21,23,25,32,34,36,37,39,41,44,47,48,51,52,53,57,62,64,65,67,71,74,76,78},{33,0,2,5,7,9,10,12,13,16,19,21,25,32,34,36,37,39,41,44,47,48,51,52,53,57,62,64,65,67,71,74,76,78},{33,0,2,5,7,9,10,11,13,14,16,21,23,25,32,34,36,37,39,41,44,47,48,52,53,57,62,64,65,67,71,74,76,78},{30,2,5,7,9,10,11,12,14,19,21,23,32,34,36,37,39,41,44,47,48,51,53,62,64,65,67,71,74,76,78},{32,2,5,7,9,10,11,12,13,16,19,23,25,32,34,36,37,39,41,44,47,48,51,52,57,62,64,65,67,71,74,76,78},{35,0,5,7,9,10,11,12,13,14,16,19,21,23,25,32,34,36,37,39,41,44,47,48,51,52,53,57,62,64,65,67,71,74,76,78},{0},{36,0,2,5,7,9,10,11,12,13,14,16,19,21,23,25,32,34,36,37,39,41,44,47,48,51,52,53,57,62,64,65,67,71,74,76,78},{31,0,2,7,9,10,11,12,13,14,16,19,23,32,34,36,37,39,41,44,47,48,51,52,53,64,65,67,71,74,76,78},{34,0,2,7,9,10,11,12,13,14,16,21,23,25,32,34,36,37,39,41,44,47,48,51,52,53,57,62,64,65,67,71,74,76,78},{32,0,2,5,9,10,11,12,13,14,16,19,21,25,34,36,37,39,41,44,47,48,51,52,53,57,62,65,67,71,74,76,78},{33,0,2,5,9,10,11,12,13,14,16,19,23,25,32,34,36,37,39,41,44,47,48,51,52,53,57,62,64,67,71,74,76,78},{33,0,2,5,7,10,11,12,13,14,16,19,21,23,32,36,37,39,41,44,47,48,51,52,53,57,62,64,65,67,71,74,76,78},{31,0,2,5,7,11,12,13,14,16,19,21,25,32,34,36,37,39,41,44,47,48,51,52,53,57,64,65,71,74,76,78},{33,0,2,5,7,9,12,13,14,16,19,21,23,25,32,34,37,39,41,44,47,48,51,52,53,57,62,64,65,67,71,74,76,78},{30,0,2,5,7,9,10,13,14,16,19,21,23,34,36,39,41,44,47,48,51,52,53,57,62,65,67,71,74,76,78},{33,0,2,5,7,9,10,11,14,16,19,21,23,25,32,34,36,37,39,41,44,47,48,51,52,53,57,62,64,67,71,74,76,78},{31,0,2,5,7,9,10,11,12,16,19,21,23,25,32,36,37,41,44,47,48,51,52,53,57,62,64,65,67,74,76,78},{34,0,2,5,7,9,10,11,12,13,16,19,21,23,25,32,34,36,37,39,41,44,47,48,51,52,53,57,62,64,65,71,74,76,78},{32,0,2,5,7,9,10,11,12,13,14,19,21,23,25,34,37,39,44,47,48,51,52,53,57,62,64,65,67,71,74,76,78},{33,0,2,5,7,9,10,11,12,13,14,19,21,23,25,32,34,36,39,41,44,47,48,51,52,53,57,62,64,65,67,71,76,78},{35,0,2,5,7,9,10,11,12,13,14,16,19,21,23,25,32,36,37,39,41,44,47,48,51,52,53,57,62,64,65,67,71,74,76,78},{30,0,2,5,7,9,10,11,12,13,14,16,21,23,25,34,36,37,41,47,48,51,52,53,57,62,64,65,67,74,78},{34,0,2,5,7,9,10,11,12,13,14,16,21,23,25,32,34,37,39,41,44,47,48,51,52,53,57,62,64,65,67,71,74,76,78},{31,0,2,5,7,9,10,11,12,13,14,16,19,23,25,32,36,39,44,47,48,51,52,53,57,62,64,65,67,71,74,76},{33,0,2,5,7,9,10,11,12,13,14,16,19,23,25,32,34,36,37,39,41,44,48,51,52,53,57,62,64,65,67,71,76,78},{32,0,2,5,7,9,10,11,12,13,14,16,19,21,25,32,34,37,41,44,47,51,52,53,57,62,64,65,67,71,74,76,78},{32,0,2,5,7,9,10,11,12,13,14,16,19,21,25,32,34,36,39,41,47,48,51,52,53,57,62,64,65,67,71,74,78},{34,0,2,5,7,9,10,11,12,13,14,16,19,21,23,32,34,36,37,39,44,47,48,51,52,53,57,62,64,65,67,71,74,76,78},{31,2,5,7,9,10,11,12,13,14,16,19,21,23,32,34,36,37,41,44,47,48,52,53,57,62,64,65,67,71,74,76},{34,0,2,5,7,9,10,11,12,13,14,16,19,21,23,25,32,34,36,37,39,41,44,48,51,53,57,62,64,65,67,71,74,76,78},{31,0,5,7,9,10,11,12,13,14,16,19,21,23,25,32,34,36,37,39,47,51,52,57,62,64,65,67,71,74,76,78}};
mask H0=H,U0=U;auto v=valid[p[0]];for(int u=1;u<=v[0];u++){int z=v[u];H=H0;U=U0;
int w=m(z-55),e=m(z+5-68);
for(int i=0;i<3;i++){w=m(p[w]-29);e=q[m(e+39)];}
if(m(w-5-8)!=e)continue;
int r48=z;if(U>>r48&1){continue;}U|=bit(r48);
{int h=m(r48-3);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r48-42);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r48-45);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r48-3);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r48-29);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r64=m(m(r48-45)+50);if(U>>r64&1){continue;}U|=bit(r64);
{int h=m(r64-54);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r64-59);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r64-60)]-7);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r64-33);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r64-47);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r64-50);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r64-68)]-33);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r64!=m(m(r48-42)+47)){continue;}
if(r64!=m(m(r48-45)+50)){continue;}
if(r64!=m(m(r48-42)+47)){continue;}
int r62=m(q[m(m(r64-54)+23)]+60);if(U>>r62&1){continue;}U|=bit(r62);
{int h=m(r62-4);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r62-13);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r62-60)]-23);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r62-60)]-28);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r62-60)]-38);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r62-4);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r62-13);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r62!=m(q[m(m(r64-59)+28)]+60)){continue;}
if(r62!=m(q[m(m(r64-54)+23)]+60)){continue;}
int r26=m(q[m(m(r64-54)+25)]+68);if(U>>r26&1){continue;}U|=bit(r26);
{int h=m(r26-34);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r26-51);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r26-60);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r26-68)]-25);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r26-68)]-43);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r42=m(q[m(m(r26-51)+22)]+68);if(U>>r42&1){continue;}U|=bit(r42);
{int h=m(r42-10);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r42-43);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r42-10);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r42-68)]-5);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r42-68)]-22);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r42!=m(q[m(m(r26-34)+5)]+68)){continue;}
int r29=m(m(r42-43)+48);if(U>>r29&1){continue;}U|=bit(r29);
{int h=m(r29-7);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r29-21);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r29-25);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r29-7);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r29-21);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r29-48);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r81=m(q[m(m(r70-39)+8)]+60);if(U>>r81&1){continue;}U|=bit(r81);
{int h=m(r81-16);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r81-29);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r81-60)]-8);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r81-16);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r81-64);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r21=m(m(p[m(r64-60)]-7)+38);if(U>>r21&1){continue;}U|=bit(r21);
{int h=m(r21-30);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r21-38);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r21-60)]-15);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r21-68)]-0);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r13=m(m(p[m(r21-60)]-15)+46);if(U>>r13&1){continue;}U|=bit(r13);
{int h=m(r13-5);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r13-22);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r13-46);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r13-60)]-13);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r13-60)]-17);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r13-5);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r13-22);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r13-46);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r13-55);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r44=m(m(r13-55)+50);if(U>>r44&1){continue;}U|=bit(r44);
{int h=m(r44-41);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r44-50);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r44-60)]-34);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r44-68)]-36);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r13!=m(m(r44-41)+46)){continue;}
if(r13!=m(m(r44-50)+55)){continue;}
if(r13!=m(m(r44-41)+46)){continue;}
int r19=m(m(p[m(r13-60)]-17)+48);if(U>>r19&1){continue;}U|=bit(r19);
{int h=m(r19-31);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r19-44);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r19-48);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r19-41);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r13!=m(q[m(m(r19-44)+13)]+60)){continue;}
if(r13!=m(q[m(m(r19-48)+17)]+60)){continue;}
if(r13!=m(q[m(m(r19-44)+13)]+60)){continue;}
int r49=m(m(r19-48)+53);if(U>>r49&1){continue;}U|=bit(r49);
{int h=m(r49-23);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r49-49);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r49-23);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r49-36);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r49-49);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r49-53);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r49!=m(m(r19-44)+49)){continue;}
if(r49!=m(m(r19-48)+53)){continue;}
if(r49!=m(m(r19-44)+49)){continue;}
if(r49!=m(m(r19-31)+36)){continue;}
int r72=m(q[m(m(r44-50)+21)]+68);if(U>>r72&1){continue;}U|=bit(r72);
{int h=m(r72-58);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r72-60)]-32);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r72-68)]-12);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r72-68)]-21);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r72!=m(q[m(m(r44-41)+12)]+68)){continue;}
if(r72!=m(q[m(m(r13-55)+21)]+68)){continue;}
if(r72!=m(q[m(m(r13-46)+12)]+68)){continue;}
int r57=m(q[m(m(r48-45)+16)]+68);if(U>>r57&1){continue;}U|=bit(r57);
{int h=m(p[m(r57-60)]-21);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r57-34);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r57-68)]-13);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r57-68)]-16);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r57!=m(q[m(m(r48-42)+13)]+68)){continue;}
if(r57!=m(q[m(m(r64-50)+16)]+68)){continue;}
if(r57!=m(q[m(m(r64-47)+13)]+68)){continue;}
int r11=m(q[m(m(r70-39)+10)]+68);if(U>>r11&1){continue;}U|=bit(r11);
{int h=m(r11-26);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r11-60)]-30);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r11-68)]-10);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r11-68)]-42);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r24=m(m(r64-54)+59);if(U>>r24&1){continue;}U|=bit(r24);
{int h=m(r24-8);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r24-8);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r24-59);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r16=m(m(r26-51)+56);if(U>>r16&1){continue;}U|=bit(r16);
{int h=m(r16-39);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r16-56);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r16-68)]-35);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r42!=m(q[m(m(r16-56)+22)]+68)){continue;}
if(r42!=m(q[m(m(r16-39)+5)]+68)){continue;}
if(r16!=m(m(r26-34)+39)){continue;}
if(r16!=m(m(r26-51)+56)){continue;}
if(r16!=m(m(r26-34)+39)){continue;}
int r80=m(m(r70-39)+44);if(U>>r80&1){continue;}U|=bit(r80);
{int h=m(r80-0);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r80-31);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r80-44);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r20=m(m(r19-41)+36);if(U>>r20&1){continue;}U|=bit(r20);
{int h=m(r20-36);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r20-68)]-14);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r20-68)]-39);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r20!=m(q[m(m(r42-43)+14)]+68)){continue;}
int r9=m(q[m(m(r49-49)+18)]+60);if(U>>r9&1){continue;}U|=bit(r9);
{int h=m(p[m(r9-60)]-18);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r9-60)]-39);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r9-28);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r23=m(q[m(m(r19-48)+19)]+68);if(U>>r23&1){continue;}U|=bit(r23);
{int h=m(p[m(r23-60)]-2);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r23-68)]-15);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r23-68)]-19);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r23!=m(q[m(m(r19-44)+15)]+68)){continue;}
if(r23!=m(q[m(m(p[m(r13-60)]-17)+19)]+68)){continue;}
if(r23!=m(q[m(m(p[m(r13-60)]-13)+15)]+68)){continue;}
if(r23!=m(q[m(m(r49-53)+19)]+68)){continue;}
if(r23!=m(q[m(m(r49-49)+15)]+68)){continue;}
int r25=m(m(p[m(r23-60)]-2)+33);if(U>>r25&1){continue;}U|=bit(r25);
{int h=m(r25-33);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r25-60)]-6);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r25-68)]-32);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r25-68)]-41);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r77=m(q[m(m(r25-33)+4)]+68);if(U>>r77&1){continue;}U|=bit(r77);
{int h=m(r77-53);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r77-61);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r77-68)]-4);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r77-68)]-31);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r34=m(q[m(m(r77-53)+22)]+60);if(U>>r34&1){continue;}U|=bit(r34);
{int h=m(p[m(r34-60)]-22);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r34-60)]-40);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r34-66);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r34-68)]-48);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r45=m(m(r77-53)+58);if(U>>r45&1){continue;}U|=bit(r45);
{int h=m(r45-58);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r45-68)]-30);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r45-68)]-44);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r14=m(m(p[m(r25-60)]-6)+37);if(U>>r14&1){continue;}U|=bit(r14);
{int h=m(r14-15);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r14-37);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r14-15);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r47=m(m(r14-37)+42);if(U>>r47&1){continue;}U|=bit(r47);
{int h=m(r47-40);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r47-47);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r47-42);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r6=m(m(r47-47)+52);if(U>>r6&1){continue;}U|=bit(r6);
{int h=m(p[m(r6-60)]-4);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r6-45);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r6-52);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r6!=m(m(r47-40)+45)){continue;}
if(r6!=m(m(r47-47)+52)){continue;}
if(r6!=m(m(r47-40)+45)){continue;}
int r54=m(m(p[m(r6-60)]-4)+35);if(U>>r54&1){continue;}U|=bit(r54);
{int h=m(r54-35);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r54-67);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r54-68)]-29);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r54-68)]-37);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r68=m(q[m(m(r47-47)+16)]+60);if(U>>r68&1){continue;}U|=bit(r68);
{int h=m(p[m(r68-60)]-9);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r68-60)]-16);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r68-60)]-37);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r68!=m(q[m(m(r47-40)+9)]+60)){continue;}
if(r68!=m(q[m(m(r47-47)+16)]+60)){continue;}
if(r68!=m(q[m(m(r47-40)+9)]+60)){continue;}
int r30=m(q[m(m(r20-36)+7)]+68);if(U>>r30&1){continue;}U|=bit(r30);
{int h=m(r30-27);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r30-60)]-0);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r30-68)]-7);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r52=m(m(r64-33)+27);if(U>>r52&1){continue;}U|=bit(r52);
{int h=m(r52-28);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r52-27);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r43=m(m(r26-60)+55);if(U>>r43&1){continue;}U|=bit(r43);
{int h=m(r43-55);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r43-60)]-36);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r78=m(q[m(m(r43-55)+26)]+68);if(U>>r78&1){continue;}U|=bit(r78);
{int h=m(r78-19);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r78-19);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r78-37);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r78-68)]-26);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r63=m(m(r13-46)+51);if(U>>r63&1){continue;}U|=bit(r63);
{int h=m(r63-51);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r63-68)]-40);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r40=m(m(r21-38)+43);if(U>>r40&1){continue;}U|=bit(r40);
{int h=m(r40-35);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r40-43);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r40!=m(m(r21-38)+43)){continue;}
if(r40!=m(m(r21-30)+35)){continue;}
int r3=m(m(r25-33)+38);if(U>>r3&1){continue;}U|=bit(r3);
{int h=m(r3-38);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r3-68)]-24);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r3!=m(q[m(m(r77-53)+24)]+68)){continue;}
int r0=m(m(r78-37)+32);if(U>>r0&1){continue;}U|=bit(r0);
{int h=m(r0-32);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r0-68)]-9);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r0!=m(q[m(m(r21-38)+9)]+68)){continue;}
int r66=m(q[m(m(r0-32)+3)]+68);if(U>>r66&1){continue;}U|=bit(r66);
{int h=m(r66-1);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r66-12);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r66-1);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r66-12);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r66-30);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r66-68)]-3);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r67=m(q[m(m(r26-51)+20)]+60);if(U>>r67&1){continue;}U|=bit(r67);
{int h=m(p[m(r67-60)]-3);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r67-60)]-20);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r42!=m(q[m(m(p[m(r67-60)]-20)+22)]+68)){continue;}
if(r42!=m(q[m(m(p[m(r67-60)]-3)+5)]+68)){continue;}
if(r67!=m(q[m(m(r26-34)+3)]+60)){continue;}
if(r67!=m(q[m(m(r26-51)+20)]+60)){continue;}
if(r67!=m(q[m(m(r26-34)+3)]+60)){continue;}
int r46=m(q[m(m(r44-50)+19)]+60);if(U>>r46&1){continue;}U|=bit(r46);
{int h=m(p[m(r46-60)]-10);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r46-60)]-19);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r72!=m(q[m(m(p[m(r46-60)]-19)+21)]+68)){continue;}
if(r72!=m(q[m(m(p[m(r46-60)]-10)+12)]+68)){continue;}
if(r46!=m(q[m(m(r44-41)+10)]+60)){continue;}
if(r46!=m(q[m(m(r44-50)+19)]+60)){continue;}
if(r46!=m(q[m(m(r44-41)+10)]+60)){continue;}
int r18=m(q[m(m(r49-49)+20)]+68);if(U>>r18&1){continue;}U|=bit(r18);
{int h=m(p[m(r18-60)]-41);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r18-68)]-20);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r41=m(q[m(m(r47-47)+18)]+68);if(U>>r41&1){continue;}U|=bit(r41);
{int h=m(p[m(r41-68)]-11);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r41-68)]-18);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r41!=m(q[m(m(r47-40)+11)]+68)){continue;}
if(r41!=m(q[m(m(p[m(r68-60)]-16)+18)]+68)){continue;}
if(r41!=m(q[m(m(p[m(r68-60)]-9)+11)]+68)){continue;}
if(r41!=m(q[m(m(r6-52)+18)]+68)){continue;}
if(r41!=m(q[m(m(r6-45)+11)]+68)){continue;}
int r65=m(q[m(m(r13-46)+17)]+68);if(U>>r65&1){continue;}U|=bit(r65);
{int h=m(p[m(r65-60)]-31);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r65-68)]-17);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r17=m(q[m(m(r48-45)+14)]+60);if(U>>r17&1){continue;}U|=bit(r17);
{int h=m(p[m(r17-60)]-11);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r17-60)]-14);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r57!=m(q[m(m(p[m(r17-60)]-14)+16)]+68)){continue;}
if(r57!=m(q[m(m(p[m(r17-60)]-11)+13)]+68)){continue;}
if(r17!=m(q[m(m(r48-42)+11)]+60)){continue;}
if(r17!=m(q[m(m(r48-45)+14)]+60)){continue;}
if(r17!=m(q[m(m(r48-42)+11)]+60)){continue;}
int r36=m(q[m(m(r42-43)+12)]+60);if(U>>r36&1){continue;}U|=bit(r36);
{int h=m(p[m(r36-60)]-12);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r36-0);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r22=m(q[m(m(r14-37)+8)]+68);if(U>>r22&1){continue;}U|=bit(r22);
{int h=m(r22-32);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r22-68)]-8);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r37=m(q[m(m(r54-35)+6)]+68);if(U>>r37&1){continue;}U|=bit(r37);
{int h=m(p[m(r37-60)]-33);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r37-68)]-6);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r73=m(q[m(m(r0-32)+1)]+60);if(U>>r73&1){continue;}U|=bit(r73);
{int h=m(p[m(r73-60)]-1);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r73-60)]-27);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r79=m(m(r77-61)+56);if(U>>r79&1){continue;}U|=bit(r79);
{int h=m(r79-56);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r15=m(q[m(m(r79-56)+25)]+60);if(U>>r15&1){continue;}U|=bit(r15);
{int h=m(r15-18);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r15-60)]-25);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r15-18);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r15-68)]-1);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r8=m(q[m(m(r79-56)+27)]+68);if(U>>r8&1){continue;}U|=bit(r8);
{int h=m(r8-17);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r8-17);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r8-68)]-27);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r59=m(m(p[m(r57-60)]-21)+52);if(U>>r59&1){continue;}U|=bit(r59);
{int h=m(r59-52);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r10=m(m(r59-52)+57);if(U>>r10&1){continue;}U|=bit(r10);
{int h=m(p[m(r10-60)]-26);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r10-60)]-35);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r10-57);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r10-62);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r5=m(q[m(m(r59-52)+23)]+68);if(U>>r5&1){continue;}U|=bit(r5);
{int h=m(r5-2);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r5-2);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r5-68)]-23);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r5-68)]-28);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r5!=m(q[m(m(r10-62)+28)]+68)){continue;}
if(r5!=m(q[m(m(r10-57)+23)]+68)){continue;}
int r31=m(m(r49-49)+54);if(U>>r31&1){continue;}U|=bit(r31);
{int h=m(r31-54);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r56=m(m(r54-35)+40);if(U>>r56&1){continue;}U|=bit(r56);
{int h=m(r56-40);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r82=m(q[m(m(r43-55)+24)]+60);if(U>>r82&1){continue;}U|=bit(r82);
{int h=m(p[m(r82-60)]-24);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r33=m(q[m(m(r20-36)+5)]+60);if(U>>r33&1){continue;}U|=bit(r33);
{int h=m(p[m(r33-60)]-5);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(pop(H)<=37)return true;
}
return false;}
bool f4(int*p,int*q){mask H=1,U=0;if(!p[0])return false;
int r1=60;if(U>>r1&1){return false;}U|=bit(r1);
{int h=m(r1-24);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r1-24);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r21=69;if(U>>r21&1){return false;}U|=bit(r21);
{int h=m(r21-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r21-38);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r21-60)]-15);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r13=m(m(p[m(r21-60)]-15)+46);if(U>>r13&1){return false;}U|=bit(r13);
{int h=m(r13-5);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-46);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r13-60)]-13);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r13-60)]-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-5);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-46);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-55);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r64=m(q[m(m(r21-38)+7)]+60);if(U>>r64&1){return false;}U|=bit(r64);
{int h=m(r64-54);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-59);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r64-60)]-7);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-47);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-50);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r64-69)]-32);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r48=m(m(r64-50)+45);if(U>>r48&1){return false;}U|=bit(r48);
{int h=m(r48-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-42);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-45);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-29);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r64!=m(m(r48-42)+47)){return false;}
if(r64!=m(m(r48-45)+50)){return false;}
if(r64!=m(m(r48-42)+47)){return false;}
int r62=m(q[m(m(r64-54)+23)]+60);if(U>>r62&1){return false;}U|=bit(r62);
{int h=m(r62-4);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r62-13);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r62-60)]-23);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r62-60)]-28);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r62-60)]-38);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r62-4);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r62-13);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r62!=m(q[m(m(r64-59)+28)]+60)){return false;}
if(r62!=m(q[m(m(r64-54)+23)]+60)){return false;}
int r26=m(q[m(m(r64-54)+24)]+69);if(U>>r26&1){return false;}U|=bit(r26);
{int h=m(r26-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r26-51);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r26-60);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r26-69)]-24);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r26-69)]-42);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r42=m(q[m(m(r26-51)+21)]+69);if(U>>r42&1){return false;}U|=bit(r42);
{int h=m(r42-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r42-43);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r42-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r42-69)]-4);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r42-69)]-21);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r42!=m(q[m(m(r26-34)+4)]+69)){return false;}
int r29=m(m(r42-43)+48);if(U>>r29&1){return false;}U|=bit(r29);
{int h=m(r29-7);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-25);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-7);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-48);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r44=m(m(r13-55)+50);if(U>>r44&1){return false;}U|=bit(r44);
{int h=m(r44-41);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r44-50);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r44-60)]-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r44-69)]-35);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r13!=m(m(r44-41)+46)){return false;}
if(r13!=m(m(r44-50)+55)){return false;}
if(r13!=m(m(r44-41)+46)){return false;}
int r19=m(m(p[m(r13-60)]-17)+48);if(U>>r19&1){return false;}U|=bit(r19);
{int h=m(r19-31);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r19-44);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r19-48);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r19-41);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r13!=m(q[m(m(r19-44)+13)]+60)){return false;}
if(r13!=m(q[m(m(r19-48)+17)]+60)){return false;}
if(r13!=m(q[m(m(r19-44)+13)]+60)){return false;}
int r49=m(m(r19-48)+53);if(U>>r49&1){return false;}U|=bit(r49);
{int h=m(r49-23);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-49);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-23);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-36);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-49);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-53);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r49!=m(m(r19-44)+49)){return false;}
if(r49!=m(m(r19-48)+53)){return false;}
if(r49!=m(m(r19-44)+49)){return false;}
if(r49!=m(m(r19-31)+36)){return false;}
int r72=m(q[m(m(r44-50)+20)]+69);if(U>>r72&1){return false;}U|=bit(r72);
{int h=m(r72-58);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r72-60)]-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r72-69)]-11);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r72-69)]-20);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r72!=m(q[m(m(r44-41)+11)]+69)){return false;}
if(r72!=m(q[m(m(r13-55)+20)]+69)){return false;}
if(r72!=m(q[m(m(r13-46)+11)]+69)){return false;}
int r57=m(q[m(m(r48-45)+15)]+69);if(U>>r57&1){return false;}U|=bit(r57);
{int h=m(p[m(r57-60)]-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r57-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r57-69)]-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r57-69)]-15);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r57!=m(q[m(m(r48-42)+12)]+69)){return false;}
if(r57!=m(q[m(m(r64-50)+15)]+69)){return false;}
if(r57!=m(q[m(m(r64-47)+12)]+69)){return false;}
int r24=m(m(r64-54)+59);if(U>>r24&1){return false;}U|=bit(r24);
{int h=m(r24-8);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r24-8);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r24-59);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r16=m(m(r26-51)+56);if(U>>r16&1){return false;}U|=bit(r16);
{int h=m(r16-39);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r16-56);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r16-69)]-34);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r42!=m(q[m(m(r16-56)+21)]+69)){return false;}
if(r42!=m(q[m(m(r16-39)+4)]+69)){return false;}
if(r16!=m(m(r26-34)+39)){return false;}
if(r16!=m(m(r26-51)+56)){return false;}
if(r16!=m(m(r26-34)+39)){return false;}
int r20=m(m(r19-41)+36);if(U>>r20&1){return false;}U|=bit(r20);
{int h=m(r20-36);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r20-69)]-13);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r20-69)]-38);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r20!=m(q[m(m(r42-43)+13)]+69)){return false;}
int r9=m(q[m(m(r49-49)+18)]+60);if(U>>r9&1){return false;}U|=bit(r9);
{int h=m(p[m(r9-60)]-18);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r9-60)]-39);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r9-28);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r23=m(q[m(m(r19-48)+18)]+69);if(U>>r23&1){return false;}U|=bit(r23);
{int h=m(p[m(r23-60)]-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r23-69)]-14);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r23-69)]-18);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r23!=m(q[m(m(r19-44)+14)]+69)){return false;}
if(r23!=m(q[m(m(p[m(r13-60)]-17)+18)]+69)){return false;}
if(r23!=m(q[m(m(p[m(r13-60)]-13)+14)]+69)){return false;}
if(r23!=m(q[m(m(r49-53)+18)]+69)){return false;}
if(r23!=m(q[m(m(r49-49)+14)]+69)){return false;}
int r25=m(m(p[m(r23-60)]-2)+33);if(U>>r25&1){return false;}U|=bit(r25);
{int h=m(r25-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r25-60)]-6);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r25-69)]-31);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r25-69)]-40);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r77=m(q[m(m(r25-33)+3)]+69);if(U>>r77&1){return false;}U|=bit(r77);
{int h=m(r77-53);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r77-61);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r77-69)]-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r77-69)]-30);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r34=m(q[m(m(r77-53)+22)]+60);if(U>>r34&1){return false;}U|=bit(r34);
{int h=m(p[m(r34-60)]-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r34-60)]-40);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r34-66);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r34-69)]-47);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r45=m(m(r77-53)+58);if(U>>r45&1){return false;}U|=bit(r45);
{int h=m(r45-58);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r45-69)]-29);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r45-69)]-43);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r14=m(m(p[m(r25-60)]-6)+37);if(U>>r14&1){return false;}U|=bit(r14);
{int h=m(r14-15);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r14-37);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r14-15);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r47=m(m(r14-37)+42);if(U>>r47&1){return false;}U|=bit(r47);
{int h=m(r47-40);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r47-47);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r47-42);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r6=m(m(r47-47)+52);if(U>>r6&1){return false;}U|=bit(r6);
{int h=m(p[m(r6-60)]-4);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r6-45);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r6-52);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r6!=m(m(r47-40)+45)){return false;}
if(r6!=m(m(r47-47)+52)){return false;}
if(r6!=m(m(r47-40)+45)){return false;}
int r54=m(m(p[m(r6-60)]-4)+35);if(U>>r54&1){return false;}U|=bit(r54);
{int h=m(r54-35);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r54-67);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r54-69)]-28);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r54-69)]-36);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r68=m(q[m(m(r47-47)+16)]+60);if(U>>r68&1){return false;}U|=bit(r68);
{int h=m(p[m(r68-60)]-9);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r68-60)]-16);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r68-60)]-37);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r68!=m(q[m(m(r47-40)+9)]+60)){return false;}
if(r68!=m(q[m(m(r47-47)+16)]+60)){return false;}
if(r68!=m(q[m(m(r47-40)+9)]+60)){return false;}
int r30=m(q[m(m(r20-36)+6)]+69);if(U>>r30&1){return false;}U|=bit(r30);
{int h=m(r30-27);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r30-60)]-0);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r30-69)]-6);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r52=m(m(r64-33)+27);if(U>>r52&1){return false;}U|=bit(r52);
{int h=m(r52-28);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r52-27);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r43=m(m(r26-60)+55);if(U>>r43&1){return false;}U|=bit(r43);
{int h=m(r43-55);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r43-60)]-36);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r78=m(q[m(m(r43-55)+25)]+69);if(U>>r78&1){return false;}U|=bit(r78);
{int h=m(r78-19);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r78-19);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r78-37);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r78-69)]-25);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r63=m(m(r13-46)+51);if(U>>r63&1){return false;}U|=bit(r63);
{int h=m(r63-51);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r63-69)]-39);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r40=m(m(r21-38)+43);if(U>>r40&1){return false;}U|=bit(r40);
{int h=m(r40-35);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r40-43);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r40!=m(m(r21-38)+43)){return false;}
if(r40!=m(m(r21-30)+35)){return false;}
int r3=m(m(r25-33)+38);if(U>>r3&1){return false;}U|=bit(r3);
{int h=m(r3-38);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r3-69)]-23);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r3!=m(q[m(m(r77-53)+23)]+69)){return false;}
int r0=m(m(r78-37)+32);if(U>>r0&1){return false;}U|=bit(r0);
{int h=m(r0-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r0-69)]-8);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r0!=m(q[m(m(r21-38)+8)]+69)){return false;}
int r66=m(q[m(m(r0-32)+2)]+69);if(U>>r66&1){return false;}U|=bit(r66);
{int h=m(r66-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r66-69)]-2);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r67=m(q[m(m(r26-51)+20)]+60);if(U>>r67&1){return false;}U|=bit(r67);
{int h=m(p[m(r67-60)]-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r67-60)]-20);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r42!=m(q[m(m(p[m(r67-60)]-20)+21)]+69)){return false;}
if(r42!=m(q[m(m(p[m(r67-60)]-3)+4)]+69)){return false;}
if(r67!=m(q[m(m(r26-34)+3)]+60)){return false;}
if(r67!=m(q[m(m(r26-51)+20)]+60)){return false;}
if(r67!=m(q[m(m(r26-34)+3)]+60)){return false;}
int r46=m(q[m(m(r44-50)+19)]+60);if(U>>r46&1){return false;}U|=bit(r46);
{int h=m(p[m(r46-60)]-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r46-60)]-19);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r72!=m(q[m(m(p[m(r46-60)]-19)+20)]+69)){return false;}
if(r72!=m(q[m(m(p[m(r46-60)]-10)+11)]+69)){return false;}
if(r46!=m(q[m(m(r44-41)+10)]+60)){return false;}
if(r46!=m(q[m(m(r44-50)+19)]+60)){return false;}
if(r46!=m(q[m(m(r44-41)+10)]+60)){return false;}
int r18=m(q[m(m(r49-49)+19)]+69);if(U>>r18&1){return false;}U|=bit(r18);
{int h=m(p[m(r18-60)]-41);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r18-69)]-19);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r41=m(q[m(m(r47-47)+17)]+69);if(U>>r41&1){return false;}U|=bit(r41);
{int h=m(p[m(r41-69)]-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r41-69)]-17);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r41!=m(q[m(m(r47-40)+10)]+69)){return false;}
if(r41!=m(q[m(m(p[m(r68-60)]-16)+17)]+69)){return false;}
if(r41!=m(q[m(m(p[m(r68-60)]-9)+10)]+69)){return false;}
if(r41!=m(q[m(m(r6-52)+17)]+69)){return false;}
if(r41!=m(q[m(m(r6-45)+10)]+69)){return false;}
int r65=m(q[m(m(r13-46)+16)]+69);if(U>>r65&1){return false;}U|=bit(r65);
{int h=m(p[m(r65-60)]-31);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r65-69)]-16);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r17=m(q[m(m(r48-45)+14)]+60);if(U>>r17&1){return false;}U|=bit(r17);
{int h=m(p[m(r17-60)]-11);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r17-60)]-14);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r57!=m(q[m(m(p[m(r17-60)]-14)+15)]+69)){return false;}
if(r57!=m(q[m(m(p[m(r17-60)]-11)+12)]+69)){return false;}
if(r17!=m(q[m(m(r48-42)+11)]+60)){return false;}
if(r17!=m(q[m(m(r48-45)+14)]+60)){return false;}
if(r17!=m(q[m(m(r48-42)+11)]+60)){return false;}
int r36=m(q[m(m(r42-43)+12)]+60);if(U>>r36&1){return false;}U|=bit(r36);
{int h=m(p[m(r36-60)]-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r36-0);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r22=m(q[m(m(r14-37)+7)]+69);if(U>>r22&1){return false;}U|=bit(r22);
{int h=m(r22-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r22-69)]-7);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r37=m(q[m(m(r54-35)+5)]+69);if(U>>r37&1){return false;}U|=bit(r37);
{int h=m(p[m(r37-60)]-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r37-69)]-5);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r73=m(q[m(m(r0-32)+1)]+60);if(U>>r73&1){return false;}U|=bit(r73);
{int h=m(p[m(r73-60)]-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r73-60)]-27);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r79=m(m(r77-61)+56);if(U>>r79&1){return false;}U|=bit(r79);
{int h=m(r79-56);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r15=m(q[m(m(r79-56)+25)]+60);if(U>>r15&1){return false;}U|=bit(r15);
{int h=m(r15-18);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r15-60)]-25);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r15-18);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r15-69)]-0);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r8=m(q[m(m(r79-56)+26)]+69);if(U>>r8&1){return false;}U|=bit(r8);
{int h=m(r8-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r8-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r8-69)]-26);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r59=m(m(p[m(r57-60)]-21)+52);if(U>>r59&1){return false;}U|=bit(r59);
{int h=m(r59-52);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r10=m(m(r59-52)+57);if(U>>r10&1){return false;}U|=bit(r10);
{int h=m(p[m(r10-60)]-26);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r10-60)]-35);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r10-57);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r10-62);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r5=m(q[m(m(r59-52)+22)]+69);if(U>>r5&1){return false;}U|=bit(r5);
{int h=m(r5-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r5-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r5-69)]-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r5-69)]-27);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r5!=m(q[m(m(r10-62)+27)]+69)){return false;}
if(r5!=m(q[m(m(r10-57)+22)]+69)){return false;}
int r31=m(m(r49-49)+54);if(U>>r31&1){return false;}U|=bit(r31);
{int h=m(r31-54);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r56=m(m(r54-35)+40);if(U>>r56&1){return false;}U|=bit(r56);
{int h=m(r56-40);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r82=m(q[m(m(r43-55)+24)]+60);if(U>>r82&1){return false;}U|=bit(r82);
{int h=m(p[m(r82-60)]-24);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r33=m(q[m(m(r20-36)+5)]+60);if(U>>r33&1){return false;}U|=bit(r33);
{int h=m(p[m(r33-60)]-5);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(pop(H)<=37)return true;
return false;}
bool f5(int*p,int*q){mask H=1,U=0;if(!p[0])return false;
int r1=60;if(U>>r1&1){return false;}U|=bit(r1);
{int h=m(r1-24);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r1-24);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r4=71;if(U>>r4&1){return false;}U|=bit(r4);
if(pop((H>>1)&H)>1){return false;}
static const unsigned char valid[83][84]={{52,0,2,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,31,32,34,36,37,39,41,44,47,48,51,52,53,56,57,58,59,62,64,65,67,68,69,70,73,74,75,76,78},{52,0,2,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,31,32,34,36,37,39,41,44,47,48,51,52,53,56,57,58,59,62,64,65,67,68,69,70,73,74,75,76,78},{45,2,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,32,34,36,37,39,41,48,52,53,57,58,59,62,64,65,67,68,69,70,73,74,75,76,78},{47,0,2,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,34,36,37,39,41,44,47,51,53,56,58,59,62,64,65,67,68,69,70,73,74,75,76,78},{47,0,5,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,31,34,36,37,39,41,44,47,48,51,52,56,57,59,62,64,65,67,68,69,70,73,74,75,76,78},{49,0,2,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,31,32,36,37,39,41,44,48,51,52,53,56,57,58,62,64,65,67,68,69,70,73,74,75,76,78},{48,0,2,5,7,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,31,32,36,37,39,41,44,47,52,53,56,57,58,59,62,64,65,67,68,69,70,73,74,75,76,78},{47,0,2,7,9,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,31,32,34,37,39,41,44,47,48,51,53,57,58,59,62,64,65,67,68,69,70,73,74,75,76,78},{46,0,2,5,7,9,10,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,31,32,34,39,41,44,47,48,51,52,56,58,59,64,65,67,68,69,70,73,74,75,76,78},{47,0,2,5,9,10,11,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,31,32,34,36,39,41,44,47,48,52,53,56,57,59,62,64,65,67,68,69,70,73,74,75,76,78},{47,0,2,5,7,9,10,11,12,14,15,16,17,18,19,20,21,22,23,24,25,26,27,31,32,34,36,37,41,44,47,48,51,53,56,57,58,62,65,67,68,69,70,73,74,75,76,78},{46,0,2,5,7,10,11,12,13,15,16,17,18,19,20,21,22,23,24,25,26,27,31,32,34,36,37,41,44,47,48,51,52,57,58,59,62,64,67,68,69,70,73,74,75,76,78},{48,0,2,5,7,9,11,12,13,14,16,17,18,19,20,21,22,23,24,25,26,27,31,32,34,36,37,39,44,47,48,51,52,53,56,58,59,62,64,65,67,68,69,70,73,74,75,76,78},{46,0,2,5,7,9,10,12,13,14,15,17,18,19,20,21,22,23,24,25,26,27,31,32,34,36,37,39,44,47,48,51,52,53,56,57,59,64,65,68,69,70,73,74,75,76,78},{47,0,2,5,7,9,10,11,13,14,15,16,18,19,20,21,22,23,24,25,26,27,31,32,34,36,37,39,41,44,47,48,51,52,53,57,58,62,64,65,67,69,70,73,74,75,76,78},{46,0,2,5,7,9,10,11,12,14,15,16,17,19,20,21,22,23,24,25,26,27,31,32,34,36,37,39,41,47,48,51,52,53,56,58,59,62,65,67,68,70,73,74,75,76,78},{46,0,2,5,7,9,10,11,12,13,15,16,17,18,20,21,22,23,24,25,26,27,31,32,34,36,37,39,41,47,48,51,52,53,56,57,59,62,64,67,68,69,73,74,75,76,78},{48,0,2,5,7,9,10,11,12,13,14,16,17,18,19,21,22,23,24,25,26,27,31,32,34,36,37,39,41,44,47,48,51,52,53,56,57,58,64,65,67,68,69,70,73,74,75,76,78},{48,0,2,5,7,9,10,11,12,13,14,15,17,18,19,20,22,23,24,25,26,27,31,32,34,36,37,39,41,44,48,51,52,53,56,57,58,59,62,64,65,68,69,70,73,74,75,76,78},{45,0,2,5,7,9,10,11,12,13,14,15,16,18,19,20,21,23,24,25,26,27,31,32,34,36,37,39,41,44,51,52,53,56,57,58,59,62,65,67,69,70,74,75,76,78},{45,0,2,5,7,9,10,11,12,13,14,15,16,17,19,20,21,22,24,25,26,27,31,32,34,36,37,39,41,44,47,51,52,53,56,57,58,59,64,67,68,70,73,75,76,78},{48,0,2,5,7,9,10,11,12,13,14,15,16,17,18,20,21,22,23,25,26,27,31,32,34,36,37,39,41,44,47,48,51,52,53,56,57,58,59,62,64,65,67,68,69,73,74,76,78},{46,0,2,5,7,9,10,11,12,13,14,15,16,17,18,19,21,22,23,24,26,27,31,32,34,36,37,39,41,44,47,48,52,53,56,57,58,59,62,65,68,69,70,73,74,75,78},{46,0,2,5,7,9,10,11,12,13,14,15,16,17,18,19,20,22,23,24,25,27,31,32,34,36,37,39,41,44,47,48,53,56,57,58,59,62,64,67,69,70,73,74,75,76,78},{45,0,2,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,23,24,25,26,31,32,34,36,37,39,41,44,47,48,51,56,57,58,59,62,64,65,67,68,70,74,75,76},{47,0,2,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,24,25,26,27,31,32,34,36,37,39,41,44,47,48,51,52,56,57,58,59,62,64,65,68,69,73,75,76,78},{49,0,2,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,25,26,27,31,32,34,36,37,39,41,44,47,48,51,52,53,56,57,58,59,62,64,65,67,69,70,73,74,76,78},{48,0,2,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,26,27,31,32,34,36,37,39,41,44,47,48,51,52,53,57,58,59,62,64,65,67,68,70,73,74,75,78},{46,0,2,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,27,32,34,36,37,39,41,44,47,48,51,52,53,58,59,62,64,65,67,68,69,74,75,76,78},{45,2,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,31,34,36,37,39,41,44,47,48,51,52,53,56,59,62,64,65,67,68,69,70,73,75,76},{49,0,2,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,31,32,34,36,37,39,41,44,47,48,51,52,53,56,57,62,64,65,67,68,69,70,73,74,76,78},{47,0,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,31,32,36,37,39,41,44,47,48,51,52,53,56,57,58,62,64,65,67,68,69,70,74,75,78},{51,0,2,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,31,32,34,36,37,39,41,44,47,48,51,52,53,56,57,58,59,62,64,65,67,68,69,70,73,75,76,78},{47,0,2,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,32,34,37,39,41,44,47,48,51,52,53,56,57,58,59,64,65,67,68,69,70,73,74,76},{46,2,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,31,34,36,39,41,44,47,48,51,52,53,56,57,58,59,64,65,67,68,69,70,73,74,75,78},{51,0,2,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,31,32,34,36,37,39,41,44,47,48,51,52,53,56,57,58,59,62,65,67,68,69,70,73,74,75,76,78},{0},{51,0,2,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,31,32,34,36,37,39,41,44,47,48,51,52,53,56,57,58,59,62,64,67,68,69,70,73,74,75,76,78},{47,2,5,7,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,31,32,34,37,39,44,47,48,51,52,53,56,57,58,59,62,64,65,68,69,70,73,74,75,76,78},{47,0,2,7,9,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,31,32,34,36,39,41,44,47,48,51,52,53,56,57,58,59,62,64,65,69,70,73,74,75,76,78},{48,0,5,7,9,10,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,31,32,34,36,37,39,41,44,47,48,51,52,53,56,57,58,59,62,64,65,67,70,73,74,75,76,78},{45,2,5,9,10,11,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,31,32,34,36,37,41,47,48,51,52,53,56,57,58,59,62,64,65,67,68,73,74,75,76,78},{50,0,2,5,7,9,10,11,12,14,15,16,17,18,19,20,21,22,23,24,25,26,27,31,32,34,36,37,39,41,44,47,48,51,52,53,56,57,58,59,62,64,65,67,68,69,73,74,75,76,78},{47,0,7,10,11,12,13,15,16,17,18,19,20,21,22,23,24,25,26,27,31,32,34,36,37,39,44,47,48,51,52,53,56,57,58,59,62,64,65,67,68,69,70,73,74,75,76,78},{48,0,2,5,7,9,11,12,13,14,16,17,18,19,20,21,22,23,24,25,26,27,31,32,34,36,37,39,41,44,48,51,52,53,56,57,58,59,62,64,65,67,68,69,70,74,75,76,78},{46,0,2,5,9,10,12,13,14,15,17,18,19,20,21,22,23,24,25,26,27,31,32,34,36,37,39,41,44,47,51,52,53,56,57,58,59,62,64,65,67,68,69,70,75,76,78},{46,0,2,7,9,10,11,13,14,15,16,18,19,20,21,22,23,24,25,26,27,31,32,34,36,37,39,41,47,48,51,52,53,56,57,58,59,62,64,65,67,68,69,70,73,76,78},{47,0,2,5,7,10,11,12,14,15,16,17,19,20,21,22,23,24,25,26,27,31,32,34,36,37,39,41,44,47,48,51,52,53,56,57,58,59,62,64,65,67,68,69,70,73,74,78},{46,0,2,5,9,11,12,13,15,16,17,18,20,21,22,23,24,25,26,27,31,32,34,36,37,39,41,44,47,48,52,53,56,57,58,59,62,64,65,67,68,69,70,73,74,75,78},{46,0,2,5,7,9,10,12,13,14,16,17,18,19,21,22,23,24,25,26,27,31,32,34,36,37,39,41,44,48,51,53,56,57,58,59,62,64,65,67,68,69,70,73,74,75,76},{45,0,2,5,7,10,11,13,14,15,17,18,19,20,22,23,24,25,26,27,31,32,34,36,37,39,41,44,47,51,52,56,57,58,59,62,64,65,67,68,69,70,73,74,75,76},{48,0,2,5,7,9,11,12,14,15,16,18,19,20,21,23,24,25,26,27,31,32,34,36,37,39,41,44,47,48,51,52,53,56,57,58,59,62,64,65,67,68,69,70,73,74,75,76,78},{48,0,2,5,7,9,10,12,13,15,16,17,19,20,21,22,24,25,26,27,31,32,34,36,37,39,41,44,47,48,51,52,53,56,57,58,59,62,64,65,67,68,69,70,73,74,75,76,78},{46,0,2,5,7,9,10,11,13,14,16,17,18,20,21,22,23,25,26,27,31,32,34,36,37,39,41,44,47,48,52,53,57,58,59,62,64,65,67,68,69,70,73,74,75,76,78},{45,2,5,7,9,10,11,12,14,15,17,18,19,21,22,23,24,26,27,31,32,34,36,37,39,41,44,47,48,51,53,56,58,59,62,64,65,67,68,69,70,73,74,75,76,78},{45,2,5,7,9,10,11,12,13,15,16,18,19,20,22,23,24,25,27,31,32,34,36,37,39,41,44,47,48,51,52,56,57,59,62,64,65,67,68,69,70,73,74,75,76,78},{46,0,5,7,9,10,11,12,13,14,16,17,19,20,21,23,24,25,26,31,32,34,36,37,39,41,44,47,48,51,52,53,56,57,58,62,64,65,67,68,69,70,73,74,75,76,78},{48,0,5,7,9,10,11,12,13,14,15,17,18,20,21,22,24,25,26,27,31,32,34,36,37,39,41,44,47,48,51,52,53,56,57,58,59,62,64,65,67,68,69,70,73,74,75,76,78},{48,0,2,5,7,9,10,11,12,13,14,15,16,18,19,21,22,23,25,26,27,31,32,34,36,37,39,41,44,47,48,51,52,53,57,58,59,62,64,65,67,68,69,70,73,74,75,76,78},{46,0,2,7,9,10,11,12,13,14,15,16,17,19,20,22,23,24,26,27,31,32,34,36,37,39,41,44,47,48,51,52,53,56,58,59,64,65,67,68,69,70,73,74,75,76,78},{46,0,2,7,9,10,11,12,13,14,15,16,17,18,20,21,23,24,25,27,32,34,36,37,39,41,44,47,48,51,52,53,56,57,59,62,64,65,67,68,69,70,73,74,75,76,78},{45,0,2,5,9,10,11,12,13,14,15,16,17,18,19,21,22,24,25,26,31,34,36,37,39,41,44,47,48,51,52,53,56,57,58,62,65,67,68,69,70,73,74,75,76,78},{48,0,2,5,9,10,11,12,13,14,15,16,17,18,19,20,22,23,25,26,27,31,32,34,36,37,39,41,44,47,48,51,52,53,56,57,58,59,62,64,67,68,69,70,73,74,75,76,78},{48,0,2,5,7,10,11,12,13,14,15,16,17,18,19,20,21,23,24,26,27,31,32,36,37,39,41,44,47,48,51,52,53,56,57,58,59,62,64,65,67,68,69,70,73,74,75,76,78},{46,0,2,5,7,11,12,13,14,15,16,17,18,19,20,21,22,24,25,27,31,32,34,36,37,39,41,44,47,48,51,52,53,56,57,58,59,64,65,68,69,70,73,74,75,76,78},{45,0,2,5,7,9,12,13,14,15,16,17,18,19,20,21,22,23,25,26,32,34,37,39,41,44,47,48,51,52,53,56,57,58,59,62,64,65,67,69,70,73,74,75,76,78},{45,0,2,5,7,9,10,13,14,15,16,17,18,19,20,21,22,23,24,26,27,31,34,36,39,41,44,47,48,51,52,53,56,57,58,59,62,65,67,68,70,73,74,75,76,78},{47,0,2,5,7,9,10,11,14,15,16,17,18,19,20,21,22,23,24,25,27,31,32,34,36,37,39,41,44,47,48,51,52,53,56,57,58,59,62,64,67,68,69,73,74,75,76,78},{47,0,2,5,7,9,10,11,12,15,16,17,18,19,20,21,22,23,24,25,26,31,32,36,37,41,44,47,48,51,52,53,56,57,58,59,62,64,65,67,68,69,70,73,74,75,76,78},{48,0,2,5,7,9,10,11,12,13,16,17,18,19,20,21,22,23,24,25,26,27,32,34,36,37,39,41,44,47,48,51,52,53,56,57,58,59,62,64,65,68,69,70,73,74,75,76,78},{45,0,2,5,7,9,10,11,12,13,14,17,18,19,20,21,22,23,24,25,26,27,31,34,37,39,44,47,48,51,52,53,56,57,58,59,62,64,65,67,69,70,74,75,76,78},{47,0,2,5,7,9,10,11,12,13,14,15,18,19,20,21,22,23,24,25,26,27,31,32,34,36,39,41,44,47,48,51,52,53,56,57,58,59,62,64,65,67,68,70,73,75,76,78},{46,0,2,5,7,9,10,11,12,13,14,15,16,19,20,21,22,23,24,25,26,27,32,36,37,39,41,44,47,48,51,52,53,56,57,58,59,62,64,65,67,68,69,73,74,76,78},{46,0,2,5,7,9,10,11,12,13,14,15,16,17,20,21,22,23,24,25,26,27,31,34,36,37,41,47,48,51,52,53,56,57,58,59,62,64,65,67,68,69,70,73,74,75,78},{49,0,2,5,7,9,10,11,12,13,14,15,16,17,18,21,22,23,24,25,26,27,31,32,34,37,39,41,44,47,48,51,52,53,56,57,58,59,62,64,65,67,68,69,70,73,74,75,76,78},{45,0,2,5,7,9,10,11,12,13,14,15,16,17,18,19,22,23,24,25,26,27,31,32,36,39,44,47,48,51,52,53,56,57,58,59,62,64,65,67,68,69,70,74,75,76},{48,0,2,5,7,9,10,11,12,13,14,15,16,17,18,19,20,23,24,25,26,27,31,32,34,36,37,39,41,44,48,51,52,53,56,57,58,59,62,64,65,67,68,69,70,73,75,76,78},{46,0,2,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,24,25,26,27,31,32,34,37,41,44,47,51,52,53,56,57,58,59,62,64,65,67,68,69,70,73,74,76,78},{47,0,2,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,25,26,27,31,32,34,36,39,41,47,48,51,52,53,56,57,58,59,62,64,65,67,68,69,70,73,74,75,78},{49,0,2,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,26,27,31,32,34,36,37,39,44,47,48,51,52,53,56,57,58,59,62,64,65,67,68,69,70,73,74,75,76,78},{46,2,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,27,31,32,34,36,37,41,44,47,48,52,53,56,57,58,59,62,64,65,67,68,69,70,73,74,75,76},{48,0,2,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,31,32,34,36,37,39,41,44,48,51,53,56,57,58,59,62,64,65,67,68,69,70,73,74,75,76,78},{46,0,5,7,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,31,32,34,36,37,39,47,51,52,56,57,58,59,62,64,65,67,68,69,70,73,74,75,76,78}};
mask H0=H,U0=U;auto v=valid[p[0]];for(int u=1;u<=v[0];u++){int z=v[u];H=H0;U=U0;
int w=m(z-55),e=m(z+5-71);
for(int i=0;i<3;i++){w=m(p[w]-29);e=q[m(e+39)];}
if(m(w-5-11)!=e)continue;
int r48=z;if(U>>r48&1){continue;}U|=bit(r48);
{int h=m(r48-3);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r48-42);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r48-45);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r48-3);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r48-29);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r64=m(m(r48-45)+50);if(U>>r64&1){continue;}U|=bit(r64);
{int h=m(r64-54);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r64-59);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r64-60)]-7);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r64-33);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r64-47);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r64-50);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r64-71)]-30);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r64!=m(m(r48-42)+47)){continue;}
if(r64!=m(m(r48-45)+50)){continue;}
if(r64!=m(m(r48-42)+47)){continue;}
int r62=m(q[m(m(r64-54)+23)]+60);if(U>>r62&1){continue;}U|=bit(r62);
{int h=m(r62-4);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r62-13);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r62-60)]-23);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r62-60)]-28);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r62-60)]-38);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r62-4);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r62-13);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r62!=m(q[m(m(r64-59)+28)]+60)){continue;}
if(r62!=m(q[m(m(r64-54)+23)]+60)){continue;}
int r26=m(q[m(m(r64-54)+22)]+71);if(U>>r26&1){continue;}U|=bit(r26);
{int h=m(r26-34);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r26-51);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r26-60);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r26-71)]-22);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r26-71)]-40);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r42=m(q[m(m(r26-51)+19)]+71);if(U>>r42&1){continue;}U|=bit(r42);
{int h=m(r42-10);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r42-43);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r42-10);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r42-71)]-2);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r42-71)]-19);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r42!=m(q[m(m(r26-34)+2)]+71)){continue;}
int r29=m(m(r42-43)+48);if(U>>r29&1){continue;}U|=bit(r29);
{int h=m(r29-7);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r29-21);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r29-25);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r29-7);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r29-21);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r29-48);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r21=m(m(p[m(r64-60)]-7)+38);if(U>>r21&1){continue;}U|=bit(r21);
{int h=m(r21-30);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r21-38);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r21-60)]-15);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r21-69);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r13=m(m(p[m(r21-60)]-15)+46);if(U>>r13&1){continue;}U|=bit(r13);
{int h=m(r13-5);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r13-22);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r13-46);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r13-60)]-13);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r13-60)]-17);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r13-5);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r13-22);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r13-46);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r13-55);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r44=m(m(r13-55)+50);if(U>>r44&1){continue;}U|=bit(r44);
{int h=m(r44-41);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r44-50);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r44-60)]-34);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r44-71)]-33);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r13!=m(m(r44-41)+46)){continue;}
if(r13!=m(m(r44-50)+55)){continue;}
if(r13!=m(m(r44-41)+46)){continue;}
int r19=m(m(p[m(r13-60)]-17)+48);if(U>>r19&1){continue;}U|=bit(r19);
{int h=m(r19-31);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r19-44);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r19-48);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r19-41);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r13!=m(q[m(m(r19-44)+13)]+60)){continue;}
if(r13!=m(q[m(m(r19-48)+17)]+60)){continue;}
if(r13!=m(q[m(m(r19-44)+13)]+60)){continue;}
int r49=m(m(r19-48)+53);if(U>>r49&1){continue;}U|=bit(r49);
{int h=m(r49-23);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r49-49);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r49-23);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r49-36);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r49-49);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r49-53);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r49!=m(m(r19-44)+49)){continue;}
if(r49!=m(m(r19-48)+53)){continue;}
if(r49!=m(m(r19-44)+49)){continue;}
if(r49!=m(m(r19-31)+36)){continue;}
int r72=m(q[m(m(r44-50)+18)]+71);if(U>>r72&1){continue;}U|=bit(r72);
{int h=m(r72-58);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r72-60)]-32);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r72-71)]-9);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r72-71)]-18);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r72!=m(q[m(m(r44-41)+9)]+71)){continue;}
if(r72!=m(q[m(m(r13-55)+18)]+71)){continue;}
if(r72!=m(q[m(m(r13-46)+9)]+71)){continue;}
int r57=m(q[m(m(r48-45)+13)]+71);if(U>>r57&1){continue;}U|=bit(r57);
{int h=m(p[m(r57-60)]-21);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r57-34);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r57-71)]-10);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r57-71)]-13);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r57!=m(q[m(m(r48-42)+10)]+71)){continue;}
if(r57!=m(q[m(m(r64-50)+13)]+71)){continue;}
if(r57!=m(q[m(m(r64-47)+10)]+71)){continue;}
int r24=m(m(r64-54)+59);if(U>>r24&1){continue;}U|=bit(r24);
{int h=m(r24-8);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r24-8);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r24-59);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r16=m(m(r26-51)+56);if(U>>r16&1){continue;}U|=bit(r16);
{int h=m(r16-39);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r16-56);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r16-71)]-32);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r42!=m(q[m(m(r16-56)+19)]+71)){continue;}
if(r42!=m(q[m(m(r16-39)+2)]+71)){continue;}
if(r16!=m(m(r26-34)+39)){continue;}
if(r16!=m(m(r26-51)+56)){continue;}
if(r16!=m(m(r26-34)+39)){continue;}
int r20=m(m(r19-41)+36);if(U>>r20&1){continue;}U|=bit(r20);
{int h=m(r20-36);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r20-71)]-11);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r20-71)]-36);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r20!=m(q[m(m(r42-43)+11)]+71)){continue;}
int r9=m(q[m(m(r49-49)+18)]+60);if(U>>r9&1){continue;}U|=bit(r9);
{int h=m(p[m(r9-60)]-18);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r9-60)]-39);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r9-28);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r23=m(q[m(m(r19-48)+16)]+71);if(U>>r23&1){continue;}U|=bit(r23);
{int h=m(p[m(r23-60)]-2);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r23-71)]-12);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r23-71)]-16);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r23!=m(q[m(m(r19-44)+12)]+71)){continue;}
if(r23!=m(q[m(m(p[m(r13-60)]-17)+16)]+71)){continue;}
if(r23!=m(q[m(m(p[m(r13-60)]-13)+12)]+71)){continue;}
if(r23!=m(q[m(m(r49-53)+16)]+71)){continue;}
if(r23!=m(q[m(m(r49-49)+12)]+71)){continue;}
int r25=m(m(p[m(r23-60)]-2)+33);if(U>>r25&1){continue;}U|=bit(r25);
{int h=m(r25-33);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r25-60)]-6);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r25-71)]-29);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r25-71)]-38);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r77=m(q[m(m(r25-33)+1)]+71);if(U>>r77&1){continue;}U|=bit(r77);
{int h=m(r77-53);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r77-61);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r77-71)]-1);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r77-71)]-28);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r34=m(q[m(m(r77-53)+22)]+60);if(U>>r34&1){continue;}U|=bit(r34);
{int h=m(p[m(r34-60)]-22);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r34-60)]-40);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r34-66);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r34-71)]-45);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r45=m(m(r77-53)+58);if(U>>r45&1){continue;}U|=bit(r45);
{int h=m(r45-58);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r45-71)]-27);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r45-71)]-41);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r14=m(m(p[m(r25-60)]-6)+37);if(U>>r14&1){continue;}U|=bit(r14);
{int h=m(r14-15);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r14-37);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r14-15);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r47=m(m(r14-37)+42);if(U>>r47&1){continue;}U|=bit(r47);
{int h=m(r47-40);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r47-47);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r47-42);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r6=m(m(r47-47)+52);if(U>>r6&1){continue;}U|=bit(r6);
{int h=m(p[m(r6-60)]-4);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r6-45);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r6-52);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r6!=m(m(r47-40)+45)){continue;}
if(r6!=m(m(r47-47)+52)){continue;}
if(r6!=m(m(r47-40)+45)){continue;}
int r54=m(m(p[m(r6-60)]-4)+35);if(U>>r54&1){continue;}U|=bit(r54);
{int h=m(r54-35);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r54-67);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r54-71)]-26);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r54-71)]-34);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r68=m(q[m(m(r47-47)+16)]+60);if(U>>r68&1){continue;}U|=bit(r68);
{int h=m(p[m(r68-60)]-9);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r68-60)]-16);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r68-60)]-37);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r68!=m(q[m(m(r47-40)+9)]+60)){continue;}
if(r68!=m(q[m(m(r47-47)+16)]+60)){continue;}
if(r68!=m(q[m(m(r47-40)+9)]+60)){continue;}
int r30=m(q[m(m(r20-36)+4)]+71);if(U>>r30&1){continue;}U|=bit(r30);
{int h=m(r30-27);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r30-60)]-0);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r30-71)]-4);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r52=m(m(r64-33)+27);if(U>>r52&1){continue;}U|=bit(r52);
{int h=m(r52-28);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r52-27);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r43=m(m(r26-60)+55);if(U>>r43&1){continue;}U|=bit(r43);
{int h=m(r43-55);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r43-60)]-36);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r78=m(q[m(m(r43-55)+23)]+71);if(U>>r78&1){continue;}U|=bit(r78);
{int h=m(r78-19);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r78-19);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r78-37);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r78-71)]-23);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r63=m(m(r13-46)+51);if(U>>r63&1){continue;}U|=bit(r63);
{int h=m(r63-51);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r63-71)]-37);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r40=m(m(r21-38)+43);if(U>>r40&1){continue;}U|=bit(r40);
{int h=m(r40-35);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r40-43);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r40!=m(m(r21-38)+43)){continue;}
if(r40!=m(m(r21-30)+35)){continue;}
int r3=m(m(r25-33)+38);if(U>>r3&1){continue;}U|=bit(r3);
{int h=m(r3-38);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r3-71)]-21);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r3!=m(q[m(m(r77-53)+21)]+71)){continue;}
int r0=m(m(r78-37)+32);if(U>>r0&1){continue;}U|=bit(r0);
{int h=m(r0-32);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r0-71)]-6);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r0!=m(q[m(m(r21-38)+6)]+71)){continue;}
int r66=m(q[m(m(r0-32)+0)]+71);if(U>>r66&1){continue;}U|=bit(r66);
{int h=m(r66-1);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r66-12);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r66-1);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r66-12);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r66-30);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r66-71)]-0);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r67=m(q[m(m(r26-51)+20)]+60);if(U>>r67&1){continue;}U|=bit(r67);
{int h=m(p[m(r67-60)]-3);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r67-60)]-20);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r42!=m(q[m(m(p[m(r67-60)]-20)+19)]+71)){continue;}
if(r42!=m(q[m(m(p[m(r67-60)]-3)+2)]+71)){continue;}
if(r67!=m(q[m(m(r26-34)+3)]+60)){continue;}
if(r67!=m(q[m(m(r26-51)+20)]+60)){continue;}
if(r67!=m(q[m(m(r26-34)+3)]+60)){continue;}
int r46=m(q[m(m(r44-50)+19)]+60);if(U>>r46&1){continue;}U|=bit(r46);
{int h=m(p[m(r46-60)]-10);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r46-60)]-19);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r72!=m(q[m(m(p[m(r46-60)]-19)+18)]+71)){continue;}
if(r72!=m(q[m(m(p[m(r46-60)]-10)+9)]+71)){continue;}
if(r46!=m(q[m(m(r44-41)+10)]+60)){continue;}
if(r46!=m(q[m(m(r44-50)+19)]+60)){continue;}
if(r46!=m(q[m(m(r44-41)+10)]+60)){continue;}
int r18=m(q[m(m(r49-49)+17)]+71);if(U>>r18&1){continue;}U|=bit(r18);
{int h=m(p[m(r18-60)]-41);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r18-71)]-17);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r41=m(q[m(m(r47-47)+15)]+71);if(U>>r41&1){continue;}U|=bit(r41);
{int h=m(p[m(r41-71)]-8);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r41-71)]-15);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r41!=m(q[m(m(r47-40)+8)]+71)){continue;}
if(r41!=m(q[m(m(p[m(r68-60)]-16)+15)]+71)){continue;}
if(r41!=m(q[m(m(p[m(r68-60)]-9)+8)]+71)){continue;}
if(r41!=m(q[m(m(r6-52)+15)]+71)){continue;}
if(r41!=m(q[m(m(r6-45)+8)]+71)){continue;}
int r65=m(q[m(m(r13-46)+14)]+71);if(U>>r65&1){continue;}U|=bit(r65);
{int h=m(p[m(r65-60)]-31);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r65-71)]-14);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r17=m(q[m(m(r48-45)+14)]+60);if(U>>r17&1){continue;}U|=bit(r17);
{int h=m(p[m(r17-60)]-11);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r17-60)]-14);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r57!=m(q[m(m(p[m(r17-60)]-14)+13)]+71)){continue;}
if(r57!=m(q[m(m(p[m(r17-60)]-11)+10)]+71)){continue;}
if(r17!=m(q[m(m(r48-42)+11)]+60)){continue;}
if(r17!=m(q[m(m(r48-45)+14)]+60)){continue;}
if(r17!=m(q[m(m(r48-42)+11)]+60)){continue;}
int r36=m(q[m(m(r42-43)+12)]+60);if(U>>r36&1){continue;}U|=bit(r36);
{int h=m(p[m(r36-60)]-12);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r36-0);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r22=m(q[m(m(r14-37)+5)]+71);if(U>>r22&1){continue;}U|=bit(r22);
{int h=m(r22-32);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r22-71)]-5);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r37=m(q[m(m(r54-35)+3)]+71);if(U>>r37&1){continue;}U|=bit(r37);
{int h=m(p[m(r37-60)]-33);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r37-71)]-3);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r73=m(q[m(m(r0-32)+1)]+60);if(U>>r73&1){continue;}U|=bit(r73);
{int h=m(p[m(r73-60)]-1);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r73-60)]-27);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r79=m(m(r77-61)+56);if(U>>r79&1){continue;}U|=bit(r79);
{int h=m(r79-56);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r15=m(q[m(m(r79-56)+25)]+60);if(U>>r15&1){continue;}U|=bit(r15);
{int h=m(r15-18);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r15-60)]-25);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r15-18);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r15-70);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r8=m(q[m(m(r79-56)+24)]+71);if(U>>r8&1){continue;}U|=bit(r8);
{int h=m(r8-17);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r8-17);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r8-71)]-24);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r59=m(m(p[m(r57-60)]-21)+52);if(U>>r59&1){continue;}U|=bit(r59);
{int h=m(r59-52);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r10=m(m(r59-52)+57);if(U>>r10&1){continue;}U|=bit(r10);
{int h=m(p[m(r10-60)]-26);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r10-60)]-35);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r10-57);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r10-62);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r5=m(q[m(m(r59-52)+20)]+71);if(U>>r5&1){continue;}U|=bit(r5);
{int h=m(r5-2);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(r5-2);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r5-71)]-20);if(!h||h==p[0]){continue;}H|=bit(h);}
{int h=m(p[m(r5-71)]-25);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(r5!=m(q[m(m(r10-62)+25)]+71)){continue;}
if(r5!=m(q[m(m(r10-57)+20)]+71)){continue;}
int r31=m(m(r49-49)+54);if(U>>r31&1){continue;}U|=bit(r31);
{int h=m(r31-54);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r56=m(m(r54-35)+40);if(U>>r56&1){continue;}U|=bit(r56);
{int h=m(r56-40);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r82=m(q[m(m(r43-55)+24)]+60);if(U>>r82&1){continue;}U|=bit(r82);
{int h=m(p[m(r82-60)]-24);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
int r33=m(q[m(m(r20-36)+5)]+60);if(U>>r33&1){continue;}U|=bit(r33);
{int h=m(p[m(r33-60)]-5);if(!h||h==p[0]){continue;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){continue;}
if(pop(H)<=37)return true;
}
return false;}
bool f6(int*p,int*q){mask H=1,U=0;if(!p[0])return false;
int r30=61;if(U>>r30&1){return false;}U|=bit(r30);
{int h=m(r30-27);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r30-63)]-12);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r60=63;if(U>>r60&1){return false;}U|=bit(r60);
{int h=m(p[m(r60-63)]-51);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r20=m(m(p[m(r30-63)]-12)+36);if(U>>r20&1){return false;}U|=bit(r20);
{int h=m(r20-36);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r20-63)]-19);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r20-63)]-44);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r42=m(m(p[m(r20-63)]-19)+43);if(U>>r42&1){return false;}U|=bit(r42);
{int h=m(r42-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r42-43);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r42-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r42-63)]-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r42-63)]-27);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r29=m(m(r42-43)+48);if(U>>r29&1){return false;}U|=bit(r29);
{int h=m(r29-7);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-25);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-7);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-48);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r26=m(m(p[m(r42-63)]-27)+51);if(U>>r26&1){return false;}U|=bit(r26);
{int h=m(r26-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r26-51);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r26-60);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r26-63)]-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r26-63)]-48);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
if(r42!=m(q[m(m(r26-34)+10)]+63)){return false;}
int r64=m(m(p[m(r26-63)]-30)+54);if(U>>r64&1){return false;}U|=bit(r64);
{int h=m(r64-54);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-59);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r64-61)]-6);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-47);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-50);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r64-63)]-38);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r48=m(m(r64-50)+45);if(U>>r48&1){return false;}U|=bit(r48);
{int h=m(r48-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-42);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-45);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-29);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r64!=m(m(r48-42)+47)){return false;}
if(r64!=m(m(r48-45)+50)){return false;}
if(r64!=m(m(r48-42)+47)){return false;}
int r62=m(q[m(m(r64-54)+22)]+61);if(U>>r62&1){return false;}U|=bit(r62);
{int h=m(r62-4);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r62-13);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r62-61)]-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r62-61)]-27);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r62-61)]-37);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r62-4);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r62-13);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r62!=m(q[m(m(r64-59)+27)]+61)){return false;}
if(r62!=m(q[m(m(r64-54)+22)]+61)){return false;}
int r21=m(m(p[m(r64-61)]-6)+38);if(U>>r21&1){return false;}U|=bit(r21);
{int h=m(r21-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r21-38);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r21-61)]-14);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r21-63)]-5);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r13=m(m(p[m(r21-61)]-14)+46);if(U>>r13&1){return false;}U|=bit(r13);
{int h=m(r13-5);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-46);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r13-61)]-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r13-61)]-16);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-5);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-46);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-55);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r44=m(m(r13-55)+50);if(U>>r44&1){return false;}U|=bit(r44);
{int h=m(r44-41);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r44-50);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r44-61)]-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r44-63)]-41);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r13!=m(m(r44-41)+46)){return false;}
if(r13!=m(m(r44-50)+55)){return false;}
if(r13!=m(m(r44-41)+46)){return false;}
int r19=m(m(p[m(r13-61)]-16)+48);if(U>>r19&1){return false;}U|=bit(r19);
{int h=m(r19-31);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r19-44);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r19-48);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r19-41);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r13!=m(q[m(m(r19-44)+12)]+61)){return false;}
if(r13!=m(q[m(m(r19-48)+16)]+61)){return false;}
if(r13!=m(q[m(m(r19-44)+12)]+61)){return false;}
if(r19!=m(m(r20-36)+41)){return false;}
int r49=m(m(r19-48)+53);if(U>>r49&1){return false;}U|=bit(r49);
{int h=m(r49-23);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-49);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-23);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-36);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-49);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-53);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r49!=m(m(r19-44)+49)){return false;}
if(r49!=m(m(r19-48)+53)){return false;}
if(r49!=m(m(r19-44)+49)){return false;}
if(r49!=m(m(r19-31)+36)){return false;}
int r72=m(q[m(m(r44-50)+26)]+63);if(U>>r72&1){return false;}U|=bit(r72);
{int h=m(r72-58);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r72-61)]-31);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r72-63)]-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r72-63)]-26);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r72!=m(q[m(m(r44-41)+17)]+63)){return false;}
if(r72!=m(q[m(m(r13-55)+26)]+63)){return false;}
if(r72!=m(q[m(m(r13-46)+17)]+63)){return false;}
int r57=m(q[m(m(r48-45)+21)]+63);if(U>>r57&1){return false;}U|=bit(r57);
{int h=m(p[m(r57-61)]-20);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r57-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r57-63)]-18);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r57-63)]-21);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r57!=m(q[m(m(r48-42)+18)]+63)){return false;}
if(r57!=m(q[m(m(r64-50)+21)]+63)){return false;}
if(r57!=m(q[m(m(r64-47)+18)]+63)){return false;}
int r24=m(m(r64-54)+59);if(U>>r24&1){return false;}U|=bit(r24);
{int h=m(r24-8);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r24-8);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r24-59);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r16=m(m(r26-51)+56);if(U>>r16&1){return false;}U|=bit(r16);
{int h=m(r16-39);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r16-56);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r16-63)]-40);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r42!=m(q[m(m(r16-56)+27)]+63)){return false;}
if(r42!=m(q[m(m(r16-39)+10)]+63)){return false;}
if(r16!=m(m(r26-34)+39)){return false;}
if(r16!=m(m(r26-51)+56)){return false;}
if(r16!=m(m(r26-34)+39)){return false;}
int r9=m(q[m(m(r49-49)+17)]+61);if(U>>r9&1){return false;}U|=bit(r9);
{int h=m(p[m(r9-61)]-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r9-61)]-38);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r9-28);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r23=m(q[m(m(r19-48)+24)]+63);if(U>>r23&1){return false;}U|=bit(r23);
{int h=m(p[m(r23-61)]-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r23-63)]-20);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r23-63)]-24);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r23!=m(q[m(m(r19-44)+20)]+63)){return false;}
if(r23!=m(q[m(m(p[m(r13-61)]-16)+24)]+63)){return false;}
if(r23!=m(q[m(m(p[m(r13-61)]-12)+20)]+63)){return false;}
if(r23!=m(q[m(m(r49-53)+24)]+63)){return false;}
if(r23!=m(q[m(m(r49-49)+20)]+63)){return false;}
int r25=m(m(p[m(r23-61)]-1)+33);if(U>>r25&1){return false;}U|=bit(r25);
{int h=m(r25-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r25-61)]-5);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r25-63)]-37);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r25-63)]-46);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r77=m(q[m(m(r25-33)+9)]+63);if(U>>r77&1){return false;}U|=bit(r77);
{int h=m(r77-53);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r77-61);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r77-63)]-9);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r77-63)]-36);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r34=m(q[m(m(r77-53)+21)]+61);if(U>>r34&1){return false;}U|=bit(r34);
{int h=m(p[m(r34-61)]-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r34-61)]-39);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r34-63)]-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r34-63)]-53);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r45=m(m(r77-53)+58);if(U>>r45&1){return false;}U|=bit(r45);
{int h=m(r45-58);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r45-63)]-35);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r45-63)]-49);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r14=m(m(p[m(r25-61)]-5)+37);if(U>>r14&1){return false;}U|=bit(r14);
{int h=m(r14-15);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r14-37);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r14-15);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r47=m(m(r14-37)+42);if(U>>r47&1){return false;}U|=bit(r47);
{int h=m(r47-40);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r47-47);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r47-42);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r6=m(m(r47-47)+52);if(U>>r6&1){return false;}U|=bit(r6);
{int h=m(p[m(r6-61)]-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r6-45);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r6-52);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r6!=m(m(r47-40)+45)){return false;}
if(r6!=m(m(r47-47)+52)){return false;}
if(r6!=m(m(r47-40)+45)){return false;}
int r54=m(m(p[m(r6-61)]-3)+35);if(U>>r54&1){return false;}U|=bit(r54);
{int h=m(r54-35);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r54-63)]-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r54-63)]-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r54-63)]-42);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r68=m(q[m(m(r47-47)+15)]+61);if(U>>r68&1){return false;}U|=bit(r68);
{int h=m(p[m(r68-61)]-8);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r68-61)]-15);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r68-61)]-36);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r68!=m(q[m(m(r47-40)+8)]+61)){return false;}
if(r68!=m(q[m(m(r47-47)+15)]+61)){return false;}
if(r68!=m(q[m(m(r47-40)+8)]+61)){return false;}
int r52=m(m(r64-33)+27);if(U>>r52&1){return false;}U|=bit(r52);
{int h=m(r52-28);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r52-27);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r43=m(m(r26-60)+55);if(U>>r43&1){return false;}U|=bit(r43);
{int h=m(r43-55);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r43-61)]-35);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r78=m(q[m(m(r43-55)+31)]+63);if(U>>r78&1){return false;}U|=bit(r78);
{int h=m(r78-19);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r78-19);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r78-37);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r78-63)]-31);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r63=m(m(r13-46)+51);if(U>>r63&1){return false;}U|=bit(r63);
{int h=m(r63-51);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r63-63)]-45);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r40=m(m(r21-38)+43);if(U>>r40&1){return false;}U|=bit(r40);
{int h=m(r40-35);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r40-43);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r40!=m(m(r21-38)+43)){return false;}
if(r40!=m(m(r21-30)+35)){return false;}
int r3=m(m(r25-33)+38);if(U>>r3&1){return false;}U|=bit(r3);
{int h=m(r3-38);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r3-63)]-29);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r3!=m(q[m(m(r77-53)+29)]+63)){return false;}
int r0=m(m(r78-37)+32);if(U>>r0&1){return false;}U|=bit(r0);
{int h=m(r0-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r0-63)]-14);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r0!=m(q[m(m(r21-38)+14)]+63)){return false;}
int r66=m(q[m(m(r0-32)+8)]+63);if(U>>r66&1){return false;}U|=bit(r66);
{int h=m(r66-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r66-63)]-8);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r67=m(q[m(m(r26-51)+19)]+61);if(U>>r67&1){return false;}U|=bit(r67);
{int h=m(p[m(r67-61)]-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r67-61)]-19);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r42!=m(q[m(m(p[m(r67-61)]-19)+27)]+63)){return false;}
if(r42!=m(q[m(m(p[m(r67-61)]-2)+10)]+63)){return false;}
if(r67!=m(q[m(m(r26-34)+2)]+61)){return false;}
if(r67!=m(q[m(m(r26-51)+19)]+61)){return false;}
if(r67!=m(q[m(m(r26-34)+2)]+61)){return false;}
int r46=m(q[m(m(r44-50)+18)]+61);if(U>>r46&1){return false;}U|=bit(r46);
{int h=m(p[m(r46-61)]-9);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r46-61)]-18);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r72!=m(q[m(m(p[m(r46-61)]-18)+26)]+63)){return false;}
if(r72!=m(q[m(m(p[m(r46-61)]-9)+17)]+63)){return false;}
if(r46!=m(q[m(m(r44-41)+9)]+61)){return false;}
if(r46!=m(q[m(m(r44-50)+18)]+61)){return false;}
if(r46!=m(q[m(m(r44-41)+9)]+61)){return false;}
int r18=m(q[m(m(r49-49)+25)]+63);if(U>>r18&1){return false;}U|=bit(r18);
{int h=m(p[m(r18-61)]-40);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r18-63)]-25);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r41=m(q[m(m(r47-47)+23)]+63);if(U>>r41&1){return false;}U|=bit(r41);
{int h=m(p[m(r41-63)]-16);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r41-63)]-23);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r41!=m(q[m(m(r47-40)+16)]+63)){return false;}
if(r41!=m(q[m(m(p[m(r68-61)]-15)+23)]+63)){return false;}
if(r41!=m(q[m(m(p[m(r68-61)]-8)+16)]+63)){return false;}
if(r41!=m(q[m(m(r6-52)+23)]+63)){return false;}
if(r41!=m(q[m(m(r6-45)+16)]+63)){return false;}
int r65=m(q[m(m(r13-46)+22)]+63);if(U>>r65&1){return false;}U|=bit(r65);
{int h=m(p[m(r65-61)]-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r65-63)]-22);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r17=m(q[m(m(r48-45)+13)]+61);if(U>>r17&1){return false;}U|=bit(r17);
{int h=m(p[m(r17-61)]-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r17-61)]-13);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r57!=m(q[m(m(p[m(r17-61)]-13)+21)]+63)){return false;}
if(r57!=m(q[m(m(p[m(r17-61)]-10)+18)]+63)){return false;}
if(r17!=m(q[m(m(r48-42)+10)]+61)){return false;}
if(r17!=m(q[m(m(r48-45)+13)]+61)){return false;}
if(r17!=m(q[m(m(r48-42)+10)]+61)){return false;}
int r36=m(q[m(m(r42-43)+11)]+61);if(U>>r36&1){return false;}U|=bit(r36);
{int h=m(p[m(r36-61)]-11);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r36-0);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r22=m(q[m(m(r14-37)+13)]+63);if(U>>r22&1){return false;}U|=bit(r22);
{int h=m(r22-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r22-63)]-13);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r37=m(q[m(m(r54-35)+11)]+63);if(U>>r37&1){return false;}U|=bit(r37);
{int h=m(p[m(r37-61)]-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r37-63)]-11);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r73=m(q[m(m(r0-32)+0)]+61);if(U>>r73&1){return false;}U|=bit(r73);
{int h=m(p[m(r73-61)]-0);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r73-61)]-26);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r79=m(m(r77-61)+56);if(U>>r79&1){return false;}U|=bit(r79);
{int h=m(r79-56);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r15=m(q[m(m(r79-56)+24)]+61);if(U>>r15&1){return false;}U|=bit(r15);
{int h=m(r15-18);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r15-61)]-24);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r15-18);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r15-63)]-6);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r8=m(q[m(m(r79-56)+32)]+63);if(U>>r8&1){return false;}U|=bit(r8);
{int h=m(r8-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r8-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r8-63)]-32);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r59=m(m(p[m(r57-61)]-20)+52);if(U>>r59&1){return false;}U|=bit(r59);
{int h=m(r59-52);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r10=m(m(r59-52)+57);if(U>>r10&1){return false;}U|=bit(r10);
{int h=m(p[m(r10-61)]-25);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r10-61)]-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r10-57);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r10-62);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r5=m(q[m(m(r59-52)+28)]+63);if(U>>r5&1){return false;}U|=bit(r5);
{int h=m(r5-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r5-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r5-63)]-28);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r5-63)]-33);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r5!=m(q[m(m(r10-62)+33)]+63)){return false;}
if(r5!=m(q[m(m(r10-57)+28)]+63)){return false;}
int r31=m(m(r49-49)+54);if(U>>r31&1){return false;}U|=bit(r31);
{int h=m(r31-54);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r56=m(m(r54-35)+40);if(U>>r56&1){return false;}U|=bit(r56);
{int h=m(r56-40);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r82=m(q[m(m(r43-55)+23)]+61);if(U>>r82&1){return false;}U|=bit(r82);
{int h=m(p[m(r82-61)]-23);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r33=m(q[m(m(r20-36)+4)]+61);if(U>>r33&1){return false;}U|=bit(r33);
{int h=m(p[m(r33-61)]-4);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(pop(H)<=37)return true;
return false;}
bool f7(int*p,int*q){mask H=1,U=0;if(!p[0])return false;
int r30=61;if(U>>r30&1){return false;}U|=bit(r30);
{int h=m(r30-27);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r30-64)]-11);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r81=64;if(U>>r81&1){return false;}U|=bit(r81);
{int h=m(r81-16);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r81-29);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r81-61)]-7);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r81-16);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r70=m(m(p[m(r81-61)]-7)+39);if(U>>r70&1){return false;}U|=bit(r70);
{int h=m(r70-11);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r70-39);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r70-11);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r70-64)]-3);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r11=m(q[m(m(r70-39)+14)]+64);if(U>>r11&1){return false;}U|=bit(r11);
{int h=m(r11-26);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r11-61)]-29);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r11-64)]-14);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r11-64)]-46);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r80=m(m(r70-39)+44);if(U>>r80&1){return false;}U|=bit(r80);
{int h=m(r80-0);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r80-31);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r80-44);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r20=m(m(p[m(r30-64)]-11)+36);if(U>>r20&1){return false;}U|=bit(r20);
{int h=m(r20-36);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r20-64)]-18);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r20-64)]-43);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r42=m(m(p[m(r20-64)]-18)+43);if(U>>r42&1){return false;}U|=bit(r42);
{int h=m(r42-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r42-43);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r42-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r42-64)]-9);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r42-64)]-26);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r29=m(m(r42-43)+48);if(U>>r29&1){return false;}U|=bit(r29);
{int h=m(r29-7);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-25);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-7);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-48);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r26=m(m(p[m(r42-64)]-26)+51);if(U>>r26&1){return false;}U|=bit(r26);
{int h=m(r26-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r26-51);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r26-60);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r26-64)]-29);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r26-64)]-47);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
if(r42!=m(q[m(m(r26-34)+9)]+64)){return false;}
int r64=m(m(p[m(r26-64)]-29)+54);if(U>>r64&1){return false;}U|=bit(r64);
{int h=m(r64-54);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-59);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r64-61)]-6);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-47);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-50);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r64-64)]-37);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r48=m(m(r64-50)+45);if(U>>r48&1){return false;}U|=bit(r48);
{int h=m(r48-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-42);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-45);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-29);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r64!=m(m(r48-42)+47)){return false;}
if(r64!=m(m(r48-45)+50)){return false;}
if(r64!=m(m(r48-42)+47)){return false;}
int r62=m(q[m(m(r64-54)+22)]+61);if(U>>r62&1){return false;}U|=bit(r62);
{int h=m(r62-4);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r62-13);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r62-61)]-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r62-61)]-27);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r62-61)]-37);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r62-4);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r62-13);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r62!=m(q[m(m(r64-59)+27)]+61)){return false;}
if(r62!=m(q[m(m(r64-54)+22)]+61)){return false;}
int r21=m(m(p[m(r64-61)]-6)+38);if(U>>r21&1){return false;}U|=bit(r21);
{int h=m(r21-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r21-38);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r21-61)]-14);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r21-64)]-4);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r13=m(m(p[m(r21-61)]-14)+46);if(U>>r13&1){return false;}U|=bit(r13);
{int h=m(r13-5);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-46);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r13-61)]-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r13-61)]-16);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-5);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-46);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-55);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r44=m(m(r13-55)+50);if(U>>r44&1){return false;}U|=bit(r44);
{int h=m(r44-41);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r44-50);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r44-61)]-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r44-64)]-40);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r13!=m(m(r44-41)+46)){return false;}
if(r13!=m(m(r44-50)+55)){return false;}
if(r13!=m(m(r44-41)+46)){return false;}
int r19=m(m(p[m(r13-61)]-16)+48);if(U>>r19&1){return false;}U|=bit(r19);
{int h=m(r19-31);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r19-44);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r19-48);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r19-41);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r13!=m(q[m(m(r19-44)+12)]+61)){return false;}
if(r13!=m(q[m(m(r19-48)+16)]+61)){return false;}
if(r13!=m(q[m(m(r19-44)+12)]+61)){return false;}
if(r19!=m(m(r20-36)+41)){return false;}
int r49=m(m(r19-48)+53);if(U>>r49&1){return false;}U|=bit(r49);
{int h=m(r49-23);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-49);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-23);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-36);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-49);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-53);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r49!=m(m(r19-44)+49)){return false;}
if(r49!=m(m(r19-48)+53)){return false;}
if(r49!=m(m(r19-44)+49)){return false;}
if(r49!=m(m(r19-31)+36)){return false;}
int r72=m(q[m(m(r44-50)+25)]+64);if(U>>r72&1){return false;}U|=bit(r72);
{int h=m(r72-58);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r72-61)]-31);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r72-64)]-16);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r72-64)]-25);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r72!=m(q[m(m(r44-41)+16)]+64)){return false;}
if(r72!=m(q[m(m(r13-55)+25)]+64)){return false;}
if(r72!=m(q[m(m(r13-46)+16)]+64)){return false;}
int r57=m(q[m(m(r48-45)+20)]+64);if(U>>r57&1){return false;}U|=bit(r57);
{int h=m(p[m(r57-61)]-20);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r57-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r57-64)]-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r57-64)]-20);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r57!=m(q[m(m(r48-42)+17)]+64)){return false;}
if(r57!=m(q[m(m(r64-50)+20)]+64)){return false;}
if(r57!=m(q[m(m(r64-47)+17)]+64)){return false;}
int r24=m(m(r64-54)+59);if(U>>r24&1){return false;}U|=bit(r24);
{int h=m(r24-8);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r24-8);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r24-59);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r16=m(m(r26-51)+56);if(U>>r16&1){return false;}U|=bit(r16);
{int h=m(r16-39);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r16-56);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r16-64)]-39);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r42!=m(q[m(m(r16-56)+26)]+64)){return false;}
if(r42!=m(q[m(m(r16-39)+9)]+64)){return false;}
if(r16!=m(m(r26-34)+39)){return false;}
if(r16!=m(m(r26-51)+56)){return false;}
if(r16!=m(m(r26-34)+39)){return false;}
int r9=m(q[m(m(r49-49)+17)]+61);if(U>>r9&1){return false;}U|=bit(r9);
{int h=m(p[m(r9-61)]-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r9-61)]-38);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r9-28);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r23=m(q[m(m(r19-48)+23)]+64);if(U>>r23&1){return false;}U|=bit(r23);
{int h=m(p[m(r23-61)]-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r23-64)]-19);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r23-64)]-23);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r23!=m(q[m(m(r19-44)+19)]+64)){return false;}
if(r23!=m(q[m(m(p[m(r13-61)]-16)+23)]+64)){return false;}
if(r23!=m(q[m(m(p[m(r13-61)]-12)+19)]+64)){return false;}
if(r23!=m(q[m(m(r49-53)+23)]+64)){return false;}
if(r23!=m(q[m(m(r49-49)+19)]+64)){return false;}
int r25=m(m(p[m(r23-61)]-1)+33);if(U>>r25&1){return false;}U|=bit(r25);
{int h=m(r25-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r25-61)]-5);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r25-64)]-36);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r25-64)]-45);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r77=m(q[m(m(r25-33)+8)]+64);if(U>>r77&1){return false;}U|=bit(r77);
{int h=m(r77-53);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r77-61);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r77-64)]-8);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r77-64)]-35);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r34=m(q[m(m(r77-53)+21)]+61);if(U>>r34&1){return false;}U|=bit(r34);
{int h=m(p[m(r34-61)]-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r34-61)]-39);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r34-64)]-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r34-64)]-52);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r45=m(m(r77-53)+58);if(U>>r45&1){return false;}U|=bit(r45);
{int h=m(r45-58);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r45-64)]-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r45-64)]-48);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r14=m(m(p[m(r25-61)]-5)+37);if(U>>r14&1){return false;}U|=bit(r14);
{int h=m(r14-15);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r14-37);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r14-15);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r47=m(m(r14-37)+42);if(U>>r47&1){return false;}U|=bit(r47);
{int h=m(r47-40);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r47-47);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r47-42);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r6=m(m(r47-47)+52);if(U>>r6&1){return false;}U|=bit(r6);
{int h=m(p[m(r6-61)]-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r6-45);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r6-52);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r6!=m(m(r47-40)+45)){return false;}
if(r6!=m(m(r47-47)+52)){return false;}
if(r6!=m(m(r47-40)+45)){return false;}
int r54=m(m(p[m(r6-61)]-3)+35);if(U>>r54&1){return false;}U|=bit(r54);
{int h=m(r54-35);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r54-64)]-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r54-64)]-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r54-64)]-41);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r68=m(q[m(m(r47-47)+15)]+61);if(U>>r68&1){return false;}U|=bit(r68);
{int h=m(p[m(r68-61)]-8);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r68-61)]-15);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r68-61)]-36);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r68!=m(q[m(m(r47-40)+8)]+61)){return false;}
if(r68!=m(q[m(m(r47-47)+15)]+61)){return false;}
if(r68!=m(q[m(m(r47-40)+8)]+61)){return false;}
int r52=m(m(r64-33)+27);if(U>>r52&1){return false;}U|=bit(r52);
{int h=m(r52-28);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r52-27);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r43=m(m(r26-60)+55);if(U>>r43&1){return false;}U|=bit(r43);
{int h=m(r43-55);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r43-61)]-35);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r78=m(q[m(m(r43-55)+30)]+64);if(U>>r78&1){return false;}U|=bit(r78);
{int h=m(r78-19);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r78-19);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r78-37);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r78-64)]-30);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r63=m(m(r13-46)+51);if(U>>r63&1){return false;}U|=bit(r63);
{int h=m(r63-51);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r63-64)]-44);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r40=m(m(r21-38)+43);if(U>>r40&1){return false;}U|=bit(r40);
{int h=m(r40-35);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r40-43);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r40!=m(m(r21-38)+43)){return false;}
if(r40!=m(m(r21-30)+35)){return false;}
int r3=m(m(r25-33)+38);if(U>>r3&1){return false;}U|=bit(r3);
{int h=m(r3-38);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r3-64)]-28);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r3!=m(q[m(m(r77-53)+28)]+64)){return false;}
int r0=m(m(r78-37)+32);if(U>>r0&1){return false;}U|=bit(r0);
{int h=m(r0-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r0-64)]-13);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r0!=m(q[m(m(r21-38)+13)]+64)){return false;}
int r66=m(q[m(m(r0-32)+7)]+64);if(U>>r66&1){return false;}U|=bit(r66);
{int h=m(r66-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r66-64)]-7);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r67=m(q[m(m(r26-51)+19)]+61);if(U>>r67&1){return false;}U|=bit(r67);
{int h=m(p[m(r67-61)]-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r67-61)]-19);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r42!=m(q[m(m(p[m(r67-61)]-19)+26)]+64)){return false;}
if(r42!=m(q[m(m(p[m(r67-61)]-2)+9)]+64)){return false;}
if(r67!=m(q[m(m(r26-34)+2)]+61)){return false;}
if(r67!=m(q[m(m(r26-51)+19)]+61)){return false;}
if(r67!=m(q[m(m(r26-34)+2)]+61)){return false;}
int r46=m(q[m(m(r44-50)+18)]+61);if(U>>r46&1){return false;}U|=bit(r46);
{int h=m(p[m(r46-61)]-9);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r46-61)]-18);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r72!=m(q[m(m(p[m(r46-61)]-18)+25)]+64)){return false;}
if(r72!=m(q[m(m(p[m(r46-61)]-9)+16)]+64)){return false;}
if(r46!=m(q[m(m(r44-41)+9)]+61)){return false;}
if(r46!=m(q[m(m(r44-50)+18)]+61)){return false;}
if(r46!=m(q[m(m(r44-41)+9)]+61)){return false;}
int r18=m(q[m(m(r49-49)+24)]+64);if(U>>r18&1){return false;}U|=bit(r18);
{int h=m(p[m(r18-61)]-40);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r18-64)]-24);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r41=m(q[m(m(r47-47)+22)]+64);if(U>>r41&1){return false;}U|=bit(r41);
{int h=m(p[m(r41-64)]-15);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r41-64)]-22);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r41!=m(q[m(m(r47-40)+15)]+64)){return false;}
if(r41!=m(q[m(m(p[m(r68-61)]-15)+22)]+64)){return false;}
if(r41!=m(q[m(m(p[m(r68-61)]-8)+15)]+64)){return false;}
if(r41!=m(q[m(m(r6-52)+22)]+64)){return false;}
if(r41!=m(q[m(m(r6-45)+15)]+64)){return false;}
int r65=m(q[m(m(r13-46)+21)]+64);if(U>>r65&1){return false;}U|=bit(r65);
{int h=m(p[m(r65-61)]-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r65-64)]-21);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r17=m(q[m(m(r48-45)+13)]+61);if(U>>r17&1){return false;}U|=bit(r17);
{int h=m(p[m(r17-61)]-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r17-61)]-13);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r57!=m(q[m(m(p[m(r17-61)]-13)+20)]+64)){return false;}
if(r57!=m(q[m(m(p[m(r17-61)]-10)+17)]+64)){return false;}
if(r17!=m(q[m(m(r48-42)+10)]+61)){return false;}
if(r17!=m(q[m(m(r48-45)+13)]+61)){return false;}
if(r17!=m(q[m(m(r48-42)+10)]+61)){return false;}
int r36=m(q[m(m(r42-43)+11)]+61);if(U>>r36&1){return false;}U|=bit(r36);
{int h=m(p[m(r36-61)]-11);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r36-0);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r22=m(q[m(m(r14-37)+12)]+64);if(U>>r22&1){return false;}U|=bit(r22);
{int h=m(r22-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r22-64)]-12);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r37=m(q[m(m(r54-35)+10)]+64);if(U>>r37&1){return false;}U|=bit(r37);
{int h=m(p[m(r37-61)]-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r37-64)]-10);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r73=m(q[m(m(r0-32)+0)]+61);if(U>>r73&1){return false;}U|=bit(r73);
{int h=m(p[m(r73-61)]-0);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r73-61)]-26);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r79=m(m(r77-61)+56);if(U>>r79&1){return false;}U|=bit(r79);
{int h=m(r79-56);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r15=m(q[m(m(r79-56)+24)]+61);if(U>>r15&1){return false;}U|=bit(r15);
{int h=m(r15-18);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r15-61)]-24);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r15-18);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r15-64)]-5);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r8=m(q[m(m(r79-56)+31)]+64);if(U>>r8&1){return false;}U|=bit(r8);
{int h=m(r8-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r8-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r8-64)]-31);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r59=m(m(p[m(r57-61)]-20)+52);if(U>>r59&1){return false;}U|=bit(r59);
{int h=m(r59-52);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r10=m(m(r59-52)+57);if(U>>r10&1){return false;}U|=bit(r10);
{int h=m(p[m(r10-61)]-25);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r10-61)]-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r10-57);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r10-62);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r5=m(q[m(m(r59-52)+27)]+64);if(U>>r5&1){return false;}U|=bit(r5);
{int h=m(r5-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r5-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r5-64)]-27);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r5-64)]-32);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r5!=m(q[m(m(r10-62)+32)]+64)){return false;}
if(r5!=m(q[m(m(r10-57)+27)]+64)){return false;}
int r31=m(m(r49-49)+54);if(U>>r31&1){return false;}U|=bit(r31);
{int h=m(r31-54);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r56=m(m(r54-35)+40);if(U>>r56&1){return false;}U|=bit(r56);
{int h=m(r56-40);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r82=m(q[m(m(r43-55)+23)]+61);if(U>>r82&1){return false;}U|=bit(r82);
{int h=m(p[m(r82-61)]-23);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r33=m(q[m(m(r20-36)+4)]+61);if(U>>r33&1){return false;}U|=bit(r33);
{int h=m(p[m(r33-61)]-4);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(pop(H)<=37)return true;
return false;}
bool f8(int*p,int*q){mask H=1,U=0;if(!p[0])return false;
int r30=61;if(U>>r30&1){return false;}U|=bit(r30);
{int h=m(r30-27);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r30-65)]-10);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r61=65;if(U>>r61&1){return false;}U|=bit(r61);
{int h=m(r61-9);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r61-9);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r61-65)]-37);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r20=m(m(p[m(r30-65)]-10)+36);if(U>>r20&1){return false;}U|=bit(r20);
{int h=m(r20-36);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r20-65)]-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r20-65)]-42);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r42=m(m(p[m(r20-65)]-17)+43);if(U>>r42&1){return false;}U|=bit(r42);
{int h=m(r42-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r42-43);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r42-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r42-65)]-8);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r42-65)]-25);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r29=m(m(r42-43)+48);if(U>>r29&1){return false;}U|=bit(r29);
{int h=m(r29-7);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-25);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-7);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-48);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r26=m(m(p[m(r42-65)]-25)+51);if(U>>r26&1){return false;}U|=bit(r26);
{int h=m(r26-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r26-51);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r26-60);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r26-65)]-28);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r26-65)]-46);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
if(r42!=m(q[m(m(r26-34)+8)]+65)){return false;}
int r64=m(m(p[m(r26-65)]-28)+54);if(U>>r64&1){return false;}U|=bit(r64);
{int h=m(r64-54);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-59);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r64-61)]-6);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-47);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-50);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r64-65)]-36);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r48=m(m(r64-50)+45);if(U>>r48&1){return false;}U|=bit(r48);
{int h=m(r48-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-42);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-45);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-29);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r64!=m(m(r48-42)+47)){return false;}
if(r64!=m(m(r48-45)+50)){return false;}
if(r64!=m(m(r48-42)+47)){return false;}
int r62=m(q[m(m(r64-54)+22)]+61);if(U>>r62&1){return false;}U|=bit(r62);
{int h=m(r62-4);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r62-13);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r62-61)]-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r62-61)]-27);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r62-61)]-37);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r62-4);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r62-13);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r62!=m(q[m(m(r64-59)+27)]+61)){return false;}
if(r62!=m(q[m(m(r64-54)+22)]+61)){return false;}
int r21=m(m(p[m(r64-61)]-6)+38);if(U>>r21&1){return false;}U|=bit(r21);
{int h=m(r21-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r21-38);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r21-61)]-14);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r21-65)]-3);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r13=m(m(p[m(r21-61)]-14)+46);if(U>>r13&1){return false;}U|=bit(r13);
{int h=m(r13-5);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-46);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r13-61)]-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r13-61)]-16);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-5);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-46);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-55);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r44=m(m(r13-55)+50);if(U>>r44&1){return false;}U|=bit(r44);
{int h=m(r44-41);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r44-50);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r44-61)]-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r44-65)]-39);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r13!=m(m(r44-41)+46)){return false;}
if(r13!=m(m(r44-50)+55)){return false;}
if(r13!=m(m(r44-41)+46)){return false;}
int r19=m(m(p[m(r13-61)]-16)+48);if(U>>r19&1){return false;}U|=bit(r19);
{int h=m(r19-31);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r19-44);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r19-48);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r19-41);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r13!=m(q[m(m(r19-44)+12)]+61)){return false;}
if(r13!=m(q[m(m(r19-48)+16)]+61)){return false;}
if(r13!=m(q[m(m(r19-44)+12)]+61)){return false;}
if(r19!=m(m(r20-36)+41)){return false;}
int r49=m(m(r19-48)+53);if(U>>r49&1){return false;}U|=bit(r49);
{int h=m(r49-23);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-49);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-23);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-36);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-49);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-53);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r49!=m(m(r19-44)+49)){return false;}
if(r49!=m(m(r19-48)+53)){return false;}
if(r49!=m(m(r19-44)+49)){return false;}
if(r49!=m(m(r19-31)+36)){return false;}
int r72=m(q[m(m(r44-50)+24)]+65);if(U>>r72&1){return false;}U|=bit(r72);
{int h=m(r72-58);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r72-61)]-31);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r72-65)]-15);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r72-65)]-24);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r72!=m(q[m(m(r44-41)+15)]+65)){return false;}
if(r72!=m(q[m(m(r13-55)+24)]+65)){return false;}
if(r72!=m(q[m(m(r13-46)+15)]+65)){return false;}
int r57=m(q[m(m(r48-45)+19)]+65);if(U>>r57&1){return false;}U|=bit(r57);
{int h=m(p[m(r57-61)]-20);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r57-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r57-65)]-16);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r57-65)]-19);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r57!=m(q[m(m(r48-42)+16)]+65)){return false;}
if(r57!=m(q[m(m(r64-50)+19)]+65)){return false;}
if(r57!=m(q[m(m(r64-47)+16)]+65)){return false;}
int r24=m(m(r64-54)+59);if(U>>r24&1){return false;}U|=bit(r24);
{int h=m(r24-8);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r24-8);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r24-59);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r16=m(m(r26-51)+56);if(U>>r16&1){return false;}U|=bit(r16);
{int h=m(r16-39);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r16-56);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r16-65)]-38);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r42!=m(q[m(m(r16-56)+25)]+65)){return false;}
if(r42!=m(q[m(m(r16-39)+8)]+65)){return false;}
if(r16!=m(m(r26-34)+39)){return false;}
if(r16!=m(m(r26-51)+56)){return false;}
if(r16!=m(m(r26-34)+39)){return false;}
int r9=m(q[m(m(r49-49)+17)]+61);if(U>>r9&1){return false;}U|=bit(r9);
{int h=m(p[m(r9-61)]-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r9-61)]-38);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r9-28);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r23=m(q[m(m(r19-48)+22)]+65);if(U>>r23&1){return false;}U|=bit(r23);
{int h=m(p[m(r23-61)]-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r23-65)]-18);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r23-65)]-22);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r23!=m(q[m(m(r19-44)+18)]+65)){return false;}
if(r23!=m(q[m(m(p[m(r13-61)]-16)+22)]+65)){return false;}
if(r23!=m(q[m(m(p[m(r13-61)]-12)+18)]+65)){return false;}
if(r23!=m(q[m(m(r49-53)+22)]+65)){return false;}
if(r23!=m(q[m(m(r49-49)+18)]+65)){return false;}
int r25=m(m(p[m(r23-61)]-1)+33);if(U>>r25&1){return false;}U|=bit(r25);
{int h=m(r25-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r25-61)]-5);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r25-65)]-35);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r25-65)]-44);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r77=m(q[m(m(r25-33)+7)]+65);if(U>>r77&1){return false;}U|=bit(r77);
{int h=m(r77-53);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r77-61);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r77-65)]-7);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r77-65)]-34);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r34=m(q[m(m(r77-53)+21)]+61);if(U>>r34&1){return false;}U|=bit(r34);
{int h=m(p[m(r34-61)]-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r34-61)]-39);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r34-65)]-0);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r34-65)]-51);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r45=m(m(r77-53)+58);if(U>>r45&1){return false;}U|=bit(r45);
{int h=m(r45-58);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r45-65)]-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r45-65)]-47);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r14=m(m(p[m(r25-61)]-5)+37);if(U>>r14&1){return false;}U|=bit(r14);
{int h=m(r14-15);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r14-37);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r14-15);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r47=m(m(r14-37)+42);if(U>>r47&1){return false;}U|=bit(r47);
{int h=m(r47-40);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r47-47);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r47-42);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r6=m(m(r47-47)+52);if(U>>r6&1){return false;}U|=bit(r6);
{int h=m(p[m(r6-61)]-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r6-45);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r6-52);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r6!=m(m(r47-40)+45)){return false;}
if(r6!=m(m(r47-47)+52)){return false;}
if(r6!=m(m(r47-40)+45)){return false;}
int r54=m(m(p[m(r6-61)]-3)+35);if(U>>r54&1){return false;}U|=bit(r54);
{int h=m(r54-35);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r54-65)]-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r54-65)]-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r54-65)]-40);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r68=m(q[m(m(r47-47)+15)]+61);if(U>>r68&1){return false;}U|=bit(r68);
{int h=m(p[m(r68-61)]-8);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r68-61)]-15);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r68-61)]-36);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r68!=m(q[m(m(r47-40)+8)]+61)){return false;}
if(r68!=m(q[m(m(r47-47)+15)]+61)){return false;}
if(r68!=m(q[m(m(r47-40)+8)]+61)){return false;}
int r52=m(m(r64-33)+27);if(U>>r52&1){return false;}U|=bit(r52);
{int h=m(r52-28);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r52-27);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r43=m(m(r26-60)+55);if(U>>r43&1){return false;}U|=bit(r43);
{int h=m(r43-55);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r43-61)]-35);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r78=m(q[m(m(r43-55)+29)]+65);if(U>>r78&1){return false;}U|=bit(r78);
{int h=m(r78-19);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r78-19);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r78-37);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r78-65)]-29);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r63=m(m(r13-46)+51);if(U>>r63&1){return false;}U|=bit(r63);
{int h=m(r63-51);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r63-65)]-43);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r40=m(m(r21-38)+43);if(U>>r40&1){return false;}U|=bit(r40);
{int h=m(r40-35);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r40-43);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r40!=m(m(r21-38)+43)){return false;}
if(r40!=m(m(r21-30)+35)){return false;}
int r3=m(m(r25-33)+38);if(U>>r3&1){return false;}U|=bit(r3);
{int h=m(r3-38);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r3-65)]-27);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r3!=m(q[m(m(r77-53)+27)]+65)){return false;}
int r0=m(m(r78-37)+32);if(U>>r0&1){return false;}U|=bit(r0);
{int h=m(r0-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r0-65)]-12);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r0!=m(q[m(m(r21-38)+12)]+65)){return false;}
int r66=m(q[m(m(r0-32)+6)]+65);if(U>>r66&1){return false;}U|=bit(r66);
{int h=m(r66-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r66-65)]-6);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r67=m(q[m(m(r26-51)+19)]+61);if(U>>r67&1){return false;}U|=bit(r67);
{int h=m(p[m(r67-61)]-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r67-61)]-19);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r42!=m(q[m(m(p[m(r67-61)]-19)+25)]+65)){return false;}
if(r42!=m(q[m(m(p[m(r67-61)]-2)+8)]+65)){return false;}
if(r67!=m(q[m(m(r26-34)+2)]+61)){return false;}
if(r67!=m(q[m(m(r26-51)+19)]+61)){return false;}
if(r67!=m(q[m(m(r26-34)+2)]+61)){return false;}
int r46=m(q[m(m(r44-50)+18)]+61);if(U>>r46&1){return false;}U|=bit(r46);
{int h=m(p[m(r46-61)]-9);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r46-61)]-18);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r72!=m(q[m(m(p[m(r46-61)]-18)+24)]+65)){return false;}
if(r72!=m(q[m(m(p[m(r46-61)]-9)+15)]+65)){return false;}
if(r46!=m(q[m(m(r44-41)+9)]+61)){return false;}
if(r46!=m(q[m(m(r44-50)+18)]+61)){return false;}
if(r46!=m(q[m(m(r44-41)+9)]+61)){return false;}
int r18=m(q[m(m(r49-49)+23)]+65);if(U>>r18&1){return false;}U|=bit(r18);
{int h=m(p[m(r18-61)]-40);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r18-65)]-23);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r41=m(q[m(m(r47-47)+21)]+65);if(U>>r41&1){return false;}U|=bit(r41);
{int h=m(p[m(r41-65)]-14);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r41-65)]-21);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r41!=m(q[m(m(r47-40)+14)]+65)){return false;}
if(r41!=m(q[m(m(p[m(r68-61)]-15)+21)]+65)){return false;}
if(r41!=m(q[m(m(p[m(r68-61)]-8)+14)]+65)){return false;}
if(r41!=m(q[m(m(r6-52)+21)]+65)){return false;}
if(r41!=m(q[m(m(r6-45)+14)]+65)){return false;}
int r65=m(q[m(m(r13-46)+20)]+65);if(U>>r65&1){return false;}U|=bit(r65);
{int h=m(p[m(r65-61)]-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r65-65)]-20);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r17=m(q[m(m(r48-45)+13)]+61);if(U>>r17&1){return false;}U|=bit(r17);
{int h=m(p[m(r17-61)]-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r17-61)]-13);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r57!=m(q[m(m(p[m(r17-61)]-13)+19)]+65)){return false;}
if(r57!=m(q[m(m(p[m(r17-61)]-10)+16)]+65)){return false;}
if(r17!=m(q[m(m(r48-42)+10)]+61)){return false;}
if(r17!=m(q[m(m(r48-45)+13)]+61)){return false;}
if(r17!=m(q[m(m(r48-42)+10)]+61)){return false;}
int r36=m(q[m(m(r42-43)+11)]+61);if(U>>r36&1){return false;}U|=bit(r36);
{int h=m(p[m(r36-61)]-11);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r36-0);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r22=m(q[m(m(r14-37)+11)]+65);if(U>>r22&1){return false;}U|=bit(r22);
{int h=m(r22-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r22-65)]-11);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r37=m(q[m(m(r54-35)+9)]+65);if(U>>r37&1){return false;}U|=bit(r37);
{int h=m(p[m(r37-61)]-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r37-65)]-9);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r73=m(q[m(m(r0-32)+0)]+61);if(U>>r73&1){return false;}U|=bit(r73);
{int h=m(p[m(r73-61)]-0);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r73-61)]-26);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r79=m(m(r77-61)+56);if(U>>r79&1){return false;}U|=bit(r79);
{int h=m(r79-56);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r15=m(q[m(m(r79-56)+24)]+61);if(U>>r15&1){return false;}U|=bit(r15);
{int h=m(r15-18);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r15-61)]-24);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r15-18);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r15-65)]-4);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r8=m(q[m(m(r79-56)+30)]+65);if(U>>r8&1){return false;}U|=bit(r8);
{int h=m(r8-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r8-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r8-65)]-30);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r59=m(m(p[m(r57-61)]-20)+52);if(U>>r59&1){return false;}U|=bit(r59);
{int h=m(r59-52);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r10=m(m(r59-52)+57);if(U>>r10&1){return false;}U|=bit(r10);
{int h=m(p[m(r10-61)]-25);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r10-61)]-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r10-57);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r10-62);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r5=m(q[m(m(r59-52)+26)]+65);if(U>>r5&1){return false;}U|=bit(r5);
{int h=m(r5-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r5-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r5-65)]-26);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r5-65)]-31);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r5!=m(q[m(m(r10-62)+31)]+65)){return false;}
if(r5!=m(q[m(m(r10-57)+26)]+65)){return false;}
int r31=m(m(r49-49)+54);if(U>>r31&1){return false;}U|=bit(r31);
{int h=m(r31-54);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r56=m(m(r54-35)+40);if(U>>r56&1){return false;}U|=bit(r56);
{int h=m(r56-40);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r82=m(q[m(m(r43-55)+23)]+61);if(U>>r82&1){return false;}U|=bit(r82);
{int h=m(p[m(r82-61)]-23);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r33=m(q[m(m(r20-36)+4)]+61);if(U>>r33&1){return false;}U|=bit(r33);
{int h=m(p[m(r33-61)]-4);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(pop(H)<=37)return true;
return false;}
bool f9(int*p,int*q){mask H=1,U=0;if(!p[0])return false;
int r30=61;if(U>>r30&1){return false;}U|=bit(r30);
{int h=m(r30-27);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r30-67)]-8);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r54=67;if(U>>r54&1){return false;}U|=bit(r54);
{int h=m(r54-35);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r54-67)]-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r54-67)]-38);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r20=m(m(p[m(r30-67)]-8)+36);if(U>>r20&1){return false;}U|=bit(r20);
{int h=m(r20-36);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r20-67)]-15);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r20-67)]-40);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r42=m(m(p[m(r20-67)]-15)+43);if(U>>r42&1){return false;}U|=bit(r42);
{int h=m(r42-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r42-43);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r42-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r42-67)]-6);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r42-67)]-23);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r29=m(m(r42-43)+48);if(U>>r29&1){return false;}U|=bit(r29);
{int h=m(r29-7);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-25);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-7);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-48);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r26=m(m(p[m(r42-67)]-23)+51);if(U>>r26&1){return false;}U|=bit(r26);
{int h=m(r26-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r26-51);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r26-60);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r26-67)]-26);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r26-67)]-44);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
if(r42!=m(q[m(m(r26-34)+6)]+67)){return false;}
int r64=m(m(p[m(r26-67)]-26)+54);if(U>>r64&1){return false;}U|=bit(r64);
{int h=m(r64-54);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-59);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r64-61)]-6);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-47);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-50);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r64-67)]-34);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r48=m(m(r64-50)+45);if(U>>r48&1){return false;}U|=bit(r48);
{int h=m(r48-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-42);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-45);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-29);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r64!=m(m(r48-42)+47)){return false;}
if(r64!=m(m(r48-45)+50)){return false;}
if(r64!=m(m(r48-42)+47)){return false;}
int r62=m(q[m(m(r64-54)+22)]+61);if(U>>r62&1){return false;}U|=bit(r62);
{int h=m(r62-4);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r62-13);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r62-61)]-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r62-61)]-27);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r62-61)]-37);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r62-4);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r62-13);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r62!=m(q[m(m(r64-59)+27)]+61)){return false;}
if(r62!=m(q[m(m(r64-54)+22)]+61)){return false;}
int r21=m(m(p[m(r64-61)]-6)+38);if(U>>r21&1){return false;}U|=bit(r21);
{int h=m(r21-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r21-38);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r21-61)]-14);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r21-67)]-1);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r13=m(m(p[m(r21-61)]-14)+46);if(U>>r13&1){return false;}U|=bit(r13);
{int h=m(r13-5);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-46);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r13-61)]-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r13-61)]-16);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-5);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-46);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-55);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r44=m(m(r13-55)+50);if(U>>r44&1){return false;}U|=bit(r44);
{int h=m(r44-41);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r44-50);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r44-61)]-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r44-67)]-37);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r13!=m(m(r44-41)+46)){return false;}
if(r13!=m(m(r44-50)+55)){return false;}
if(r13!=m(m(r44-41)+46)){return false;}
int r19=m(m(p[m(r13-61)]-16)+48);if(U>>r19&1){return false;}U|=bit(r19);
{int h=m(r19-31);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r19-44);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r19-48);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r19-41);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r13!=m(q[m(m(r19-44)+12)]+61)){return false;}
if(r13!=m(q[m(m(r19-48)+16)]+61)){return false;}
if(r13!=m(q[m(m(r19-44)+12)]+61)){return false;}
if(r19!=m(m(r20-36)+41)){return false;}
int r49=m(m(r19-48)+53);if(U>>r49&1){return false;}U|=bit(r49);
{int h=m(r49-23);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-49);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-23);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-36);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-49);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-53);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r49!=m(m(r19-44)+49)){return false;}
if(r49!=m(m(r19-48)+53)){return false;}
if(r49!=m(m(r19-44)+49)){return false;}
if(r49!=m(m(r19-31)+36)){return false;}
int r72=m(q[m(m(r44-50)+22)]+67);if(U>>r72&1){return false;}U|=bit(r72);
{int h=m(r72-58);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r72-61)]-31);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r72-67)]-13);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r72-67)]-22);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r72!=m(q[m(m(r44-41)+13)]+67)){return false;}
if(r72!=m(q[m(m(r13-55)+22)]+67)){return false;}
if(r72!=m(q[m(m(r13-46)+13)]+67)){return false;}
int r57=m(q[m(m(r48-45)+17)]+67);if(U>>r57&1){return false;}U|=bit(r57);
{int h=m(p[m(r57-61)]-20);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r57-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r57-67)]-14);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r57-67)]-17);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r57!=m(q[m(m(r48-42)+14)]+67)){return false;}
if(r57!=m(q[m(m(r64-50)+17)]+67)){return false;}
if(r57!=m(q[m(m(r64-47)+14)]+67)){return false;}
int r24=m(m(r64-54)+59);if(U>>r24&1){return false;}U|=bit(r24);
{int h=m(r24-8);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r24-8);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r24-59);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r16=m(m(r26-51)+56);if(U>>r16&1){return false;}U|=bit(r16);
{int h=m(r16-39);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r16-56);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r16-67)]-36);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r42!=m(q[m(m(r16-56)+23)]+67)){return false;}
if(r42!=m(q[m(m(r16-39)+6)]+67)){return false;}
if(r16!=m(m(r26-34)+39)){return false;}
if(r16!=m(m(r26-51)+56)){return false;}
if(r16!=m(m(r26-34)+39)){return false;}
int r9=m(q[m(m(r49-49)+17)]+61);if(U>>r9&1){return false;}U|=bit(r9);
{int h=m(p[m(r9-61)]-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r9-61)]-38);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r9-28);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r23=m(q[m(m(r19-48)+20)]+67);if(U>>r23&1){return false;}U|=bit(r23);
{int h=m(p[m(r23-61)]-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r23-67)]-16);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r23-67)]-20);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r23!=m(q[m(m(r19-44)+16)]+67)){return false;}
if(r23!=m(q[m(m(p[m(r13-61)]-16)+20)]+67)){return false;}
if(r23!=m(q[m(m(p[m(r13-61)]-12)+16)]+67)){return false;}
if(r23!=m(q[m(m(r49-53)+20)]+67)){return false;}
if(r23!=m(q[m(m(r49-49)+16)]+67)){return false;}
int r25=m(m(p[m(r23-61)]-1)+33);if(U>>r25&1){return false;}U|=bit(r25);
{int h=m(r25-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r25-61)]-5);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r25-67)]-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r25-67)]-42);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r77=m(q[m(m(r25-33)+5)]+67);if(U>>r77&1){return false;}U|=bit(r77);
{int h=m(r77-53);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r77-61);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r77-67)]-5);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r77-67)]-32);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r34=m(q[m(m(r77-53)+21)]+61);if(U>>r34&1){return false;}U|=bit(r34);
{int h=m(p[m(r34-61)]-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r34-61)]-39);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r34-66);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r34-67)]-49);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r45=m(m(r77-53)+58);if(U>>r45&1){return false;}U|=bit(r45);
{int h=m(r45-58);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r45-67)]-31);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r45-67)]-45);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r14=m(m(p[m(r25-61)]-5)+37);if(U>>r14&1){return false;}U|=bit(r14);
{int h=m(r14-15);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r14-37);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r14-15);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r47=m(m(r14-37)+42);if(U>>r47&1){return false;}U|=bit(r47);
{int h=m(r47-40);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r47-47);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r47-42);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r6=m(m(r47-47)+52);if(U>>r6&1){return false;}U|=bit(r6);
{int h=m(p[m(r6-61)]-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r6-45);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r6-52);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r6!=m(m(r47-40)+45)){return false;}
if(r6!=m(m(r47-47)+52)){return false;}
if(r6!=m(m(r47-40)+45)){return false;}
if(r6!=m(q[m(m(r54-35)+3)]+61)){return false;}
int r68=m(q[m(m(r47-47)+15)]+61);if(U>>r68&1){return false;}U|=bit(r68);
{int h=m(p[m(r68-61)]-8);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r68-61)]-15);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r68-61)]-36);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r68!=m(q[m(m(r47-40)+8)]+61)){return false;}
if(r68!=m(q[m(m(r47-47)+15)]+61)){return false;}
if(r68!=m(q[m(m(r47-40)+8)]+61)){return false;}
int r52=m(m(r64-33)+27);if(U>>r52&1){return false;}U|=bit(r52);
{int h=m(r52-28);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r52-27);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r43=m(m(r26-60)+55);if(U>>r43&1){return false;}U|=bit(r43);
{int h=m(r43-55);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r43-61)]-35);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r78=m(q[m(m(r43-55)+27)]+67);if(U>>r78&1){return false;}U|=bit(r78);
{int h=m(r78-19);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r78-19);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r78-37);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r78-67)]-27);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r63=m(m(r13-46)+51);if(U>>r63&1){return false;}U|=bit(r63);
{int h=m(r63-51);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r63-67)]-41);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r40=m(m(r21-38)+43);if(U>>r40&1){return false;}U|=bit(r40);
{int h=m(r40-35);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r40-43);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r40!=m(m(r21-38)+43)){return false;}
if(r40!=m(m(r21-30)+35)){return false;}
int r3=m(m(r25-33)+38);if(U>>r3&1){return false;}U|=bit(r3);
{int h=m(r3-38);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r3-67)]-25);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r3!=m(q[m(m(r77-53)+25)]+67)){return false;}
int r0=m(m(r78-37)+32);if(U>>r0&1){return false;}U|=bit(r0);
{int h=m(r0-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r0-67)]-10);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r0!=m(q[m(m(r21-38)+10)]+67)){return false;}
int r66=m(q[m(m(r0-32)+4)]+67);if(U>>r66&1){return false;}U|=bit(r66);
{int h=m(r66-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r66-67)]-4);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r67=m(q[m(m(r26-51)+19)]+61);if(U>>r67&1){return false;}U|=bit(r67);
{int h=m(p[m(r67-61)]-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r67-61)]-19);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r42!=m(q[m(m(p[m(r67-61)]-19)+23)]+67)){return false;}
if(r42!=m(q[m(m(p[m(r67-61)]-2)+6)]+67)){return false;}
if(r67!=m(q[m(m(r26-34)+2)]+61)){return false;}
if(r67!=m(q[m(m(r26-51)+19)]+61)){return false;}
if(r67!=m(q[m(m(r26-34)+2)]+61)){return false;}
int r46=m(q[m(m(r44-50)+18)]+61);if(U>>r46&1){return false;}U|=bit(r46);
{int h=m(p[m(r46-61)]-9);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r46-61)]-18);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r72!=m(q[m(m(p[m(r46-61)]-18)+22)]+67)){return false;}
if(r72!=m(q[m(m(p[m(r46-61)]-9)+13)]+67)){return false;}
if(r46!=m(q[m(m(r44-41)+9)]+61)){return false;}
if(r46!=m(q[m(m(r44-50)+18)]+61)){return false;}
if(r46!=m(q[m(m(r44-41)+9)]+61)){return false;}
int r18=m(q[m(m(r49-49)+21)]+67);if(U>>r18&1){return false;}U|=bit(r18);
{int h=m(p[m(r18-61)]-40);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r18-67)]-21);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r41=m(q[m(m(r47-47)+19)]+67);if(U>>r41&1){return false;}U|=bit(r41);
{int h=m(p[m(r41-67)]-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r41-67)]-19);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r41!=m(q[m(m(r47-40)+12)]+67)){return false;}
if(r41!=m(q[m(m(p[m(r68-61)]-15)+19)]+67)){return false;}
if(r41!=m(q[m(m(p[m(r68-61)]-8)+12)]+67)){return false;}
if(r41!=m(q[m(m(r6-52)+19)]+67)){return false;}
if(r41!=m(q[m(m(r6-45)+12)]+67)){return false;}
int r65=m(q[m(m(r13-46)+18)]+67);if(U>>r65&1){return false;}U|=bit(r65);
{int h=m(p[m(r65-61)]-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r65-67)]-18);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r17=m(q[m(m(r48-45)+13)]+61);if(U>>r17&1){return false;}U|=bit(r17);
{int h=m(p[m(r17-61)]-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r17-61)]-13);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r57!=m(q[m(m(p[m(r17-61)]-13)+17)]+67)){return false;}
if(r57!=m(q[m(m(p[m(r17-61)]-10)+14)]+67)){return false;}
if(r17!=m(q[m(m(r48-42)+10)]+61)){return false;}
if(r17!=m(q[m(m(r48-45)+13)]+61)){return false;}
if(r17!=m(q[m(m(r48-42)+10)]+61)){return false;}
int r36=m(q[m(m(r42-43)+11)]+61);if(U>>r36&1){return false;}U|=bit(r36);
{int h=m(p[m(r36-61)]-11);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r36-0);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r22=m(q[m(m(r14-37)+9)]+67);if(U>>r22&1){return false;}U|=bit(r22);
{int h=m(r22-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r22-67)]-9);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r37=m(q[m(m(r54-35)+7)]+67);if(U>>r37&1){return false;}U|=bit(r37);
{int h=m(p[m(r37-61)]-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r37-67)]-7);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r73=m(q[m(m(r0-32)+0)]+61);if(U>>r73&1){return false;}U|=bit(r73);
{int h=m(p[m(r73-61)]-0);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r73-61)]-26);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r79=m(m(r77-61)+56);if(U>>r79&1){return false;}U|=bit(r79);
{int h=m(r79-56);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r15=m(q[m(m(r79-56)+24)]+61);if(U>>r15&1){return false;}U|=bit(r15);
{int h=m(r15-18);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r15-61)]-24);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r15-18);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r15-67)]-2);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r8=m(q[m(m(r79-56)+28)]+67);if(U>>r8&1){return false;}U|=bit(r8);
{int h=m(r8-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r8-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r8-67)]-28);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r59=m(m(p[m(r57-61)]-20)+52);if(U>>r59&1){return false;}U|=bit(r59);
{int h=m(r59-52);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r10=m(m(r59-52)+57);if(U>>r10&1){return false;}U|=bit(r10);
{int h=m(p[m(r10-61)]-25);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r10-61)]-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r10-57);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r10-62);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r5=m(q[m(m(r59-52)+24)]+67);if(U>>r5&1){return false;}U|=bit(r5);
{int h=m(r5-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r5-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r5-67)]-24);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r5-67)]-29);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r5!=m(q[m(m(r10-62)+29)]+67)){return false;}
if(r5!=m(q[m(m(r10-57)+24)]+67)){return false;}
int r31=m(m(r49-49)+54);if(U>>r31&1){return false;}U|=bit(r31);
{int h=m(r31-54);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r56=m(m(r54-35)+40);if(U>>r56&1){return false;}U|=bit(r56);
{int h=m(r56-40);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r82=m(q[m(m(r43-55)+23)]+61);if(U>>r82&1){return false;}U|=bit(r82);
{int h=m(p[m(r82-61)]-23);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r33=m(q[m(m(r20-36)+4)]+61);if(U>>r33&1){return false;}U|=bit(r33);
{int h=m(p[m(r33-61)]-4);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(pop(H)<=37)return true;
return false;}
bool f10(int*p,int*q){mask H=1,U=0;if(!p[0])return false;
int r30=61;if(U>>r30&1){return false;}U|=bit(r30);
{int h=m(r30-27);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r30-68)]-7);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r70=68;if(U>>r70&1){return false;}U|=bit(r70);
{int h=m(r70-11);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r70-39);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r70-11);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r81=m(q[m(m(r70-39)+7)]+61);if(U>>r81&1){return false;}U|=bit(r81);
{int h=m(r81-16);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r81-29);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r81-61)]-7);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r81-16);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r81-64);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r11=m(q[m(m(r70-39)+10)]+68);if(U>>r11&1){return false;}U|=bit(r11);
{int h=m(r11-26);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r11-61)]-29);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r11-68)]-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r11-68)]-42);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r80=m(m(r70-39)+44);if(U>>r80&1){return false;}U|=bit(r80);
{int h=m(r80-0);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r80-31);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r80-44);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r20=m(m(p[m(r30-68)]-7)+36);if(U>>r20&1){return false;}U|=bit(r20);
{int h=m(r20-36);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r20-68)]-14);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r20-68)]-39);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r42=m(m(p[m(r20-68)]-14)+43);if(U>>r42&1){return false;}U|=bit(r42);
{int h=m(r42-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r42-43);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r42-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r42-68)]-5);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r42-68)]-22);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r29=m(m(r42-43)+48);if(U>>r29&1){return false;}U|=bit(r29);
{int h=m(r29-7);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-25);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-7);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-48);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r26=m(m(p[m(r42-68)]-22)+51);if(U>>r26&1){return false;}U|=bit(r26);
{int h=m(r26-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r26-51);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r26-60);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r26-68)]-25);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r26-68)]-43);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
if(r42!=m(q[m(m(r26-34)+5)]+68)){return false;}
int r64=m(m(p[m(r26-68)]-25)+54);if(U>>r64&1){return false;}U|=bit(r64);
{int h=m(r64-54);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-59);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r64-61)]-6);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-47);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-50);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r64-68)]-33);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r48=m(m(r64-50)+45);if(U>>r48&1){return false;}U|=bit(r48);
{int h=m(r48-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-42);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-45);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-29);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r64!=m(m(r48-42)+47)){return false;}
if(r64!=m(m(r48-45)+50)){return false;}
if(r64!=m(m(r48-42)+47)){return false;}
int r62=m(q[m(m(r64-54)+22)]+61);if(U>>r62&1){return false;}U|=bit(r62);
{int h=m(r62-4);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r62-13);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r62-61)]-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r62-61)]-27);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r62-61)]-37);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r62-4);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r62-13);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r62!=m(q[m(m(r64-59)+27)]+61)){return false;}
if(r62!=m(q[m(m(r64-54)+22)]+61)){return false;}
int r21=m(m(p[m(r64-61)]-6)+38);if(U>>r21&1){return false;}U|=bit(r21);
{int h=m(r21-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r21-38);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r21-61)]-14);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r21-68)]-0);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r13=m(m(p[m(r21-61)]-14)+46);if(U>>r13&1){return false;}U|=bit(r13);
{int h=m(r13-5);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-46);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r13-61)]-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r13-61)]-16);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-5);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-46);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-55);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r44=m(m(r13-55)+50);if(U>>r44&1){return false;}U|=bit(r44);
{int h=m(r44-41);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r44-50);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r44-61)]-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r44-68)]-36);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r13!=m(m(r44-41)+46)){return false;}
if(r13!=m(m(r44-50)+55)){return false;}
if(r13!=m(m(r44-41)+46)){return false;}
int r19=m(m(p[m(r13-61)]-16)+48);if(U>>r19&1){return false;}U|=bit(r19);
{int h=m(r19-31);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r19-44);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r19-48);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r19-41);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r13!=m(q[m(m(r19-44)+12)]+61)){return false;}
if(r13!=m(q[m(m(r19-48)+16)]+61)){return false;}
if(r13!=m(q[m(m(r19-44)+12)]+61)){return false;}
if(r19!=m(m(r20-36)+41)){return false;}
int r49=m(m(r19-48)+53);if(U>>r49&1){return false;}U|=bit(r49);
{int h=m(r49-23);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-49);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-23);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-36);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-49);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-53);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r49!=m(m(r19-44)+49)){return false;}
if(r49!=m(m(r19-48)+53)){return false;}
if(r49!=m(m(r19-44)+49)){return false;}
if(r49!=m(m(r19-31)+36)){return false;}
int r72=m(q[m(m(r44-50)+21)]+68);if(U>>r72&1){return false;}U|=bit(r72);
{int h=m(r72-58);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r72-61)]-31);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r72-68)]-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r72-68)]-21);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r72!=m(q[m(m(r44-41)+12)]+68)){return false;}
if(r72!=m(q[m(m(r13-55)+21)]+68)){return false;}
if(r72!=m(q[m(m(r13-46)+12)]+68)){return false;}
int r57=m(q[m(m(r48-45)+16)]+68);if(U>>r57&1){return false;}U|=bit(r57);
{int h=m(p[m(r57-61)]-20);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r57-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r57-68)]-13);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r57-68)]-16);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r57!=m(q[m(m(r48-42)+13)]+68)){return false;}
if(r57!=m(q[m(m(r64-50)+16)]+68)){return false;}
if(r57!=m(q[m(m(r64-47)+13)]+68)){return false;}
int r24=m(m(r64-54)+59);if(U>>r24&1){return false;}U|=bit(r24);
{int h=m(r24-8);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r24-8);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r24-59);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r16=m(m(r26-51)+56);if(U>>r16&1){return false;}U|=bit(r16);
{int h=m(r16-39);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r16-56);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r16-68)]-35);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r42!=m(q[m(m(r16-56)+22)]+68)){return false;}
if(r42!=m(q[m(m(r16-39)+5)]+68)){return false;}
if(r16!=m(m(r26-34)+39)){return false;}
if(r16!=m(m(r26-51)+56)){return false;}
if(r16!=m(m(r26-34)+39)){return false;}
int r9=m(q[m(m(r49-49)+17)]+61);if(U>>r9&1){return false;}U|=bit(r9);
{int h=m(p[m(r9-61)]-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r9-61)]-38);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r9-28);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r23=m(q[m(m(r19-48)+19)]+68);if(U>>r23&1){return false;}U|=bit(r23);
{int h=m(p[m(r23-61)]-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r23-68)]-15);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r23-68)]-19);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r23!=m(q[m(m(r19-44)+15)]+68)){return false;}
if(r23!=m(q[m(m(p[m(r13-61)]-16)+19)]+68)){return false;}
if(r23!=m(q[m(m(p[m(r13-61)]-12)+15)]+68)){return false;}
if(r23!=m(q[m(m(r49-53)+19)]+68)){return false;}
if(r23!=m(q[m(m(r49-49)+15)]+68)){return false;}
int r25=m(m(p[m(r23-61)]-1)+33);if(U>>r25&1){return false;}U|=bit(r25);
{int h=m(r25-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r25-61)]-5);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r25-68)]-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r25-68)]-41);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r77=m(q[m(m(r25-33)+4)]+68);if(U>>r77&1){return false;}U|=bit(r77);
{int h=m(r77-53);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r77-61);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r77-68)]-4);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r77-68)]-31);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r34=m(q[m(m(r77-53)+21)]+61);if(U>>r34&1){return false;}U|=bit(r34);
{int h=m(p[m(r34-61)]-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r34-61)]-39);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r34-66);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r34-68)]-48);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r45=m(m(r77-53)+58);if(U>>r45&1){return false;}U|=bit(r45);
{int h=m(r45-58);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r45-68)]-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r45-68)]-44);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r14=m(m(p[m(r25-61)]-5)+37);if(U>>r14&1){return false;}U|=bit(r14);
{int h=m(r14-15);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r14-37);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r14-15);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r47=m(m(r14-37)+42);if(U>>r47&1){return false;}U|=bit(r47);
{int h=m(r47-40);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r47-47);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r47-42);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r6=m(m(r47-47)+52);if(U>>r6&1){return false;}U|=bit(r6);
{int h=m(p[m(r6-61)]-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r6-45);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r6-52);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r6!=m(m(r47-40)+45)){return false;}
if(r6!=m(m(r47-47)+52)){return false;}
if(r6!=m(m(r47-40)+45)){return false;}
int r54=m(m(p[m(r6-61)]-3)+35);if(U>>r54&1){return false;}U|=bit(r54);
{int h=m(r54-35);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r54-67);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r54-68)]-29);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r54-68)]-37);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r68=m(q[m(m(r47-47)+15)]+61);if(U>>r68&1){return false;}U|=bit(r68);
{int h=m(p[m(r68-61)]-8);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r68-61)]-15);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r68-61)]-36);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r68!=m(q[m(m(r47-40)+8)]+61)){return false;}
if(r68!=m(q[m(m(r47-47)+15)]+61)){return false;}
if(r68!=m(q[m(m(r47-40)+8)]+61)){return false;}
int r52=m(m(r64-33)+27);if(U>>r52&1){return false;}U|=bit(r52);
{int h=m(r52-28);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r52-27);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r43=m(m(r26-60)+55);if(U>>r43&1){return false;}U|=bit(r43);
{int h=m(r43-55);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r43-61)]-35);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r78=m(q[m(m(r43-55)+26)]+68);if(U>>r78&1){return false;}U|=bit(r78);
{int h=m(r78-19);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r78-19);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r78-37);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r78-68)]-26);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r63=m(m(r13-46)+51);if(U>>r63&1){return false;}U|=bit(r63);
{int h=m(r63-51);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r63-68)]-40);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r40=m(m(r21-38)+43);if(U>>r40&1){return false;}U|=bit(r40);
{int h=m(r40-35);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r40-43);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r40!=m(m(r21-38)+43)){return false;}
if(r40!=m(m(r21-30)+35)){return false;}
int r3=m(m(r25-33)+38);if(U>>r3&1){return false;}U|=bit(r3);
{int h=m(r3-38);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r3-68)]-24);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r3!=m(q[m(m(r77-53)+24)]+68)){return false;}
int r0=m(m(r78-37)+32);if(U>>r0&1){return false;}U|=bit(r0);
{int h=m(r0-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r0-68)]-9);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r0!=m(q[m(m(r21-38)+9)]+68)){return false;}
int r66=m(q[m(m(r0-32)+3)]+68);if(U>>r66&1){return false;}U|=bit(r66);
{int h=m(r66-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r66-68)]-3);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r67=m(q[m(m(r26-51)+19)]+61);if(U>>r67&1){return false;}U|=bit(r67);
{int h=m(p[m(r67-61)]-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r67-61)]-19);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r42!=m(q[m(m(p[m(r67-61)]-19)+22)]+68)){return false;}
if(r42!=m(q[m(m(p[m(r67-61)]-2)+5)]+68)){return false;}
if(r67!=m(q[m(m(r26-34)+2)]+61)){return false;}
if(r67!=m(q[m(m(r26-51)+19)]+61)){return false;}
if(r67!=m(q[m(m(r26-34)+2)]+61)){return false;}
int r46=m(q[m(m(r44-50)+18)]+61);if(U>>r46&1){return false;}U|=bit(r46);
{int h=m(p[m(r46-61)]-9);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r46-61)]-18);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r72!=m(q[m(m(p[m(r46-61)]-18)+21)]+68)){return false;}
if(r72!=m(q[m(m(p[m(r46-61)]-9)+12)]+68)){return false;}
if(r46!=m(q[m(m(r44-41)+9)]+61)){return false;}
if(r46!=m(q[m(m(r44-50)+18)]+61)){return false;}
if(r46!=m(q[m(m(r44-41)+9)]+61)){return false;}
int r18=m(q[m(m(r49-49)+20)]+68);if(U>>r18&1){return false;}U|=bit(r18);
{int h=m(p[m(r18-61)]-40);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r18-68)]-20);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r41=m(q[m(m(r47-47)+18)]+68);if(U>>r41&1){return false;}U|=bit(r41);
{int h=m(p[m(r41-68)]-11);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r41-68)]-18);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r41!=m(q[m(m(r47-40)+11)]+68)){return false;}
if(r41!=m(q[m(m(p[m(r68-61)]-15)+18)]+68)){return false;}
if(r41!=m(q[m(m(p[m(r68-61)]-8)+11)]+68)){return false;}
if(r41!=m(q[m(m(r6-52)+18)]+68)){return false;}
if(r41!=m(q[m(m(r6-45)+11)]+68)){return false;}
int r65=m(q[m(m(r13-46)+17)]+68);if(U>>r65&1){return false;}U|=bit(r65);
{int h=m(p[m(r65-61)]-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r65-68)]-17);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r17=m(q[m(m(r48-45)+13)]+61);if(U>>r17&1){return false;}U|=bit(r17);
{int h=m(p[m(r17-61)]-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r17-61)]-13);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r57!=m(q[m(m(p[m(r17-61)]-13)+16)]+68)){return false;}
if(r57!=m(q[m(m(p[m(r17-61)]-10)+13)]+68)){return false;}
if(r17!=m(q[m(m(r48-42)+10)]+61)){return false;}
if(r17!=m(q[m(m(r48-45)+13)]+61)){return false;}
if(r17!=m(q[m(m(r48-42)+10)]+61)){return false;}
int r36=m(q[m(m(r42-43)+11)]+61);if(U>>r36&1){return false;}U|=bit(r36);
{int h=m(p[m(r36-61)]-11);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r36-0);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r22=m(q[m(m(r14-37)+8)]+68);if(U>>r22&1){return false;}U|=bit(r22);
{int h=m(r22-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r22-68)]-8);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r37=m(q[m(m(r54-35)+6)]+68);if(U>>r37&1){return false;}U|=bit(r37);
{int h=m(p[m(r37-61)]-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r37-68)]-6);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r73=m(q[m(m(r0-32)+0)]+61);if(U>>r73&1){return false;}U|=bit(r73);
{int h=m(p[m(r73-61)]-0);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r73-61)]-26);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r79=m(m(r77-61)+56);if(U>>r79&1){return false;}U|=bit(r79);
{int h=m(r79-56);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r15=m(q[m(m(r79-56)+24)]+61);if(U>>r15&1){return false;}U|=bit(r15);
{int h=m(r15-18);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r15-61)]-24);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r15-18);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r15-68)]-1);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r8=m(q[m(m(r79-56)+27)]+68);if(U>>r8&1){return false;}U|=bit(r8);
{int h=m(r8-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r8-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r8-68)]-27);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r59=m(m(p[m(r57-61)]-20)+52);if(U>>r59&1){return false;}U|=bit(r59);
{int h=m(r59-52);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r10=m(m(r59-52)+57);if(U>>r10&1){return false;}U|=bit(r10);
{int h=m(p[m(r10-61)]-25);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r10-61)]-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r10-57);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r10-62);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r5=m(q[m(m(r59-52)+23)]+68);if(U>>r5&1){return false;}U|=bit(r5);
{int h=m(r5-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r5-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r5-68)]-23);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r5-68)]-28);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r5!=m(q[m(m(r10-62)+28)]+68)){return false;}
if(r5!=m(q[m(m(r10-57)+23)]+68)){return false;}
int r31=m(m(r49-49)+54);if(U>>r31&1){return false;}U|=bit(r31);
{int h=m(r31-54);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r56=m(m(r54-35)+40);if(U>>r56&1){return false;}U|=bit(r56);
{int h=m(r56-40);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r82=m(q[m(m(r43-55)+23)]+61);if(U>>r82&1){return false;}U|=bit(r82);
{int h=m(p[m(r82-61)]-23);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r33=m(q[m(m(r20-36)+4)]+61);if(U>>r33&1){return false;}U|=bit(r33);
{int h=m(p[m(r33-61)]-4);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(pop(H)<=37)return true;
return false;}
bool f11(int*p,int*q){mask H=1,U=0;if(!p[0])return false;
int r30=61;if(U>>r30&1){return false;}U|=bit(r30);
{int h=m(r30-27);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r30-69)]-6);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r21=69;if(U>>r21&1){return false;}U|=bit(r21);
{int h=m(r21-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r21-38);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r21-61)]-14);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r13=m(m(p[m(r21-61)]-14)+46);if(U>>r13&1){return false;}U|=bit(r13);
{int h=m(r13-5);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-46);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r13-61)]-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r13-61)]-16);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-5);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-46);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-55);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r64=m(q[m(m(r21-38)+6)]+61);if(U>>r64&1){return false;}U|=bit(r64);
{int h=m(r64-54);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-59);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r64-61)]-6);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-47);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-50);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r64-69)]-32);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r48=m(m(r64-50)+45);if(U>>r48&1){return false;}U|=bit(r48);
{int h=m(r48-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-42);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-45);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-29);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r64!=m(m(r48-42)+47)){return false;}
if(r64!=m(m(r48-45)+50)){return false;}
if(r64!=m(m(r48-42)+47)){return false;}
int r62=m(q[m(m(r64-54)+22)]+61);if(U>>r62&1){return false;}U|=bit(r62);
{int h=m(r62-4);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r62-13);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r62-61)]-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r62-61)]-27);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r62-61)]-37);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r62-4);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r62-13);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r62!=m(q[m(m(r64-59)+27)]+61)){return false;}
if(r62!=m(q[m(m(r64-54)+22)]+61)){return false;}
int r26=m(q[m(m(r64-54)+24)]+69);if(U>>r26&1){return false;}U|=bit(r26);
{int h=m(r26-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r26-51);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r26-60);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r26-69)]-24);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r26-69)]-42);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r42=m(q[m(m(r26-51)+21)]+69);if(U>>r42&1){return false;}U|=bit(r42);
{int h=m(r42-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r42-43);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r42-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r42-69)]-4);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r42-69)]-21);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r42!=m(q[m(m(r26-34)+4)]+69)){return false;}
int r29=m(m(r42-43)+48);if(U>>r29&1){return false;}U|=bit(r29);
{int h=m(r29-7);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-25);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-7);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-48);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r44=m(m(r13-55)+50);if(U>>r44&1){return false;}U|=bit(r44);
{int h=m(r44-41);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r44-50);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r44-61)]-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r44-69)]-35);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r13!=m(m(r44-41)+46)){return false;}
if(r13!=m(m(r44-50)+55)){return false;}
if(r13!=m(m(r44-41)+46)){return false;}
int r19=m(m(p[m(r13-61)]-16)+48);if(U>>r19&1){return false;}U|=bit(r19);
{int h=m(r19-31);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r19-44);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r19-48);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r19-41);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r13!=m(q[m(m(r19-44)+12)]+61)){return false;}
if(r13!=m(q[m(m(r19-48)+16)]+61)){return false;}
if(r13!=m(q[m(m(r19-44)+12)]+61)){return false;}
int r49=m(m(r19-48)+53);if(U>>r49&1){return false;}U|=bit(r49);
{int h=m(r49-23);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-49);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-23);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-36);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-49);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-53);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r49!=m(m(r19-44)+49)){return false;}
if(r49!=m(m(r19-48)+53)){return false;}
if(r49!=m(m(r19-44)+49)){return false;}
if(r49!=m(m(r19-31)+36)){return false;}
int r72=m(q[m(m(r44-50)+20)]+69);if(U>>r72&1){return false;}U|=bit(r72);
{int h=m(r72-58);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r72-61)]-31);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r72-69)]-11);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r72-69)]-20);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r72!=m(q[m(m(r44-41)+11)]+69)){return false;}
if(r72!=m(q[m(m(r13-55)+20)]+69)){return false;}
if(r72!=m(q[m(m(r13-46)+11)]+69)){return false;}
int r57=m(q[m(m(r48-45)+15)]+69);if(U>>r57&1){return false;}U|=bit(r57);
{int h=m(p[m(r57-61)]-20);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r57-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r57-69)]-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r57-69)]-15);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r57!=m(q[m(m(r48-42)+12)]+69)){return false;}
if(r57!=m(q[m(m(r64-50)+15)]+69)){return false;}
if(r57!=m(q[m(m(r64-47)+12)]+69)){return false;}
int r24=m(m(r64-54)+59);if(U>>r24&1){return false;}U|=bit(r24);
{int h=m(r24-8);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r24-8);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r24-59);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r16=m(m(r26-51)+56);if(U>>r16&1){return false;}U|=bit(r16);
{int h=m(r16-39);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r16-56);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r16-69)]-34);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r42!=m(q[m(m(r16-56)+21)]+69)){return false;}
if(r42!=m(q[m(m(r16-39)+4)]+69)){return false;}
if(r16!=m(m(r26-34)+39)){return false;}
if(r16!=m(m(r26-51)+56)){return false;}
if(r16!=m(m(r26-34)+39)){return false;}
int r20=m(m(p[m(r30-69)]-6)+36);if(U>>r20&1){return false;}U|=bit(r20);
{int h=m(r20-36);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r20-69)]-13);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r20-69)]-38);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r19!=m(m(r20-36)+41)){return false;}
if(r20!=m(q[m(m(r42-43)+13)]+69)){return false;}
int r9=m(q[m(m(r49-49)+17)]+61);if(U>>r9&1){return false;}U|=bit(r9);
{int h=m(p[m(r9-61)]-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r9-61)]-38);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r9-28);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r23=m(q[m(m(r19-48)+18)]+69);if(U>>r23&1){return false;}U|=bit(r23);
{int h=m(p[m(r23-61)]-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r23-69)]-14);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r23-69)]-18);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r23!=m(q[m(m(r19-44)+14)]+69)){return false;}
if(r23!=m(q[m(m(p[m(r13-61)]-16)+18)]+69)){return false;}
if(r23!=m(q[m(m(p[m(r13-61)]-12)+14)]+69)){return false;}
if(r23!=m(q[m(m(r49-53)+18)]+69)){return false;}
if(r23!=m(q[m(m(r49-49)+14)]+69)){return false;}
int r25=m(m(p[m(r23-61)]-1)+33);if(U>>r25&1){return false;}U|=bit(r25);
{int h=m(r25-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r25-61)]-5);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r25-69)]-31);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r25-69)]-40);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r77=m(q[m(m(r25-33)+3)]+69);if(U>>r77&1){return false;}U|=bit(r77);
{int h=m(r77-53);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r77-61);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r77-69)]-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r77-69)]-30);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r34=m(q[m(m(r77-53)+21)]+61);if(U>>r34&1){return false;}U|=bit(r34);
{int h=m(p[m(r34-61)]-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r34-61)]-39);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r34-66);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r34-69)]-47);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r45=m(m(r77-53)+58);if(U>>r45&1){return false;}U|=bit(r45);
{int h=m(r45-58);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r45-69)]-29);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r45-69)]-43);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r14=m(m(p[m(r25-61)]-5)+37);if(U>>r14&1){return false;}U|=bit(r14);
{int h=m(r14-15);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r14-37);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r14-15);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r47=m(m(r14-37)+42);if(U>>r47&1){return false;}U|=bit(r47);
{int h=m(r47-40);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r47-47);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r47-42);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r6=m(m(r47-47)+52);if(U>>r6&1){return false;}U|=bit(r6);
{int h=m(p[m(r6-61)]-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r6-45);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r6-52);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r6!=m(m(r47-40)+45)){return false;}
if(r6!=m(m(r47-47)+52)){return false;}
if(r6!=m(m(r47-40)+45)){return false;}
int r54=m(m(p[m(r6-61)]-3)+35);if(U>>r54&1){return false;}U|=bit(r54);
{int h=m(r54-35);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r54-67);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r54-69)]-28);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r54-69)]-36);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r68=m(q[m(m(r47-47)+15)]+61);if(U>>r68&1){return false;}U|=bit(r68);
{int h=m(p[m(r68-61)]-8);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r68-61)]-15);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r68-61)]-36);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r68!=m(q[m(m(r47-40)+8)]+61)){return false;}
if(r68!=m(q[m(m(r47-47)+15)]+61)){return false;}
if(r68!=m(q[m(m(r47-40)+8)]+61)){return false;}
int r52=m(m(r64-33)+27);if(U>>r52&1){return false;}U|=bit(r52);
{int h=m(r52-28);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r52-27);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r43=m(m(r26-60)+55);if(U>>r43&1){return false;}U|=bit(r43);
{int h=m(r43-55);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r43-61)]-35);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r78=m(q[m(m(r43-55)+25)]+69);if(U>>r78&1){return false;}U|=bit(r78);
{int h=m(r78-19);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r78-19);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r78-37);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r78-69)]-25);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r63=m(m(r13-46)+51);if(U>>r63&1){return false;}U|=bit(r63);
{int h=m(r63-51);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r63-69)]-39);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r40=m(m(r21-38)+43);if(U>>r40&1){return false;}U|=bit(r40);
{int h=m(r40-35);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r40-43);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r40!=m(m(r21-38)+43)){return false;}
if(r40!=m(m(r21-30)+35)){return false;}
int r3=m(m(r25-33)+38);if(U>>r3&1){return false;}U|=bit(r3);
{int h=m(r3-38);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r3-69)]-23);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r3!=m(q[m(m(r77-53)+23)]+69)){return false;}
int r0=m(m(r78-37)+32);if(U>>r0&1){return false;}U|=bit(r0);
{int h=m(r0-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r0-69)]-8);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r0!=m(q[m(m(r21-38)+8)]+69)){return false;}
int r66=m(q[m(m(r0-32)+2)]+69);if(U>>r66&1){return false;}U|=bit(r66);
{int h=m(r66-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r66-69)]-2);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r67=m(q[m(m(r26-51)+19)]+61);if(U>>r67&1){return false;}U|=bit(r67);
{int h=m(p[m(r67-61)]-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r67-61)]-19);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r42!=m(q[m(m(p[m(r67-61)]-19)+21)]+69)){return false;}
if(r42!=m(q[m(m(p[m(r67-61)]-2)+4)]+69)){return false;}
if(r67!=m(q[m(m(r26-34)+2)]+61)){return false;}
if(r67!=m(q[m(m(r26-51)+19)]+61)){return false;}
if(r67!=m(q[m(m(r26-34)+2)]+61)){return false;}
int r46=m(q[m(m(r44-50)+18)]+61);if(U>>r46&1){return false;}U|=bit(r46);
{int h=m(p[m(r46-61)]-9);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r46-61)]-18);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r72!=m(q[m(m(p[m(r46-61)]-18)+20)]+69)){return false;}
if(r72!=m(q[m(m(p[m(r46-61)]-9)+11)]+69)){return false;}
if(r46!=m(q[m(m(r44-41)+9)]+61)){return false;}
if(r46!=m(q[m(m(r44-50)+18)]+61)){return false;}
if(r46!=m(q[m(m(r44-41)+9)]+61)){return false;}
int r18=m(q[m(m(r49-49)+19)]+69);if(U>>r18&1){return false;}U|=bit(r18);
{int h=m(p[m(r18-61)]-40);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r18-69)]-19);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r41=m(q[m(m(r47-47)+17)]+69);if(U>>r41&1){return false;}U|=bit(r41);
{int h=m(p[m(r41-69)]-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r41-69)]-17);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r41!=m(q[m(m(r47-40)+10)]+69)){return false;}
if(r41!=m(q[m(m(p[m(r68-61)]-15)+17)]+69)){return false;}
if(r41!=m(q[m(m(p[m(r68-61)]-8)+10)]+69)){return false;}
if(r41!=m(q[m(m(r6-52)+17)]+69)){return false;}
if(r41!=m(q[m(m(r6-45)+10)]+69)){return false;}
int r65=m(q[m(m(r13-46)+16)]+69);if(U>>r65&1){return false;}U|=bit(r65);
{int h=m(p[m(r65-61)]-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r65-69)]-16);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r17=m(q[m(m(r48-45)+13)]+61);if(U>>r17&1){return false;}U|=bit(r17);
{int h=m(p[m(r17-61)]-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r17-61)]-13);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r57!=m(q[m(m(p[m(r17-61)]-13)+15)]+69)){return false;}
if(r57!=m(q[m(m(p[m(r17-61)]-10)+12)]+69)){return false;}
if(r17!=m(q[m(m(r48-42)+10)]+61)){return false;}
if(r17!=m(q[m(m(r48-45)+13)]+61)){return false;}
if(r17!=m(q[m(m(r48-42)+10)]+61)){return false;}
int r36=m(q[m(m(r42-43)+11)]+61);if(U>>r36&1){return false;}U|=bit(r36);
{int h=m(p[m(r36-61)]-11);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r36-0);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r22=m(q[m(m(r14-37)+7)]+69);if(U>>r22&1){return false;}U|=bit(r22);
{int h=m(r22-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r22-69)]-7);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r37=m(q[m(m(r54-35)+5)]+69);if(U>>r37&1){return false;}U|=bit(r37);
{int h=m(p[m(r37-61)]-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r37-69)]-5);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r73=m(q[m(m(r0-32)+0)]+61);if(U>>r73&1){return false;}U|=bit(r73);
{int h=m(p[m(r73-61)]-0);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r73-61)]-26);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r79=m(m(r77-61)+56);if(U>>r79&1){return false;}U|=bit(r79);
{int h=m(r79-56);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r15=m(q[m(m(r79-56)+24)]+61);if(U>>r15&1){return false;}U|=bit(r15);
{int h=m(r15-18);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r15-61)]-24);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r15-18);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r15-69)]-0);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r8=m(q[m(m(r79-56)+26)]+69);if(U>>r8&1){return false;}U|=bit(r8);
{int h=m(r8-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r8-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r8-69)]-26);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r59=m(m(p[m(r57-61)]-20)+52);if(U>>r59&1){return false;}U|=bit(r59);
{int h=m(r59-52);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r10=m(m(r59-52)+57);if(U>>r10&1){return false;}U|=bit(r10);
{int h=m(p[m(r10-61)]-25);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r10-61)]-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r10-57);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r10-62);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r5=m(q[m(m(r59-52)+22)]+69);if(U>>r5&1){return false;}U|=bit(r5);
{int h=m(r5-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r5-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r5-69)]-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r5-69)]-27);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r5!=m(q[m(m(r10-62)+27)]+69)){return false;}
if(r5!=m(q[m(m(r10-57)+22)]+69)){return false;}
int r31=m(m(r49-49)+54);if(U>>r31&1){return false;}U|=bit(r31);
{int h=m(r31-54);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r56=m(m(r54-35)+40);if(U>>r56&1){return false;}U|=bit(r56);
{int h=m(r56-40);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r82=m(q[m(m(r43-55)+23)]+61);if(U>>r82&1){return false;}U|=bit(r82);
{int h=m(p[m(r82-61)]-23);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r33=m(q[m(m(r20-36)+4)]+61);if(U>>r33&1){return false;}U|=bit(r33);
{int h=m(p[m(r33-61)]-4);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(pop(H)<=37)return true;
return false;}
bool f12(int*p,int*q){mask H=1,U=0;if(!p[0])return false;
int r30=61;if(U>>r30&1){return false;}U|=bit(r30);
{int h=m(r30-27);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r30-70)]-5);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r15=70;if(U>>r15&1){return false;}U|=bit(r15);
{int h=m(r15-18);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r15-61)]-24);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r15-18);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r20=m(m(p[m(r30-70)]-5)+36);if(U>>r20&1){return false;}U|=bit(r20);
{int h=m(r20-36);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r20-70)]-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r20-70)]-37);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r42=m(m(p[m(r20-70)]-12)+43);if(U>>r42&1){return false;}U|=bit(r42);
{int h=m(r42-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r42-43);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r42-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r42-70)]-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r42-70)]-20);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r29=m(m(r42-43)+48);if(U>>r29&1){return false;}U|=bit(r29);
{int h=m(r29-7);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-25);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-7);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r29-48);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r26=m(m(p[m(r42-70)]-20)+51);if(U>>r26&1){return false;}U|=bit(r26);
{int h=m(r26-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r26-51);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r26-60);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r26-70)]-23);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r26-70)]-41);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
if(r42!=m(q[m(m(r26-34)+3)]+70)){return false;}
int r64=m(m(p[m(r26-70)]-23)+54);if(U>>r64&1){return false;}U|=bit(r64);
{int h=m(r64-54);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-59);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r64-61)]-6);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-47);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r64-50);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r64-70)]-31);if(!h||h==p[0]){return false;}H|=bit(h);}
if(pop((H>>1)&H)>1){return false;}
int r48=m(m(r64-50)+45);if(U>>r48&1){return false;}U|=bit(r48);
{int h=m(r48-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-42);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-45);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r48-29);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r64!=m(m(r48-42)+47)){return false;}
if(r64!=m(m(r48-45)+50)){return false;}
if(r64!=m(m(r48-42)+47)){return false;}
int r62=m(q[m(m(r64-54)+22)]+61);if(U>>r62&1){return false;}U|=bit(r62);
{int h=m(r62-4);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r62-13);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r62-61)]-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r62-61)]-27);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r62-61)]-37);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r62-4);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r62-13);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r62!=m(q[m(m(r64-59)+27)]+61)){return false;}
if(r62!=m(q[m(m(r64-54)+22)]+61)){return false;}
int r21=m(m(p[m(r64-61)]-6)+38);if(U>>r21&1){return false;}U|=bit(r21);
{int h=m(r21-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r21-38);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r21-61)]-14);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r21-69);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r13=m(m(p[m(r21-61)]-14)+46);if(U>>r13&1){return false;}U|=bit(r13);
{int h=m(r13-5);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-46);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r13-61)]-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r13-61)]-16);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-5);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-22);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-46);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r13-55);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r44=m(m(r13-55)+50);if(U>>r44&1){return false;}U|=bit(r44);
{int h=m(r44-41);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r44-50);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r44-61)]-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r44-70)]-34);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r13!=m(m(r44-41)+46)){return false;}
if(r13!=m(m(r44-50)+55)){return false;}
if(r13!=m(m(r44-41)+46)){return false;}
int r19=m(m(p[m(r13-61)]-16)+48);if(U>>r19&1){return false;}U|=bit(r19);
{int h=m(r19-31);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r19-44);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r19-48);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r19-41);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r13!=m(q[m(m(r19-44)+12)]+61)){return false;}
if(r13!=m(q[m(m(r19-48)+16)]+61)){return false;}
if(r13!=m(q[m(m(r19-44)+12)]+61)){return false;}
if(r19!=m(m(r20-36)+41)){return false;}
int r49=m(m(r19-48)+53);if(U>>r49&1){return false;}U|=bit(r49);
{int h=m(r49-23);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-49);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-23);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-36);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-49);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r49-53);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r49!=m(m(r19-44)+49)){return false;}
if(r49!=m(m(r19-48)+53)){return false;}
if(r49!=m(m(r19-44)+49)){return false;}
if(r49!=m(m(r19-31)+36)){return false;}
int r72=m(q[m(m(r44-50)+19)]+70);if(U>>r72&1){return false;}U|=bit(r72);
{int h=m(r72-58);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r72-61)]-31);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r72-70)]-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r72-70)]-19);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r72!=m(q[m(m(r44-41)+10)]+70)){return false;}
if(r72!=m(q[m(m(r13-55)+19)]+70)){return false;}
if(r72!=m(q[m(m(r13-46)+10)]+70)){return false;}
int r57=m(q[m(m(r48-45)+14)]+70);if(U>>r57&1){return false;}U|=bit(r57);
{int h=m(p[m(r57-61)]-20);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r57-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r57-70)]-11);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r57-70)]-14);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r57!=m(q[m(m(r48-42)+11)]+70)){return false;}
if(r57!=m(q[m(m(r64-50)+14)]+70)){return false;}
if(r57!=m(q[m(m(r64-47)+11)]+70)){return false;}
int r24=m(m(r64-54)+59);if(U>>r24&1){return false;}U|=bit(r24);
{int h=m(r24-8);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r24-8);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r24-59);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r16=m(m(r26-51)+56);if(U>>r16&1){return false;}U|=bit(r16);
{int h=m(r16-39);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r16-56);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r16-70)]-33);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r42!=m(q[m(m(r16-56)+20)]+70)){return false;}
if(r42!=m(q[m(m(r16-39)+3)]+70)){return false;}
if(r16!=m(m(r26-34)+39)){return false;}
if(r16!=m(m(r26-51)+56)){return false;}
if(r16!=m(m(r26-34)+39)){return false;}
int r9=m(q[m(m(r49-49)+17)]+61);if(U>>r9&1){return false;}U|=bit(r9);
{int h=m(p[m(r9-61)]-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r9-61)]-38);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r9-28);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r23=m(q[m(m(r19-48)+17)]+70);if(U>>r23&1){return false;}U|=bit(r23);
{int h=m(p[m(r23-61)]-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r23-70)]-13);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r23-70)]-17);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r23!=m(q[m(m(r19-44)+13)]+70)){return false;}
if(r23!=m(q[m(m(p[m(r13-61)]-16)+17)]+70)){return false;}
if(r23!=m(q[m(m(p[m(r13-61)]-12)+13)]+70)){return false;}
if(r23!=m(q[m(m(r49-53)+17)]+70)){return false;}
if(r23!=m(q[m(m(r49-49)+13)]+70)){return false;}
int r25=m(m(p[m(r23-61)]-1)+33);if(U>>r25&1){return false;}U|=bit(r25);
{int h=m(r25-33);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r25-61)]-5);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r25-70)]-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r25-70)]-39);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r77=m(q[m(m(r25-33)+2)]+70);if(U>>r77&1){return false;}U|=bit(r77);
{int h=m(r77-53);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r77-61);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r77-70)]-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r77-70)]-29);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r34=m(q[m(m(r77-53)+21)]+61);if(U>>r34&1){return false;}U|=bit(r34);
{int h=m(p[m(r34-61)]-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r34-61)]-39);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r34-66);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r34-70)]-46);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r45=m(m(r77-53)+58);if(U>>r45&1){return false;}U|=bit(r45);
{int h=m(r45-58);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r45-70)]-28);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r45-70)]-42);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r14=m(m(p[m(r25-61)]-5)+37);if(U>>r14&1){return false;}U|=bit(r14);
{int h=m(r14-15);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r14-37);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r14-15);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r47=m(m(r14-37)+42);if(U>>r47&1){return false;}U|=bit(r47);
{int h=m(r47-40);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r47-47);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r47-42);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r6=m(m(r47-47)+52);if(U>>r6&1){return false;}U|=bit(r6);
{int h=m(p[m(r6-61)]-3);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r6-45);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r6-52);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r6!=m(m(r47-40)+45)){return false;}
if(r6!=m(m(r47-47)+52)){return false;}
if(r6!=m(m(r47-40)+45)){return false;}
int r54=m(m(p[m(r6-61)]-3)+35);if(U>>r54&1){return false;}U|=bit(r54);
{int h=m(r54-35);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r54-67);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r54-70)]-27);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r54-70)]-35);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r68=m(q[m(m(r47-47)+15)]+61);if(U>>r68&1){return false;}U|=bit(r68);
{int h=m(p[m(r68-61)]-8);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r68-61)]-15);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r68-61)]-36);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r68!=m(q[m(m(r47-40)+8)]+61)){return false;}
if(r68!=m(q[m(m(r47-47)+15)]+61)){return false;}
if(r68!=m(q[m(m(r47-40)+8)]+61)){return false;}
int r52=m(m(r64-33)+27);if(U>>r52&1){return false;}U|=bit(r52);
{int h=m(r52-28);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r52-27);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r43=m(m(r26-60)+55);if(U>>r43&1){return false;}U|=bit(r43);
{int h=m(r43-55);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r43-61)]-35);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r78=m(q[m(m(r43-55)+24)]+70);if(U>>r78&1){return false;}U|=bit(r78);
{int h=m(r78-19);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r78-19);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r78-37);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r78-70)]-24);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r63=m(m(r13-46)+51);if(U>>r63&1){return false;}U|=bit(r63);
{int h=m(r63-51);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r63-70)]-38);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r40=m(m(r21-38)+43);if(U>>r40&1){return false;}U|=bit(r40);
{int h=m(r40-35);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r40-43);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r40!=m(m(r21-38)+43)){return false;}
if(r40!=m(m(r21-30)+35)){return false;}
int r3=m(m(r25-33)+38);if(U>>r3&1){return false;}U|=bit(r3);
{int h=m(r3-38);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r3-70)]-22);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r3!=m(q[m(m(r77-53)+22)]+70)){return false;}
int r0=m(m(r78-37)+32);if(U>>r0&1){return false;}U|=bit(r0);
{int h=m(r0-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r0-70)]-7);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r0!=m(q[m(m(r21-38)+7)]+70)){return false;}
int r66=m(q[m(m(r0-32)+1)]+70);if(U>>r66&1){return false;}U|=bit(r66);
{int h=m(r66-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-1);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-12);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r66-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r66-70)]-1);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r67=m(q[m(m(r26-51)+19)]+61);if(U>>r67&1){return false;}U|=bit(r67);
{int h=m(p[m(r67-61)]-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r67-61)]-19);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r42!=m(q[m(m(p[m(r67-61)]-19)+20)]+70)){return false;}
if(r42!=m(q[m(m(p[m(r67-61)]-2)+3)]+70)){return false;}
if(r67!=m(q[m(m(r26-34)+2)]+61)){return false;}
if(r67!=m(q[m(m(r26-51)+19)]+61)){return false;}
if(r67!=m(q[m(m(r26-34)+2)]+61)){return false;}
int r46=m(q[m(m(r44-50)+18)]+61);if(U>>r46&1){return false;}U|=bit(r46);
{int h=m(p[m(r46-61)]-9);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r46-61)]-18);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r72!=m(q[m(m(p[m(r46-61)]-18)+19)]+70)){return false;}
if(r72!=m(q[m(m(p[m(r46-61)]-9)+10)]+70)){return false;}
if(r46!=m(q[m(m(r44-41)+9)]+61)){return false;}
if(r46!=m(q[m(m(r44-50)+18)]+61)){return false;}
if(r46!=m(q[m(m(r44-41)+9)]+61)){return false;}
int r18=m(q[m(m(r49-49)+18)]+70);if(U>>r18&1){return false;}U|=bit(r18);
{int h=m(p[m(r18-61)]-40);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r18-70)]-18);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r41=m(q[m(m(r47-47)+16)]+70);if(U>>r41&1){return false;}U|=bit(r41);
{int h=m(p[m(r41-70)]-9);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r41-70)]-16);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r41!=m(q[m(m(r47-40)+9)]+70)){return false;}
if(r41!=m(q[m(m(p[m(r68-61)]-15)+16)]+70)){return false;}
if(r41!=m(q[m(m(p[m(r68-61)]-8)+9)]+70)){return false;}
if(r41!=m(q[m(m(r6-52)+16)]+70)){return false;}
if(r41!=m(q[m(m(r6-45)+9)]+70)){return false;}
int r65=m(q[m(m(r13-46)+15)]+70);if(U>>r65&1){return false;}U|=bit(r65);
{int h=m(p[m(r65-61)]-30);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r65-70)]-15);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r17=m(q[m(m(r48-45)+13)]+61);if(U>>r17&1){return false;}U|=bit(r17);
{int h=m(p[m(r17-61)]-10);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r17-61)]-13);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r57!=m(q[m(m(p[m(r17-61)]-13)+14)]+70)){return false;}
if(r57!=m(q[m(m(p[m(r17-61)]-10)+11)]+70)){return false;}
if(r17!=m(q[m(m(r48-42)+10)]+61)){return false;}
if(r17!=m(q[m(m(r48-45)+13)]+61)){return false;}
if(r17!=m(q[m(m(r48-42)+10)]+61)){return false;}
int r36=m(q[m(m(r42-43)+11)]+61);if(U>>r36&1){return false;}U|=bit(r36);
{int h=m(p[m(r36-61)]-11);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r36-0);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r22=m(q[m(m(r14-37)+6)]+70);if(U>>r22&1){return false;}U|=bit(r22);
{int h=m(r22-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r22-70)]-6);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r37=m(q[m(m(r54-35)+4)]+70);if(U>>r37&1){return false;}U|=bit(r37);
{int h=m(p[m(r37-61)]-32);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r37-70)]-4);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r73=m(q[m(m(r0-32)+0)]+61);if(U>>r73&1){return false;}U|=bit(r73);
{int h=m(p[m(r73-61)]-0);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r73-61)]-26);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r79=m(m(p[m(r15-61)]-24)+56);if(U>>r79&1){return false;}U|=bit(r79);
{int h=m(r79-56);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r77!=m(m(r79-56)+61)){return false;}
int r8=m(q[m(m(r79-56)+25)]+70);if(U>>r8&1){return false;}U|=bit(r8);
{int h=m(r8-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r8-17);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r8-70)]-25);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r59=m(m(p[m(r57-61)]-20)+52);if(U>>r59&1){return false;}U|=bit(r59);
{int h=m(r59-52);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r10=m(m(r59-52)+57);if(U>>r10&1){return false;}U|=bit(r10);
{int h=m(p[m(r10-61)]-25);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r10-61)]-34);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r10-57);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r10-62);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r5=m(q[m(m(r59-52)+21)]+70);if(U>>r5&1){return false;}U|=bit(r5);
{int h=m(r5-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(r5-2);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r5-70)]-21);if(!h||h==p[0]){return false;}H|=bit(h);}
{int h=m(p[m(r5-70)]-26);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(r5!=m(q[m(m(r10-62)+26)]+70)){return false;}
if(r5!=m(q[m(m(r10-57)+21)]+70)){return false;}
int r31=m(m(r49-49)+54);if(U>>r31&1){return false;}U|=bit(r31);
{int h=m(r31-54);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r56=m(m(r54-35)+40);if(U>>r56&1){return false;}U|=bit(r56);
{int h=m(r56-40);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r82=m(q[m(m(r43-55)+23)]+61);if(U>>r82&1){return false;}U|=bit(r82);
{int h=m(p[m(r82-61)]-23);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
int r33=m(q[m(m(r20-36)+4)]+61);if(U>>r33&1){return false;}U|=bit(r33);
{int h=m(p[m(r33-61)]-4);if(!h||h==p[0]){return false;}H|=bit(h);}
if(((H>>1)&H)&~bit(m(r48-29))){return false;}
if(pop(H)<=37)return true;
return false;}
bool (*check[])(int*,int*)={f0,f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f11,f12};
