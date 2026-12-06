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
    py311-tools
    py312
    py312-release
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
    py312-tools
    py313
    py313-release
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
    py313-tools
    py314
    py314-release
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
    py314-tools
    py315
    py315-release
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
    py315-tools
    py316
    py316-release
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
    ## disabled until cffi support available
    # py316-tools
    pylint
    pypy3
    ruff
    spdx
)

envs=$(IFS=, ; echo "${primary_envs[*]}")
exec $cmd_prefix tox -c "$script_dir"/../tox.ini -p -e "$envs" "$@"
