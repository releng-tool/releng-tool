#!/usr/bin/env sh
# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

exec tox -c tox-release.ini -e prepare-release
