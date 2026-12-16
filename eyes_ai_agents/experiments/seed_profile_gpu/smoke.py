import os
import cuda_environment
from pathlib import Path
HERE=Path(__file__).resolve().parent
os.environ['CUPY_CACHE_DIR']=str(HERE/'cupy_cache')
import cupy as cp
import json
code='extern "C" __global__ void plus_one(int* x) { int i=threadIdx.x; x[i]+=1; }'
k=cp.RawKernel(code,'plus_one',options=('--std=c++17',))
x=cp.arange(32,dtype=cp.int32);k((1,),(32,),(x,));cp.cuda.get_current_stream().synchronize();assert cp.asnumpy(x).tolist()==list(range(1,33))
props=cp.cuda.runtime.getDeviceProperties(0);print(json.dumps(dict(cupy=cp.__version__,runtime=cp.cuda.runtime.runtimeGetVersion(),driver=cp.cuda.runtime.driverGetVersion(),name=props['name'].decode() if isinstance(props['name'],bytes) else props['name'],major=props['major'],minor=props['minor'],memory=props['totalGlobalMem'],smoke='PASS')))
