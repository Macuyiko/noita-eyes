from joint_loop import *
Q=Path(__file__)
if __name__=='__main__':
    files=[P.with_suffix('.json'),Q.with_name('joint_local.json'),Q.with_name('joint_all.json')]
    jobs=[]
    for f in files:
        for x in json.loads(f.read_bytes())['results']:
            if x['status']=='None':
                j=x['job'];j[3]=50000
                if j not in jobs:jobs.append(j)
    run(Q,jobs)
