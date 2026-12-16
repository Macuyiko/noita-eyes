# Infrastructure attempts, before any language fitting

The first offline smoke invocation could not resolve the pinned packages from
the local cache. Cache directory names were not proof of usable cached wheels.
An ordinary online uv invocation downloaded the dependencies successfully;
there was no sandbox network rejection and no escalated retry was needed.

The initial CuPy+NVRTC environment then failed to find CUDA headers. Installing
CuPy's documented ctk extra supplied runtime/header and other CUDA wheels, but
automatic discovery still failed. An explicit wheel-owned CUDA_PATH and Python
DLL search directory fixed header discovery; NVRTC discovery still failed because
the DLLs were under bin/x86_64 while that discovery path inspected bin.

cuda_environment.py adds both existing wheel-owned bin directories to the
process PATH and DLL search directories before importing CuPy. The next smoke
passed. No machine-wide CUDA install, registry edit, creator-source execution,
GPU driver change, or cipher inference was involved. The successful environment
is recorded in preflight.json. CUDA runtime/driver report13020; installed NVRTC
and runtime wheels are13.4.92. The actual FP64 kernel preflight passed with no
kernel corrections after observing correctness results. These smoke failures
are infrastructure failures, not cryptanalytic negatives or recovery attempts.
