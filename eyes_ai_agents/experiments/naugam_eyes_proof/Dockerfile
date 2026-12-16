FROM eyes-painless-n825:latest
RUN cp -a /opt/painless/solvers/kissat /opt/kissat-proof && cd /opt/kissat-proof && ./configure && make -j8 && gcc -O2 -o /opt/drat-trim /opt/painless/solvers/cadical/test/cnf/drat-trim.c
ENTRYPOINT ["/opt/kissat-proof/build/kissat"]
