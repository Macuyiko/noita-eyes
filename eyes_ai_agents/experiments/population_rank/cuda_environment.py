"""Wheel-owned Windows CUDA paths; thin environment helper, no analysis data."""
import os
import importlib.metadata as metadata
from pathlib import Path
_handles=[]
root=Path(metadata.distribution('nvidia-cuda-runtime').locate_file('nvidia/cu13'))
assert (root/'include/cuda.h').is_file()
os.environ['CUDA_PATH']=str(root)
for rel in ('bin/x86_64','bin'):
    directory=root/rel
    if directory.is_dir():
        _handles.append(os.add_dll_directory(str(directory)))
        os.environ['PATH']=str(directory)+os.pathsep+os.environ.get('PATH','')
os.environ.setdefault('CUPY_CACHE_DIR',str(Path(__file__).resolve().parent/'cupy_cache'))
