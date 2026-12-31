# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from __future__ import annotations
from releng_tool.exceptions import RelengToolWarningAsError
from releng_tool.util.string import expand as vexpand
import sys

#: flag to track the enablement of API-mode logging
RELENG_LOG_APIMODE_FLAG = False

#: flag to track the enablement of debug messages
RELENG_LOG_DEBUG_FLAG = False

#: flag to track the enablement of extended debug messages
RELENG_LOG_DEBUG_EXTENDED_FLAG = False

#: flag to track the disablement of colorized messages
RELENG_LOG_NOCOLOR_FLAG = False

#: tracking logging tag/hints
RELENG_LOG_TAGS: set[str] = set()

#: flag to track quiet mode
RELENG_LOG_QUIET_FLAG = False

#: flag to track the enablement of verbose messages
RELENG_LOG_VERBOSE_FLAG = False

#: flag to track if warnings should be treated as errors
RELENG_LOG_WERROR_FLAG = False


def log(
    msg: str = '',
    *args: object,
    end: str = '\n',
    expand: bool = True,
) -> None:
    """
    log a message

    .. versionchanged:: 2.7 Provided message will now expand variables.
    .. versionchanged:: 2.10 Added support for ``end`` and ``expand``.

    Logs a (normal) message to the output stream with a trailing new line.

    .. code-block:: python

        log('this is a message')

    The default output stream is standard output unless the runtime is
    configured in an API mode.

    Args:
        msg: the message
        *args: an arbitrary set of positional and keyword arguments used when
            generating a formatted message
        end: the end character to print
        expand: whether the message will perform variable expansion
    """
    __log('', '', msg, *args, end=end, expand=expand)


def debug(
    msg: str,
    *args: object,
) -> None:
    """
    log a debug message

    .. versionchanged:: 2.7 Provided message will now expand variables.

    Logs a debug message to the output stream with a trailing new line. By
    default, debug messages will not be logged unless the instance is
    configured with debugging enabled.

    .. code-block:: python

        debug('this is a debug message')

    The default output stream is standard output unless the runtime is
    configured in an API mode.

    Args:
        msg: the message
        *args: an arbitrary set of positional and keyword arguments used when
            generating a formatted message
    """
    if RELENG_LOG_DEBUG_FLAG:
        __log('(debug) ', '\033[2m', msg, *args)


def debug_extended(
    msg: str,
    *args: object,
) -> None:
    """
    log an extended debug message

    Logs an "extended" debug message to the output stream with a trailing new
    line. By default, extended debug messages will not be logged unless the
    instance is configured with extended debugging enabled.

    Args:
        msg: the message
        *args: an arbitrary set of positional and keyword arguments used when
            generating a formatted message
    """
    if RELENG_LOG_DEBUG_EXTENDED_FLAG:
        __log('(debug-extended) ', '\033[2m', msg, *args)


def err(
    msg: str,
    *args: object,
) -> None:
    """
    log an error message

    .. versionchanged:: 2.7 Provided message will now expand variables.

    Logs an error message to the output stream with a trailing new line and (if
    enabled) a red colorization.

    .. code-block:: python

        err('this is an error message')

    The default output stream is standard output unless the runtime is
    configured in an API mode.

    Args:
        msg: the message
        *args: an arbitrary set of positional and keyword arguments used when
            generating a formatted message
    """
    __log('(error) ', '\033[1;31m', msg, *args)


def hint(
    msg: str,
    *args: object,
) -> None:
    """
    log a hint message

    .. versionadded:: 0.13
    .. versionchanged:: 1.4 Ensure availability in script helpers.
    .. versionchanged:: 2.7 Provided message will now expand variables.

    Logs a hint message to the output stream with a trailing new line and (if
    enabled) a cyan colorization.

    .. code-block:: python

        hint('this is a hint message')

    The default output stream is standard output unless the runtime is
    configured in an API mode.

    Args:
        msg: the message
        *args: an arbitrary set of positional and keyword arguments used when
            generating a formatted message
    """
    __log('', '\033[1;36m', msg, *args)


