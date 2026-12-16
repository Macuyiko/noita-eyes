#!/bin/sh
set -eu
cd /work
tar xzf source.tar.gz
cd kissat-8af8e56f174b778aef3aa45af9f739b2a5f492c2
./configure
make -j8 test
cp build/kissat /work/kissat
./build/kissat --version
