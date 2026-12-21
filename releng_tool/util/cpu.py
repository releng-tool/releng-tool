# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

import os
import sys


def calculate_usable_cores(
) -> int:
    """
    calculate the number of usable logical cores detected on the platform

    The following attempts to detect the number of usable logical cores
    detected on the platform.

    Returns:
        the assumed number of usable logical cores
    """

    # for latest python, use the latest cpu count call to give us the best
    # representation of logical cores to use
    if sys.version_info >= (3, 13):
        return os.process_cpu_count() or 1

    try:
        # if process_cpu_count, try to fallback on a platform's
        # `sched_getaffinity` call (if it's a available)
        return len(os.sched_getaffinity(0))  # type: ignore[attr-defined]
    except (AttributeError, OSError):
        # otherwise, assume the host's generic total count
        return os.cpu_count() or 1