def is_api_log_mode(
) -> bool:
    """
    return whether releng-tool has been configured for api mode

    .. versionadded:: 2.10

    Allows a caller to determine whether or not API mode is configured
    for this run.

    Returns:
        whether or not the instance is configured for api mode
    """
    return RELENG_LOG_APIMODE_FLAG


def is_colorized(
) -> bool:
    """
    return whether releng-tool has been configured for colorization

    Allows a caller to determine whether or not colored output is configured
    for this run.

    Returns:
        whether or not the instance is configured for colored output
    """
    return not RELENG_LOG_NOCOLOR_FLAG


def is_debug(
    tag: str | None = None,
) -> bool:
    """
    report if the instance is configured with debug messaging

    .. versionadded:: 2.10

    Allows a caller to determine whether or not the instance is actively
    configured with debug messaging. This allows a caller to have the option to
    decide whether or not it needs to prepare a message for a ``debug`` call,
    if the message to be built may incur a performance cost.

    .. code-block:: python

        if releng_is_debug_mode():
            msg = generate_info()
            debug(msg)

    Args:
        tag: check if a provided log tag is set

    Returns:
        whether or not the instance is configured with debug messaging
    """
    if tag and tag not in RELENG_LOG_TAGS:
        return False

    return RELENG_LOG_DEBUG_FLAG


def is_verbose(
    tag: str | None = None,
) -> bool:
    """
    report if the instance is configured with verbose messaging

    .. versionadded:: 2.10

    Allows a caller to determine whether or not the instance is actively
    configured with verbose messaging. This allows a caller to have the option
    to decide whether or not it needs to prepare a message for a ``verbose``
    call, if the message to be built may include a performance cost.

    .. code-block:: python

        if releng_is_verbose_mode():
            msg = generate_info()
            verbose(msg)

    Args:
        tag: check if a provided log tag is set

    Returns:
        whether or not the instance is configured with verbose messaging
    """
    if tag and tag not in RELENG_LOG_TAGS:
        return False

    return RELENG_LOG_VERBOSE_FLAG


def note(
    msg: str,
    *args: object,
) -> None:
    """
    log a notification message

    .. versionchanged:: 2.7 Provided message will now expand variables.

    Logs a notification message to the output stream with a trailing new line
    and (if enabled) an inverted colorization.

    .. code-block:: python

        note('this is a note message')

    The default output stream is standard output unless the runtime is
    configured in an API mode.

    Args:
        msg: the message
        *args: an arbitrary set of positional and keyword arguments used when
            generating a formatted message
    """
    __log('', '\033[7m', msg, *args)


def success(
    msg: str,
    *args: object,
) -> None:
    """
    log a success message

    .. versionchanged:: 2.7 Provided message will now expand variables.

    Logs a success message to the output stream with a trailing new line and (if
    enabled) a green colorization.

    .. code-block:: python

        success('this is a success message')

    The default output stream is standard output unless the runtime is
    configured in an API mode.

    Args:
        msg: the message
        *args: an arbitrary set of positional and keyword arguments used when
            generating a formatted message
    """
    __log('(success) ', '\033[1;32m', msg, *args)


def verbose(
    msg: str,
    *args: object,
) -> None:
    """
    log a verbose message

    .. versionchanged:: 2.7 Provided message will now expand variables.

    Logs a verbose message to the output stream with a trailing new line and (if
    enabled) an inverted colorization. By default, verbose messages will not be
    logged unless the instance is configured with verbosity.

    .. code-block:: python

        verbose('this is a verbose message')

    The default output stream is standard output unless the runtime is
    configured in an API mode.

    Args:
        msg: the message
        *args: an arbitrary set of positional and keyword arguments used when
            generating a formatted message
    """
    if RELENG_LOG_VERBOSE_FLAG:
        __log('(verbose) ', '\033[2m', msg, *args)


def warn(
    msg: str,
    *args: object,
) -> None:
    """
    log a warning message

    .. versionchanged:: 2.7 Provided message will now expand variables.
    .. versionchanged:: 5.0 Exception thrown is now based on
        ``RelengToolCriticalException``.

    Logs a warning message to the output stream with a trailing new line and (if
    enabled) a purple colorization.

    .. code-block:: python

        warn('this is a warning message')

    The default output stream is standard output unless the runtime is
    configured in an API mode.

    Args:
        msg: the message
        *args: an arbitrary set of positional and keyword arguments used when
            generating a formatted message

    Raises:
        RelengToolCriticalException: when warnings-are-errors is configured
    """
    if RELENG_LOG_WERROR_FLAG:
        raise RelengToolWarningAsError(msg.format(*args))

    __log('(warn) ', '\033[1;35m', msg, *args)


