# Incremental replay constraints

If the dense CP recovery gate times out, use a separate
35-second cumulative budget per case. Start with necessary
consecutive-repeat tracks, then add shortest violated
unequal-output tracks after literal simulation of each
candidate. Stop on exact replay, exhausted budget or
infeasibility. Run the identical plant gate before W1.
Use the same frozen flank replay as the dense model.
