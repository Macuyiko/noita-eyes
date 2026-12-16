from inputs import HERE
s=(HERE/'sweep.cpp').read_text()
s=s.replace('bool ok=solve(rows,key,reverse);','''int low=1,high=key.k+1;
        while(low<high){
            auto mid=(low+high)/2;auto narrow=key;narrow.k=mid;
            if(solve(rows,narrow,reverse))high=mid;else low=mid+1;
        }''').replace('<<ok<<endl','<<low<<endl')
(HERE/'frontier.cpp').write_text(s)
