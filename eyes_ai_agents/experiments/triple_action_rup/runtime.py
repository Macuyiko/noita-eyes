import hashlib
import json
from pathlib import Path
import numba
import numba._dispatcher
import numpy
import numpy._core._multiarray_umath
import llvmlite
import llvmlite.binding

HERE=Path(__file__).resolve().parent
result=json.loads((HERE/'result.json').read_text())
assert (numba.__version__,numpy.__version__,llvmlite.__version__)==(result['numba'],result['numpy'],result['llvmlite'])
files=[Path(numba._dispatcher.__file__),Path(numpy._core._multiarray_umath.__file__)]+list(Path(llvmlite.binding.__file__).parent.glob('*.dll'))
assert len(files)>=3
out={'numba':numba.__version__,'numpy':numpy.__version__,'llvmlite':llvmlite.__version__,
     'compiled_libraries':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}}
(HERE/'runtime.json').write_text(json.dumps(out,indent=2)+'\n'); print('Pinned compiled runtime libraries:',len(files))
