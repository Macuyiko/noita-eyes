from joint_loop import *
Q=Path(__file__)
if __name__=='__main__':
    ids=random.Random(2169).sample([i for i,t in enumerate(pool['counts'][1]) if t],24)
    run(Q,[(s,i,'local',5000,j) for j in range(6) for s in (0,1) for i in ids]+[(s,i,k,5000,0,[40,21,26,67,16,42]) for k in ('target','local') for s in (0,1) for i in ids])
