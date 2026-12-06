#!/usr/bin/env bash
# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool
#
# This is a helper script used to invoke all tests that should be passing
# for a changeset and required for a release.

set -e
script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" >/dev/null && pwd)

cmd_prefix=
if command -v winpty >/dev/null 2>/dev/null; then
    cmd_prefix=winpty
fi

# allow cifs override hint
source "$script_dir"/tox-cifs-workdir.sh

# invoke environments that can run with modern tox
primary_envs=(
    extras
    mypy
    py311
    py311-release
    py311-tool-cargo
    py311-tool-cmake
    py311-tool-cvs
    py311-tool-git
    py311-tool-gpg
    py311-tool-make
    py311-tool-mercurial
    py311-tool-meson
    py311-tool-patch
    py311-tool-python_flit
    py311-tool-python_flit-installer_0005
    py311-tool-python_hatch
    py311-tool-python_hatch-installer_0005
    py311-tool-python_pdm
    py311-tool-python_pdm-installer_0005
    py311-tool-python_pep517
    py311-tool-python_pep517-installer_0005
    py311-tool-python_poetry
    py311-tool-python_poetry-installer_0005
    py311-tool-python_setuptools
    py311-tool-python_setuptools-installer_0005
    py311-tool-scons
    py311-tool-waf
    py311-tool-xmake
    py312
    py312-release
    py312-tool-cargo
    py312-tool-cmake
    py312-tool-cvs
    py312-tool-git
    py312-tool-gpg
    py312-tool-make
    py312-tool-mercurial
    py312-tool-meson
    py312-tool-patch
    py312-tool-python_flit
    py312-tool-python_flit-installer_0005
    py312-tool-python_hatch
    py312-tool-python_hatch-installer_0005
    py312-tool-python_pdm
    py312-tool-python_pdm-installer_0005
    py312-tool-python_pep517
    py312-tool-python_pep517-installer_0005
    py312-tool-python_poetry
    py312-tool-python_poetry-installer_0005
    py312-tool-python_setuptools
    py312-tool-python_setuptools-installer_0005
    py312-tool-scons
    py312-tool-waf
    py312-tool-xmake
    py313
    py313-release
    py313-tool-cargo
    py313-tool-cmake
    py313-tool-cvs
    py313-tool-git
    py313-tool-gpg
    py313-tool-make
    py313-tool-mercurial
    py313-tool-meson
    py313-tool-patch
    py313-tool-python_flit
    py313-tool-python_flit-installer_0005
    py313-tool-python_hatch
    py313-tool-python_hatch-installer_0005
    py313-tool-python_pdm
    py313-tool-python_pdm-installer_0005
    py313-tool-python_pep517
    py313-tool-python_pep517-installer_0005
    py313-tool-python_poetry
    py313-tool-python_poetry-installer_0005
    py313-tool-python_setuptools
    py313-tool-python_setuptools-installer_0005
    py313-tool-scons
    py313-tool-waf
    py313-tool-xmake
    py314
    py314-release
    py314-tool-cargo
    py314-tool-cmake
    py314-tool-cvs
    py314-tool-git
    py314-tool-gpg
    py314-tool-make
    py314-tool-mercurial
    py314-tool-meson
    py314-tool-patch
    py314-tool-python_flit
    py314-tool-python_flit-installer_0005
    py314-tool-python_hatch
    py314-tool-python_hatch-installer_0005
    py314-tool-python_pdm
    py314-tool-python_pdm-installer_0005
    py314-tool-python_pep517
    py314-tool-python_pep517-installer_0005
    py314-tool-python_poetry
    py314-tool-python_poetry-installer_0005
    py314-tool-python_setuptools
    py314-tool-python_setuptools-installer_0005
    py314-tool-scons
    py314-tool-waf
    py314-tool-xmake
    py315
    py315-release
    py315-tool-cargo
    py315-tool-cmake
    py315-tool-cvs
    py315-tool-git
    py315-tool-gpg
    py315-tool-make
    py315-tool-mercurial
    py315-tool-meson
    py315-tool-patch
    py315-tool-python_flit
    py315-tool-python_flit-installer_0005
    py315-tool-python_hatch
    py315-tool-python_hatch-installer_0005
    py315-tool-python_pdm
    py315-tool-python_pdm-installer_0005
    py315-tool-python_pep517
    py315-tool-python_pep517-installer_0005
    py315-tool-python_poetry
    py315-tool-python_poetry-installer_0005
    py315-tool-python_setuptools
    py315-tool-python_setuptools-installer_0005
    py315-tool-scons
    py315-tool-waf
    py315-tool-xmake
    py316
    py316-release
    py316-tool-cargo
    py316-tool-cmake
    py316-tool-cvs
    py316-tool-git
    py316-tool-gpg
    py316-tool-make
    py316-tool-mercurial
    py316-tool-meson
    py316-tool-patch
    py316-tool-python_flit
    py316-tool-python_flit-installer_0005
    ## disabled until cffi support available
    # py316-tool-python_hatch
    # py316-tool-python_hatch-installer_0005
    py316-tool-python_pdm
    py316-tool-python_pdm-installer_0005
    py316-tool-python_pep517
    py316-tool-python_pep517-installer_0005
    ## disabled until cffi support available
    # py316-tool-python_poetry
    # py316-tool-python_poetry-installer_0005
    py316-tool-python_setuptools
    py316-tool-python_setuptools-installer_0005
    py316-tool-scons
    py316-tool-waf
    py316-tool-xmake
    pylint
    pypy3
    ruff
    spdx
)

envs=$(IFS=, ; echo "${primary_envs[*]}")
exec $cmd_prefix tox -c "$script_dir"/../tox.ini -p -e "$envs" "$@"
