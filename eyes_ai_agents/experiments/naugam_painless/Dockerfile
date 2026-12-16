FROM node@sha256:06e5c9f86bfa0aaa7163cf37a5eaa8805f16b9acb48e3f85645b09d459fc2a9f
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends build-essential libboost-dev libopenmpi-dev openmpi-bin autoconf automake libtool zlib1g-dev pkg-config libgmp-dev
WORKDIR /opt/painless
COPY source.tar.gz /tmp/source.tar.gz
RUN tar xzf /tmp/source.tar.gz --strip-components=1 -C /opt/painless
RUN make m4ri && make -j16 solvers && make -j16 release
ENTRYPOINT ["/opt/painless/build/release/painless_release"]
