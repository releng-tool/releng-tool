# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from releng_tool.apimode import API_STATE
from releng_tool.defs import Rpk
from releng_tool.packages import pkg_key
from releng_tool.util.log import log
from releng_tool.util.log import warn_wrap
from typing import Any


def printvars(
    pkgs: list[str],
    script_env: dict[str, Any],
) -> None:
    """
    request to print project/package variables to the output stream

    Provides a development helper to print various project/package variables
    to the output stream. This can be used to help determine which variables
    may be available, what variables had be set and more.

    Args:
        pkgs: the package names to print
        script_env: script environment information
    """

    for pkg in sorted(pkgs):
        for k, v in sorted(Rpk.__dict__.items()):
            if k.startswith('_'):
                continue

            key = pkg_key(pkg, v)
            is_set = script_env.get(key) is not None

            # special case -- we always populate an revision value for
            # availability of the variable, even if revision is empty; if
            # an empty revision is detected, do not count it as explicitly set
            if k == Rpk.REVISION and not script_env.get(key):
                is_set = False

            suffix = warn_wrap(' (set)') if is_set else ''
            log(f'{key}{suffix}')

            API_STATE['printvars'][key] = {
                'package-name': pkg,
                'set': is_set,
            }