def warn_wrap(
    msg: str,
) -> str:
    """
    wrap a message with a warning color hint

    Wraps a provided message with (if enabled) a purple colorization.

    .. code-block:: python

        msg = warn_wrap('warning')
        log(f'this is a {msg}')

    Args:
        msg: the message
    """

    if RELENG_LOG_NOCOLOR_FLAG:
        color = ''
        post = ''
    else:
        color = '\033[1;35m'
        post = '\033[0m'

    return f'{color}{msg}{post}'


def __log(
    prefix: str,
    color: str,
    msg: str,
    *args: object,
    end: str = '\n',
    expand: bool = True,
) -> None:
    """
    utility logging method

    A log method to help format a message based on provided prefix and color.

    Args:
        prefix: prefix to add to the message
        color: the color to apply to the message
        msg: the message
        *args: an arbitrary set of positional and keyword arguments used when
            generating a formatted message
        end: the end character to print
        expand: whether the message will perform variable expansion
    """
    if RELENG_LOG_QUIET_FLAG:
        return
    if RELENG_LOG_NOCOLOR_FLAG:
        color = ''
    post = '\033[0m' if color else ''
    msg = str(msg)
    if expand:
        msg = vexpand(msg)
    if args:
        msg = msg.format(*args)
    print(
        f'{color}{prefix}{msg}{post}',
        end=end,
        file=sys.stderr if RELENG_LOG_APIMODE_FLAG else sys.stdout,
        flush=True,
    )


def releng_log_configuration(
    *,
    apimode: bool,
    debug_: bool,
    debug_extended: bool,
    nocolor: bool,
    quiet: bool,
    verbose_: bool,
    werror: bool,
) -> None:
    """
    configure the global logging state of the running instance

    Adjusts the running instance's active state for logging-related
    configuration values. This method is best invoked near the start of the
    process's life cycle to provide consistent logging output. This method does
    not required to be invoked to invoke provided logging methods.

    Calling this configuration will clear any logging tags set.

    Args:
        apimode: logging operating in an api mode (i.e. messages to stderr)
        debug_: toggle the enablement of debug messages
        debug_extended: toggle the enablement of extended debug messages
        nocolor: toggle the disablement of colorized messages
        quiet: flag to suppress log messages
        verbose_: toggle the enablement of verbose messages
        werror: toggle the enablement of warnings-are-errors
    """
    global RELENG_LOG_APIMODE_FLAG
    global RELENG_LOG_DEBUG_FLAG
    global RELENG_LOG_DEBUG_EXTENDED_FLAG
    global RELENG_LOG_NOCOLOR_FLAG
    global RELENG_LOG_QUIET_FLAG
    global RELENG_LOG_VERBOSE_FLAG
    global RELENG_LOG_WERROR_FLAG
    RELENG_LOG_APIMODE_FLAG = apimode
    RELENG_LOG_DEBUG_FLAG = debug_
    RELENG_LOG_DEBUG_EXTENDED_FLAG = debug_extended
    RELENG_LOG_NOCOLOR_FLAG = nocolor
    RELENG_LOG_QUIET_FLAG = quiet
    RELENG_LOG_VERBOSE_FLAG = verbose_
    RELENG_LOG_WERROR_FLAG = werror
    RELENG_LOG_TAGS.clear()


def releng_log_tag(tag: str, *, remove: bool = False) -> None:
    """
    configure a logging tag

    Manages the ability to track "logging tags" in a running instance. This
    is used to help track special logging scenarios that may be desired in
    a releng-tool run.

    Args:
        tag: the tag to register
        remove: instead of adding a tag, remove it if set
    """
    if not remove:
        RELENG_LOG_TAGS.add(tag)
    else:
        RELENG_LOG_TAGS.discard(tag)
