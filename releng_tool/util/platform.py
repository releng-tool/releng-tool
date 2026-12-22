# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from __future__ import annotations
from releng_tool.exceptions import RelengToolCriticalException
from releng_tool.util.log import debug
from releng_tool.util.log import err
import inspect


def platform_exit(
    msg: str | None = None,
    code: int | None = None,
) -> None:
    """
    exit out of the releng-tool process

    .. versionchanged:: 2.7 Provided message will now expand variables.
    .. versionchanged:: 4.4 Exception thrown is now based on
        ``RelengToolCriticalException``.

    Provides a convenience method to help invoke a system exit call without
    needing to explicitly use ``sys``. A caller can provide a message to
    indicate the reason for the exit. The provided message will output to
    standard error. The exit code, if not explicitly set, will vary on other
    arguments. If a message is provided to this call, the default exit code will
    be ``1``. If no message is provided, the default exit code will be ``0``.
    In any case, if the caller explicitly sets a code value, the provided code
    value will be used.

    An example when using in the context of script helpers is as follows:

    .. code-block:: python

        releng_exit('there was an error performing this task')

    Args:
        msg: error message to print
        code: exit code; defaults to ``0`` if no message or defaults to ``1``
            if a message is set

    Raises:
        RelengToolCriticalException: always raised
    """

    if msg:
        err(msg)
        if code is None:
            code = 1
    elif code is None:
        code = 0

    # try to debug-print the caller of this exit
    stack = inspect.stack()
    if len(stack) > 1:
        caller_frame = stack[1]
        lineno = caller_frame.lineno or 0
        debug(f'exit called from: {caller_frame.filename}[{lineno}]')

    raise RelengToolCriticalException(code)
