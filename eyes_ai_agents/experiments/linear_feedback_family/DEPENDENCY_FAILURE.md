The first preflight command used `--with cupy-cuda13x --with cuda-toolkit`.
It exited1 during import because the nvidia-cuda-runtime distribution was
absent. No preflight proposals, plants or target fits ran. The command was
corrected to explicitly request cuda-toolkit13.4.3, runtime13.4.92,
nvrtc13.4.92 and cupy-cuda13x14.1.1. No model, algorithm, gate or budget changed.
