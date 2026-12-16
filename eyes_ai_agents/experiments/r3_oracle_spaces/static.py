from pathlib import Path
p=Path(__file__).resolve().parent
src=(p.parent/'r3_prefix_tree/seeded.cpp').read_text()
src=src.replace('int walk(State root,vector<Active>& waiting){','int walk(State root,vector<Active>& waiting,Mask zero=0,Mask other=0){')
src=src.replace('Mask mask=0;for(int p=0;p<j.k;p++)mask|=Mask(1)<<a.origins[p];','''Mask mask=0;
            for(int p=0;p<j.k;p++){
                if(p==0 && (other>>a.c&1))continue;
                if(p!=0 && (zero>>a.c&1))continue;
                mask|=Mask(1)<<a.origins[p];
            }''')
src=src.replace('for(bool space:{false,true}){','''for(bool space:{false,true}){
            Mask symbol=Mask(1)<<a.c;
            if((space?other:zero)&symbol)continue;''')
src=src.replace('int result=walk(updated,copy);','int result=walk(updated,copy,zero|(space?symbol:0),other|(space?0:symbol));')
(p/'static.cpp').write_text(src)
