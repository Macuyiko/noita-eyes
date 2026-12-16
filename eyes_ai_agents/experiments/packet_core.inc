int zero=m(p[0]+cut); if(!zero)return false;
mask H=1,U=0;
int r54=m(0+67);if(U>>r54&1)return false;U|=mask(1)<<r54;
{int h=m(p[m(r54-67)]+cut-30);if(!h||h==zero)return false;H|=mask(1)<<h;}
{int h=m(p[m(r54-67)]+cut-38);if(!h||h==zero)return false;H|=mask(1)<<h;}
{int h=m(p[m(r54-25)]+cut-9);if(!h||h==zero)return false;H|=mask(1)<<h;}
if(H&(H>>1))return false;
int r29=m(0+25);if(U>>r29&1)return false;U|=mask(1)<<r29;
{int h=m(r29-7);if(!h||h==zero)return false;H|=mask(1)<<h;}
{int h=m(r29-21);if(!h||h==zero)return false;H|=mask(1)<<h;}
{int h=m(r29-48);if(!h||h==zero)return false;H|=mask(1)<<h;}
{int h=m(r29-7);if(!h||h==zero)return false;H|=mask(1)<<h;}
{int h=m(r29-21);if(!h||h==zero)return false;H|=mask(1)<<h;}
if(H&(H>>1))return false;
int r1=m(q[m(0+34-cut)]+25);if(U>>r1&1)return false;U|=mask(1)<<r1;
{int h=m(r1-24);if(!h||h==zero)return false;H|=mask(1)<<h;}
{int h=m(r1-24);if(!h||h==zero)return false;H|=mask(1)<<h;}
if(H&(H>>1))return false;
int r56=m(m(p[m(r54-25)]+cut-9)+40);if(U>>r56&1)return false;U|=mask(1)<<r56;
{int h=m(r56-40);if(!h||h==zero)return false;H|=mask(1)<<h;}
if(H&(H>>1))return false;
int r6=m(q[m(q[m(m(p[m(r54-25)]+cut-9)+4-cut)]+34-cut)]+25);if(U>>r6&1)return false;U|=mask(1)<<r6;
{int h=m(r6-45);if(!h||h==zero)return false;H|=mask(1)<<h;}
{int h=m(r6-52);if(!h||h==zero)return false;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r6-25)]+cut-34)]+cut-4);if(!h||h==zero)return false;H|=mask(1)<<h;}
if(H&(H>>1))return false;
int r41=m(q[m(m(r6-45)+12-cut)]+67);if(U>>r41&1)return false;U|=mask(1)<<r41;
{int h=m(p[m(r41-67)]+cut-12);if(!h||h==zero)return false;H|=mask(1)<<h;}
{int h=m(p[m(r41-67)]+cut-19);if(!h||h==zero)return false;H|=mask(1)<<h;}
if(H&(H>>1))return false;
if(r41!=m(q[m(m(r6-52)+19-cut)]+67))return false;
int r47=m(q[m(m(r6-45)+14-cut)]+25);if(U>>r47&1)return false;U|=mask(1)<<r47;
{int h=m(r47-42);if(!h||h==zero)return false;H|=mask(1)<<h;}
{int h=m(p[m(r47-25)]+cut-14);if(!h||h==zero)return false;H|=mask(1)<<h;}
{int h=m(p[m(r47-25)]+cut-21);if(!h||h==zero)return false;H|=mask(1)<<h;}
if(H&(H>>1))return false;
if(r6!=m(m(p[m(r47-25)]+cut-21)+52))return false;
int r68=m(q[m(q[m(m(p[m(r47-25)]+cut-14)+9-cut)]+34-cut)]+25);if(U>>r68&1)return false;U|=mask(1)<<r68;
{int h=m(p[m(p[m(r68-25)]+cut-34)]+cut-9);if(!h||h==zero)return false;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r68-25)]+cut-34)]+cut-16);if(!h||h==zero)return false;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r68-25)]+cut-34)]+cut-37);if(!h||h==zero)return false;H|=mask(1)<<h;}
if(H&(H>>1))return false;
if(r68!=m(q[m(q[m(m(p[m(r47-25)]+cut-21)+16-cut)]+34-cut)]+25))return false;
if(r41!=m(q[m(m(p[m(p[m(r68-25)]+cut-34)]+cut-9)+12-cut)]+67))return false;
if(r41!=m(q[m(m(p[m(p[m(r68-25)]+cut-34)]+cut-16)+19-cut)]+67))return false;
int r37=m(q[m(m(p[m(r54-25)]+cut-9)+7-cut)]+67);if(U>>r37&1)return false;U|=mask(1)<<r37;
{int h=m(p[m(r37-67)]+cut-7);if(!h||h==zero)return false;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r37-25)]+cut-34)]+cut-33);if(!h||h==zero)return false;H|=mask(1)<<h;}
if(H&(H>>1))return false;
int r42=m(q[m(m(r29-48)+17-cut)]+25);if(U>>r42&1)return false;U|=mask(1)<<r42;
{int h=m(r42-10);if(!h||h==zero)return false;H|=mask(1)<<h;}
{int h=m(p[m(r42-67)]+cut-6);if(!h||h==zero)return false;H|=mask(1)<<h;}
{int h=m(p[m(r42-67)]+cut-23);if(!h||h==zero)return false;H|=mask(1)<<h;}
{int h=m(r42-10);if(!h||h==zero)return false;H|=mask(1)<<h;}
{int h=m(p[m(r42-25)]+cut-17);if(!h||h==zero)return false;H|=mask(1)<<h;}
if(H&(H>>1))return false;
int r16=m(m(p[m(r42-67)]+cut-6)+39);if(U>>r16&1)return false;U|=mask(1)<<r16;
{int h=m(r16-39);if(!h||h==zero)return false;H|=mask(1)<<h;}
{int h=m(r16-56);if(!h||h==zero)return false;H|=mask(1)<<h;}
{int h=m(p[m(r16-67)]+cut-36);if(!h||h==zero)return false;H|=mask(1)<<h;}
if(H&(H>>1))return false;
if(r42!=m(q[m(m(r16-56)+23-cut)]+67))return false;
int r26=m(q[m(m(r16-39)+8-cut)]+25);if(U>>r26&1)return false;U|=mask(1)<<r26;
{int h=m(r26-60);if(!h||h==zero)return false;H|=mask(1)<<h;}
{int h=m(p[m(r26-67)]+cut-26);if(!h||h==zero)return false;H|=mask(1)<<h;}
{int h=m(p[m(r26-67)]+cut-44);if(!h||h==zero)return false;H|=mask(1)<<h;}
{int h=m(p[m(r26-25)]+cut-8);if(!h||h==zero)return false;H|=mask(1)<<h;}
{int h=m(p[m(r26-25)]+cut-25);if(!h||h==zero)return false;H|=mask(1)<<h;}
if(H&(H>>1))return false;
if(r16!=m(m(p[m(r26-25)]+cut-25)+56))return false;
int r67=m(q[m(q[m(m(p[m(r26-25)]+cut-8)+3-cut)]+34-cut)]+25);if(U>>r67&1)return false;U|=mask(1)<<r67;
{int h=m(p[m(p[m(r67-25)]+cut-34)]+cut-3);if(!h||h==zero)return false;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r67-25)]+cut-34)]+cut-20);if(!h||h==zero)return false;H|=mask(1)<<h;}
if(H&(H>>1))return false;
if(r67!=m(q[m(q[m(m(p[m(r26-25)]+cut-25)+20-cut)]+34-cut)]+25))return false;
if(r42!=m(q[m(m(p[m(p[m(r67-25)]+cut-34)]+cut-3)+6-cut)]+67))return false;
if(r42!=m(q[m(m(p[m(p[m(r67-25)]+cut-34)]+cut-20)+23-cut)]+67))return false;
int r36=m(q[m(q[m(m(p[m(r42-25)]+cut-17)+12-cut)]+34-cut)]+25);if(U>>r36&1)return false;U|=mask(1)<<r36;
{int h=m(r36-0);if(!h||h==zero)return false;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r36-25)]+cut-34)]+cut-12);if(!h||h==zero)return false;H|=mask(1)<<h;}
if(H&(H>>1))return false;
int r20=m(q[m(m(p[m(r42-25)]+cut-17)+15-cut)]+67);if(U>>r20&1)return false;U|=mask(1)<<r20;
{int h=m(p[m(r20-67)]+cut-15);if(!h||h==zero)return false;H|=mask(1)<<h;}
{int h=m(p[m(r20-67)]+cut-40);if(!h||h==zero)return false;H|=mask(1)<<h;}
{int h=m(p[m(r20-25)]+cut-10);if(!h||h==zero)return false;H|=mask(1)<<h;}
if(H&(H>>1))return false;
return __builtin_popcountll(H)+__builtin_popcountll(H>>64)<=37;