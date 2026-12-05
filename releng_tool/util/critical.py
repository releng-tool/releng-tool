# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from collections.abc import Callable
from functools import wraps
from releng_tool.exceptions import RelengToolCriticalException
from typing import Any
from typing import ParamSpec
from typing import TypeVar
import inspect


P = ParamSpec('P')
R = TypeVar('R')


def critical_handler(
    *,
    invert: bool = False,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """
    decorator that will raise a critical exception

    This decorator is used to wrap around functions supporting a "critical"
    argument flag to trigger a stoppage on non-success scenarios. When wrapped
    on a function, the function will be invoked as normal. If the result of a
    call returns a conditional false result, this decorator will raise a
    critical exception if it detects the `critical` argument was set to `True`.

    Args:
        invert: invert the check to have a true result considered a failure
    """
    def _decorator(func: Callable[P, R]) -> Callable[P, R]:
        param = inspect.signature(func).parameters.get('critical')
        default_critical = getattr(param, 'default', False) is True

        @wraps(func)
        def _wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            # check if the critical flag was set for this run
            is_critical = kwargs.get('critical')

            # if no critical flag is set, fallback on the default state
            if is_critical is None:
                is_critical = default_critical

            result = func(*args, **kwargs)

            if is_critical and (result if invert else not result):
                raise RelengToolCriticalException(1)

            return result
        return _wrapper
    return _decorator


def raise_for_critical(flag: Any = True) -> None:
    """
    raise for a critical exit state

    This call can be used to trigger a critical system exit state. This is
    for logic that have reached a failure state that should trigger the
    stop of the running process. When a provided value results in a
    conditional ``True`` state or no argument is provided, it is believed
    the process has triggered this "critical state" and this call will
    trigger the stop of the process.

    Args:
        flag (optional): the critical flag

    Raises:
        SystemExit: when a critical state is triggered
    """

    if flag:
        raise RelengToolCriticalException(1)
