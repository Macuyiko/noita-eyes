mask H=1,U=0; if(!p[0])return false;
int r54=m(0+67);if(U>>r54&1)return false;U|=mask(1)<<r54;
{int h=m(p[m(r54-67)]-30);if(!h||h==p[0])return false;H|=mask(1)<<h;}
{int h=m(p[m(r54-67)]-38);if(!h||h==p[0])return false;H|=mask(1)<<h;}
{int h=m(p[m(r54-25)]-9);if(!h||h==p[0])return false;H|=mask(1)<<h;}
if(H&(H>>1))return false;
int r29=m(0+25);if(U>>r29&1)return false;U|=mask(1)<<r29;
{int h=m(r29-7);if(!h||h==p[0])return false;H|=mask(1)<<h;}
{int h=m(r29-21);if(!h||h==p[0])return false;H|=mask(1)<<h;}
{int h=m(r29-48);if(!h||h==p[0])return false;H|=mask(1)<<h;}
{int h=m(r29-7);if(!h||h==p[0])return false;H|=mask(1)<<h;}
{int h=m(r29-21);if(!h||h==p[0])return false;H|=mask(1)<<h;}
if(H&(H>>1))return false;
int r1=m(q[m(0+34)]+25);if(U>>r1&1)return false;U|=mask(1)<<r1;
{int h=m(r1-24);if(!h||h==p[0])return false;H|=mask(1)<<h;}
{int h=m(r1-24);if(!h||h==p[0])return false;H|=mask(1)<<h;}
if(H&(H>>1))return false;
int r56=m(m(p[m(r54-25)]-9)+40);if(U>>r56&1)return false;U|=mask(1)<<r56;
{int h=m(r56-40);if(!h||h==p[0])return false;H|=mask(1)<<h;}
if(H&(H>>1))return false;
int r6=m(q[m(q[m(m(p[m(r54-25)]-9)+4)]+34)]+25);if(U>>r6&1)return false;U|=mask(1)<<r6;
{int h=m(r6-45);if(!h||h==p[0])return false;H|=mask(1)<<h;}
{int h=m(r6-52);if(!h||h==p[0])return false;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r6-25)]-34)]-4);if(!h||h==p[0])return false;H|=mask(1)<<h;}
if(H&(H>>1))return false;
int r41=m(q[m(m(r6-45)+12)]+67);if(U>>r41&1)return false;U|=mask(1)<<r41;
{int h=m(p[m(r41-67)]-12);if(!h||h==p[0])return false;H|=mask(1)<<h;}
{int h=m(p[m(r41-67)]-19);if(!h||h==p[0])return false;H|=mask(1)<<h;}
if(H&(H>>1))return false;
if(r41!=m(q[m(m(r6-52)+19)]+67))return false;
int r47=m(q[m(m(r6-45)+14)]+25);if(U>>r47&1)return false;U|=mask(1)<<r47;
{int h=m(r47-42);if(!h||h==p[0])return false;H|=mask(1)<<h;}
{int h=m(p[m(r47-25)]-14);if(!h||h==p[0])return false;H|=mask(1)<<h;}
{int h=m(p[m(r47-25)]-21);if(!h||h==p[0])return false;H|=mask(1)<<h;}
if(H&(H>>1))return false;
if(r6!=m(m(p[m(r47-25)]-21)+52))return false;
int r68=m(q[m(q[m(m(p[m(r47-25)]-14)+9)]+34)]+25);if(U>>r68&1)return false;U|=mask(1)<<r68;
{int h=m(p[m(p[m(r68-25)]-34)]-9);if(!h||h==p[0])return false;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r68-25)]-34)]-16);if(!h||h==p[0])return false;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r68-25)]-34)]-37);if(!h||h==p[0])return false;H|=mask(1)<<h;}
if(H&(H>>1))return false;
if(r68!=m(q[m(q[m(m(p[m(r47-25)]-21)+16)]+34)]+25))return false;
if(r41!=m(q[m(m(p[m(p[m(r68-25)]-34)]-9)+12)]+67))return false;
if(r41!=m(q[m(m(p[m(p[m(r68-25)]-34)]-16)+19)]+67))return false;
int r37=m(q[m(m(p[m(r54-25)]-9)+7)]+67);if(U>>r37&1)return false;U|=mask(1)<<r37;
{int h=m(p[m(r37-67)]-7);if(!h||h==p[0])return false;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r37-25)]-34)]-33);if(!h||h==p[0])return false;H|=mask(1)<<h;}
if(H&(H>>1))return false;
int r42=m(q[m(m(r29-48)+17)]+25);if(U>>r42&1)return false;U|=mask(1)<<r42;
{int h=m(r42-10);if(!h||h==p[0])return false;H|=mask(1)<<h;}
{int h=m(p[m(r42-67)]-6);if(!h||h==p[0])return false;H|=mask(1)<<h;}
{int h=m(p[m(r42-67)]-23);if(!h||h==p[0])return false;H|=mask(1)<<h;}
{int h=m(r42-10);if(!h||h==p[0])return false;H|=mask(1)<<h;}
{int h=m(p[m(r42-25)]-17);if(!h||h==p[0])return false;H|=mask(1)<<h;}
if(H&(H>>1))return false;
int r16=m(m(p[m(r42-67)]-6)+39);if(U>>r16&1)return false;U|=mask(1)<<r16;
{int h=m(r16-39);if(!h||h==p[0])return false;H|=mask(1)<<h;}
{int h=m(r16-56);if(!h||h==p[0])return false;H|=mask(1)<<h;}
{int h=m(p[m(r16-67)]-36);if(!h||h==p[0])return false;H|=mask(1)<<h;}
if(H&(H>>1))return false;
if(r42!=m(q[m(m(r16-56)+23)]+67))return false;
int r26=m(q[m(m(r16-39)+8)]+25);if(U>>r26&1)return false;U|=mask(1)<<r26;
{int h=m(r26-60);if(!h||h==p[0])return false;H|=mask(1)<<h;}
{int h=m(p[m(r26-67)]-26);if(!h||h==p[0])return false;H|=mask(1)<<h;}
{int h=m(p[m(r26-67)]-44);if(!h||h==p[0])return false;H|=mask(1)<<h;}
{int h=m(p[m(r26-25)]-8);if(!h||h==p[0])return false;H|=mask(1)<<h;}
{int h=m(p[m(r26-25)]-25);if(!h||h==p[0])return false;H|=mask(1)<<h;}
if(H&(H>>1))return false;
if(r16!=m(m(p[m(r26-25)]-25)+56))return false;
int r67=m(q[m(q[m(m(p[m(r26-25)]-8)+3)]+34)]+25);if(U>>r67&1)return false;U|=mask(1)<<r67;
{int h=m(p[m(p[m(r67-25)]-34)]-3);if(!h||h==p[0])return false;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r67-25)]-34)]-20);if(!h||h==p[0])return false;H|=mask(1)<<h;}
if(H&(H>>1))return false;
if(r67!=m(q[m(q[m(m(p[m(r26-25)]-25)+20)]+34)]+25))return false;
if(r42!=m(q[m(m(p[m(p[m(r67-25)]-34)]-3)+6)]+67))return false;
if(r42!=m(q[m(m(p[m(p[m(r67-25)]-34)]-20)+23)]+67))return false;
int r36=m(q[m(q[m(m(p[m(r42-25)]-17)+12)]+34)]+25);if(U>>r36&1)return false;U|=mask(1)<<r36;
{int h=m(r36-0);if(!h||h==p[0])return false;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r36-25)]-34)]-12);if(!h||h==p[0])return false;H|=mask(1)<<h;}
if(H&(H>>1))return false;
int r20=m(q[m(m(p[m(r42-25)]-17)+15)]+67);if(U>>r20&1)return false;U|=mask(1)<<r20;
{int h=m(p[m(r20-67)]-15);if(!h||h==p[0])return false;H|=mask(1)<<h;}
{int h=m(p[m(r20-67)]-40);if(!h||h==p[0])return false;H|=mask(1)<<h;}
{int h=m(p[m(r20-25)]-10);if(!h||h==p[0])return false;H|=mask(1)<<h;}
if(H&(H>>1))return false;
mask H0=H,U0=U;
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r23=z;if(U>>r23&1)continue;U|=mask(1)<<r23;
{int h=m(p[m(r23-67)]-16);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r23-67)]-20);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r23-25)]-34)]-2);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
int r49=m(m(p[m(r23-67)]-16)+49);if(U>>r49&1)continue;U|=mask(1)<<r49;
{int h=m(r49-23);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r49-36);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r49-49);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r49-53);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r49-23);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r49-25)]-23);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
if(r23!=m(q[m(m(r49-53)+20)]+67))continue;
int r19=m(q[m(m(r49-36)+5)]+25);if(U>>r19&1)continue;U|=mask(1)<<r19;
{int h=m(r19-41);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r19-25)]-5);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r19-25)]-18);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r19-25)]-22);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
if(r49!=m(m(p[m(r19-25)]-18)+49))continue;
if(r49!=m(m(p[m(r19-25)]-22)+53))continue;
int r13=m(q[m(q[m(m(p[m(r19-25)]-18)+13)]+34)]+25);if(U>>r13&1)continue;U|=mask(1)<<r13;
{int h=m(r13-5);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r13-22);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r13-46);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r13-55);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r13-5);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r13-22);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r13-25)]-20);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r13-25)]-34)]-13);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r13-25)]-34)]-17);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
int r72=m(q[m(m(r13-46)+13)]+67);if(U>>r72&1)continue;U|=mask(1)<<r72;
{int h=m(p[m(r72-67)]-13);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r72-67)]-22);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r72-25)]-32);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r72-25)]-34)]-32);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
if(r72!=m(q[m(m(r13-55)+22)]+67))continue;
int r44=m(q[m(m(r13-46)+15)]+25);if(U>>r44&1)continue;U|=mask(1)<<r44;
{int h=m(p[m(r44-67)]-37);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r44-25)]-15);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r44-25)]-24);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r44-25)]-34)]-34);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
if(r13!=m(m(p[m(r44-25)]-24)+55))continue;
int r46=m(q[m(q[m(m(p[m(r44-25)]-15)+10)]+34)]+25);if(U>>r46&1)continue;U|=mask(1)<<r46;
{int h=m(p[m(p[m(r46-25)]-34)]-10);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r46-25)]-34)]-19);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
if(r13!=m(q[m(q[m(m(p[m(r19-25)]-22)+17)]+34)]+25))continue;
if(r46!=m(q[m(q[m(m(p[m(r44-25)]-24)+19)]+34)]+25))continue;
if(r72!=m(q[m(m(p[m(p[m(r46-25)]-34)]-10)+13)]+67))continue;
if(r23!=m(q[m(m(p[m(p[m(r13-25)]-34)]-13)+16)]+67))continue;
if(r23!=m(q[m(m(p[m(p[m(r13-25)]-34)]-17)+20)]+67))continue;
if(r72!=m(q[m(m(p[m(p[m(r46-25)]-34)]-19)+22)]+67))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r64=z;if(U>>r64&1)continue;U|=mask(1)<<r64;
{int h=m(r64-33);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r64-47);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r64-50);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r64-67)]-34);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r64-25)]-28);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r64-25)]-33);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r64-25)]-34)]-7);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
int r57=m(q[m(m(r64-47)+14)]+67);if(U>>r57&1)continue;U|=mask(1)<<r57;
{int h=m(r57-34);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r57-67)]-14);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r57-67)]-17);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r57-25)]-34)]-21);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
if(r57!=m(q[m(m(r64-50)+17)]+67))continue;
int r48=m(q[m(m(r64-47)+16)]+25);if(U>>r48&1)continue;U|=mask(1)<<r48;
{int h=m(r48-3);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r48-29);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r48-3);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r48-25)]-16);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r48-25)]-19);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
if(r64!=m(m(p[m(r48-25)]-19)+50))continue;
int r17=m(q[m(q[m(m(p[m(r48-25)]-16)+11)]+34)]+25);if(U>>r17&1)continue;U|=mask(1)<<r17;
{int h=m(p[m(p[m(r17-25)]-34)]-11);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r17-25)]-34)]-14);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
if(r17!=m(q[m(q[m(m(p[m(r48-25)]-19)+14)]+34)]+25))continue;
int r62=m(q[m(q[m(m(p[m(r64-25)]-28)+23)]+34)]+25);if(U>>r62&1)continue;U|=mask(1)<<r62;
{int h=m(r62-4);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r62-13);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r62-4);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r62-13);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r62-25)]-34)]-23);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r62-25)]-34)]-28);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r62-25)]-34)]-38);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
if(r62!=m(q[m(q[m(m(p[m(r64-25)]-33)+28)]+34)]+25))continue;
if(r57!=m(q[m(m(p[m(p[m(r17-25)]-34)]-11)+14)]+67))continue;
if(r57!=m(q[m(m(p[m(p[m(r17-25)]-34)]-14)+17)]+67))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r5=z;if(U>>r5&1)continue;U|=mask(1)<<r5;
{int h=m(r5-2);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r5-67)]-24);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r5-67)]-29);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r5-2);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
int r10=m(m(p[m(r5-67)]-24)+57);if(U>>r10&1)continue;U|=mask(1)<<r10;
{int h=m(r10-57);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r10-62);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r10-25)]-34)]-26);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r10-25)]-34)]-35);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
if(r5!=m(q[m(m(r10-62)+29)]+67))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r21=z;if(U>>r21&1)continue;U|=mask(1)<<r21;
{int h=m(p[m(r21-67)]-1);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r21-25)]-4);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r21-25)]-12);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r21-25)]-34)]-15);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
int r40=m(m(p[m(r21-25)]-4)+35);if(U>>r40&1)continue;U|=mask(1)<<r40;
{int h=m(r40-35);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r40-43);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
if(r40!=m(m(p[m(r21-25)]-12)+43))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r66=z;if(U>>r66&1)continue;U|=mask(1)<<r66;
{int h=m(r66-1);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r66-12);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r66-30);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r66-67)]-4);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r66-1);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r66-12);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r81=z;if(U>>r81&1)continue;U|=mask(1)<<r81;
{int h=m(r81-16);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r81-64);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r81-16);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r81-25)]-3);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r81-25)]-34)]-8);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r61=z;if(U>>r61&1)continue;U|=mask(1)<<r61;
{int h=m(r61-9);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r61-65);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r61-67)]-35);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r61-9);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r70=z;if(U>>r70&1)continue;U|=mask(1)<<r70;
{int h=m(r70-11);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r70-67)]-0);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r70-11);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r70-25)]-13);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r15=z;if(U>>r15&1)continue;U|=mask(1)<<r15;
{int h=m(r15-18);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r15-67)]-2);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r15-18);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r15-25)]-34)]-25);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r78=z;if(U>>r78&1)continue;U|=mask(1)<<r78;
{int h=m(r78-19);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r78-37);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r78-67)]-27);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r78-19);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r77=z;if(U>>r77&1)continue;U|=mask(1)<<r77;
{int h=m(r77-61);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r77-67)]-5);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r77-67)]-32);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r77-25)]-27);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r34=z;if(U>>r34&1)continue;U|=mask(1)<<r34;
{int h=m(r34-66);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r34-67)]-49);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r34-25)]-34)]-22);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r34-25)]-34)]-40);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r11=z;if(U>>r11&1)continue;U|=mask(1)<<r11;
{int h=m(p[m(r11-67)]-11);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r11-67)]-43);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r11-25)]-0);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r11-25)]-34)]-30);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r25=z;if(U>>r25&1)continue;U|=mask(1)<<r25;
{int h=m(p[m(r25-67)]-33);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r25-67)]-42);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r25-25)]-7);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r25-25)]-34)]-6);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r24=z;if(U>>r24&1)continue;U|=mask(1)<<r24;
{int h=m(r24-8);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r24-59);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r24-8);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r14=z;if(U>>r14&1)continue;U|=mask(1)<<r14;
{int h=m(r14-15);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r14-15);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r14-25)]-11);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r8=z;if(U>>r8&1)continue;U|=mask(1)<<r8;
{int h=m(r8-17);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r8-67)]-28);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r8-17);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r2=z;if(U>>r2&1)continue;U|=mask(1)<<r2;
{int h=m(r2-20);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r2-20);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r2-25)]-34)]-29);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r9=z;if(U>>r9&1)continue;U|=mask(1)<<r9;
{int h=m(r9-28);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r9-25)]-34)]-18);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r9-25)]-34)]-39);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r80=z;if(U>>r80&1)continue;U|=mask(1)<<r80;
{int h=m(r80-31);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r80-44);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r80-0);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r45=z;if(U>>r45&1)continue;U|=mask(1)<<r45;
{int h=m(r45-58);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r45-67)]-31);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r45-67)]-45);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r30=z;if(U>>r30&1)continue;U|=mask(1)<<r30;
{int h=m(p[m(r30-67)]-8);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r30-25)]-1);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r30-25)]-34)]-0);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r75=z;if(U>>r75&1)continue;U|=mask(1)<<r75;
{int h=m(r75-6);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r75-6);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r32=z;if(U>>r32&1)continue;U|=mask(1)<<r32;
{int h=m(r32-14);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(r32-14);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r52=z;if(U>>r52&1)continue;U|=mask(1)<<r52;
{int h=m(r52-27);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r52-25)]-2);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r22=z;if(U>>r22&1)continue;U|=mask(1)<<r22;
{int h=m(r22-32);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r22-67)]-9);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r3=z;if(U>>r3&1)continue;U|=mask(1)<<r3;
{int h=m(r3-38);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r3-67)]-25);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r63=z;if(U>>r63&1)continue;U|=mask(1)<<r63;
{int h=m(r63-51);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r63-67)]-41);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r60=z;if(U>>r60&1)continue;U|=mask(1)<<r60;
{int h=m(r60-63);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r60-67)]-47);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r0=z;if(U>>r0&1)continue;U|=mask(1)<<r0;
{int h=m(p[m(r0-67)]-10);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(r0-25)]-6);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r65=z;if(U>>r65&1)continue;U|=mask(1)<<r65;
{int h=m(p[m(r65-67)]-18);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r65-25)]-34)]-31);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r18=z;if(U>>r18&1)continue;U|=mask(1)<<r18;
{int h=m(p[m(r18-67)]-21);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r18-25)]-34)]-41);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r43=z;if(U>>r43&1)continue;U|=mask(1)<<r43;
{int h=m(p[m(r43-25)]-29);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r43-25)]-34)]-36);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r73=z;if(U>>r73&1)continue;U|=mask(1)<<r73;
{int h=m(p[m(p[m(r73-25)]-34)]-1);if(!h||h==p[0])continue;H|=mask(1)<<h;}
{int h=m(p[m(p[m(r73-25)]-34)]-27);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r69=z;if(U>>r69&1)continue;U|=mask(1)<<r69;
{int h=m(r69-25);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r76=z;if(U>>r76&1)continue;U|=mask(1)<<r76;
{int h=m(r76-26);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r31=z;if(U>>r31&1)continue;U|=mask(1)<<r31;
{int h=m(r31-54);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r4=z;if(U>>r4&1)continue;U|=mask(1)<<r4;
{int h=m(p[m(r4-67)]-3);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r51=z;if(U>>r51&1)continue;U|=mask(1)<<r51;
{int h=m(p[m(r51-67)]-39);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r53=z;if(U>>r53&1)continue;U|=mask(1)<<r53;
{int h=m(p[m(r53-67)]-46);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r38=z;if(U>>r38&1)continue;U|=mask(1)<<r38;
{int h=m(p[m(r38-67)]-48);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r59=z;if(U>>r59&1)continue;U|=mask(1)<<r59;
{int h=m(p[m(r59-25)]-26);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r79=z;if(U>>r79&1)continue;U|=mask(1)<<r79;
{int h=m(p[m(r79-25)]-30);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r28=z;if(U>>r28&1)continue;U|=mask(1)<<r28;
{int h=m(p[m(r28-25)]-31);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r33=z;if(U>>r33&1)continue;U|=mask(1)<<r33;
{int h=m(p[m(p[m(r33-25)]-34)]-5);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
{bool ok=false;for(int z=0;z<83;z++){H=H0;U=U0;
int r82=z;if(U>>r82&1)continue;U|=mask(1)<<r82;
{int h=m(p[m(p[m(r82-25)]-34)]-24);if(!h||h==p[0])continue;H|=mask(1)<<h;}
if(H&(H>>1))continue;
ok=true;break;}if(!ok)return false;}
return true;