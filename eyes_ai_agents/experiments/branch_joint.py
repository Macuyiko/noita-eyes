import branch_eleven as be
from branch_extend import *
be.weak=lambda d:trim()
data=[be.build(D,t,u,z)[2]for t in range(60,64)for u in (25,26,27) for z in (10,11,12)]
subprocess.run(['tmp/branch_joint.exe'],input=(str(len(data))+'\n'+'\n'.join(data)+'\n').encode(),check=True)
