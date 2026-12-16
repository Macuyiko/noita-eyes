# Pre-target calibration assertion correction

The initial driver passes its128tiny pair-existence oracles, then stops on
source0before evaluating the actual target or writing result.json. It incorrectly
requires a sparse true source's third-map diagnostic to be LOCAL_SURVIVOR,
although PLAN.md explicitly allows UNRESOLVED when there are fewer than two
fixed independent anchors. This is a calibration assertion error, not a false
affine exclusion or a target result. initial_driver.py preserves that script.

The corrected driver accepts the declared unresolved outcome, adds dense tiny
true third-map cases to exercise positive anchored propagation, and rejects
parameter cases whose different fixed components already collide (a sound
injectivity consequence). Cipher model, normalization, budgets and target maps
are unchanged. Actual evaluation occurs only after these checks pass.

The renaming-control implementation unnecessarily also repeated bounded packing,
instead of only transporting the actual witness as planned. No refit was used
to select/change the primary witness or third-map conclusion. The checker now
explicitly transports/replays the original actual chart under the rename, as
well as checking the extra compatibility chart. This implementation deviation
is not counted as independent target evidence or additional key-selection success.
