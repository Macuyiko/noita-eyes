#!/bin/sh
set -eu
cp /cases/path_TT_eyes.cnf /tmp/path-tt.cnf
sha256sum /tmp/path-tt.cnf
rc=0
timeout --signal=TERM 150 /opt/painless/solvers/cadical/build/cadical --lrat /tmp/path-tt.cnf /tmp/path-tt.lrat || rc="$?"
printf 'solve_exit %s\n' "$rc"
if [ "$rc" != 20 ]; then
    exit "$rc"
fi
sha256sum /tmp/path-tt.lrat
checker=0
timeout --signal=TERM 140 /out/lrat-trim /tmp/path-tt.cnf /tmp/path-tt.lrat || checker="$?"
printf 'checker_exit %s\n' "$checker"
exit "$checker"
