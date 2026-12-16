The first post-gate pinned diagnostic stopped before a native solve because
JSON equality coordinates were lists rather than hashable tuple keys.
pin_initial.py preserves it. Only the diagnostic loader converts those
coordinates back to tuples; the original unhinted model/run and failed
recovery outcome remain unchanged.
