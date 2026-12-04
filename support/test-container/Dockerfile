# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool
#
# Container image used to support unit and tool testing.

FROM archlinux:latest

RUN pacman -Syu \
    base-devel \
    cmake \
    cvs \
    git \
    mercurial \
    meson \
    openssl-3 \
    patch \
    pyenv \
    python-tox \
    rust \
    scons \
    sudo \
    waf \
    xmake \
    --noconfirm && \
    # setup a default user
    # (tools like cvs are not happy when running as root)
    useradd -ms /bin/bash -G wheel default && \
    # allow root for development runtime changes
    echo '%wheel ALL=(ALL:ALL) NOPASSWD:ALL' >/etc/sudoers.d/10-wheel

USER default
WORKDIR /home/default

RUN PYTHON_CFLAGS="-Wno-error=discarded-qualifiers -Wno-error=incompatible-pointer-types" \
    CPPFLAGS="-I/usr/include/openssl-3" \
    LDFLAGS="-L/usr/lib/openssl-3 -Wl,-rpath,/usr/lib/openssl-3" \
    pyenv install 3.11
RUN PYTHON_CFLAGS="-Wno-error=discarded-qualifiers -Wno-error=incompatible-pointer-types" \
    CPPFLAGS="-I/usr/include/openssl-3" \
    LDFLAGS="-L/usr/lib/openssl-3 -Wl,-rpath,/usr/lib/openssl-3" \
    pyenv install 3.12
RUN PYTHON_CFLAGS="-Wno-error=discarded-qualifiers -Wno-error=incompatible-pointer-types" \
    CPPFLAGS="-I/usr/include/openssl-3" \
    LDFLAGS="-L/usr/lib/openssl-3 -Wl,-rpath,/usr/lib/openssl-3" \
    pyenv install 3.13
RUN pyenv install 3.14
RUN pyenv install 3.14t
RUN pyenv install 3.15
RUN pyenv install 3.15t
RUN pyenv install 3.16.0a2
RUN pyenv install pypy3

RUN pyenv local 3.11 3.12 3.13 3.14 3.14t 3.15 3.15t 3.16.0a2 pypy3
ENV PATH="$PATH:/home/default/.pyenv/shims"
