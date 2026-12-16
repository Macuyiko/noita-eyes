#!/bin/sh
set -eu
cp "/in/$1.cnf" /tmp/case.cnf
sha256sum /tmp/case.cnf
code=0
timeout --signal=TERM 180 /opt/painless/solvers/cadical/build/cadical --lrat /tmp/case.cnf /tmp/full.lrat || code="$?"
printf 'solve_exit %s\n' "$code"
if [ "$code" != 20 ]; then
    exit "$code"
fi
code=0
timeout --signal=TERM 65 /tools/lrat-trim /tmp/case.cnf /tmp/full.lrat /tmp/cert.lrat || code="$?"
printf 'full_check_exit %s\n' "$code"
if [ "$code" != 20 ]; then
    exit "$code"
fi
code=0
timeout --signal=TERM 20 /tools/lrat-trim /tmp/case.cnf /tmp/cert.lrat || code="$?"
printf 'trim_check_exit %s\n' "$code"
if [ "$code" != 20 ]; then
    exit "$code"
fi
sha256sum /tmp/cert.lrat
gzip -1 /tmp/cert.lrat
sha256sum /tmp/cert.lrat.gz
exit 20
