import prior_oracle
from prior_oracle import encrypt,literal_decode,parse_model,scan_cnf,bits_value

def physical_model(z,truth):
    out=prior_oracle.physical_model(z,truth)
    for core in z['cores']:
        previous=set(range(len(core['panels'])));seen=set();mainword=[]
        for t,(code,step)in enumerate(zip(core['prefix'],core['steps'])):
            main=[h for h,v in enumerate(step['main'])if truth[v]];assert len(main)==1;main=main[0];mainword.append(main)
            alive={i for i,v in enumerate(step['alive'])if truth[v]};assert alive and alive<=previous
            if t==0:assert alive==previous
            elif code in seen:assert alive==previous
            else:
                assert len(previous-alive)<=1
                assert {i for i,v in enumerate(step['deaths'])if truth[v]}==previous-alive
            for i in alive:assert out['inputs'][core['panels'][i]][1:t+2]==mainword
            seen.add(code);assert len(alive)>=max(1,len(core['panels'])-len(seen)+1);previous=alive
    return out
