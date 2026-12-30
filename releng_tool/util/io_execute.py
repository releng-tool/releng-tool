# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from collections.abc import Iterable
from collections.abc import Mapping
from collections.abc import Sequence
from pathlib import Path
from releng_tool.util.critical import critical_handler
from releng_tool.util.io import cmd_arg_to_str
from releng_tool.util.io import cmd_args_to_str
from releng_tool.util.io import prepend_shebang_interpreter
from releng_tool.util.io_path import path_input
from releng_tool.util.log import debug
from releng_tool.util.log import err
from releng_tool.util.log import is_debug
from releng_tool.util.log import is_verbose
from releng_tool.util.log import log
from releng_tool.util.log import verbose
from releng_tool.util.log import warn
from releng_tool.util.string import expand as expand_util
from typing import cast
import io
import os
import subprocess
import sys


def execute(
    args: str | os.PathLike[str] | Sequence[str | os.PathLike[str]],
    *,
    args_str: bool = False,
    capture: list[str] | None = None,
    critical: bool = True,
    cwd: str | bytes | os.PathLike[str] | None = None,
    env: Mapping[str, str] | None = None,
    env_update: Mapping[str, str] | None = None,
    expand: bool = True,
    ignore_stderr: bool = False,
    poll: bool = False,
    quiet: bool | None = None,
) -> bool:
    """
    execute the provided command/arguments

    .. versionchanged:: 1.13 Add support for ``expand``.
    .. versionchanged:: 1.14 Add support for ``args_str``.
    .. versionchanged:: 2.0 Add support for ``ignore_stderr``.
    .. versionchanged:: 4.4 All optional arguments are now keyword arguments.
    .. versionchanged:: 4.4 Arguments and environment values accept paths.
    .. versionchanged:: 4.4 Exception thrown is now based on
        ``RelengToolCriticalException``.

    Runs the command described by ``args`` until completion. A caller can adjust
    the working directory of the executed command by explicitly setting the
    directory in ``cwd``. The execution request will return ``True`` on a
    successful execution; ``False`` if an issue has been detected (e.g. bad
    options or called process returns a non-zero value). In the event that the
    execution fails, an error message will be output to standard error unless
    ``quiet`` is set to ``True``.

    The environment variables used on execution can be manipulated in two ways.
    First, the environment can be explicitly controlled by applying a new
    environment content using the ``env`` dictionary. Key of the dictionary will
    be used as environment variable names, whereas the respective values will be
    the respective environment variable's value. If ``env`` is not provided, the
    existing environment of the executing context will be used. Second, a caller
    can instead update the existing environment by using the ``env_update``
    option. Like ``env``, the key-value pairs match to respective environment
    key-value pairs. The difference with this option is that the call will use
    the original environment values and update select values which match in the
    updated environment request. When ``env`` and ``env_update`` are both
    provided, ``env_update`` will be updated options based off of ``env``
    instead of the original environment of the caller.

    If ``critical`` is set to ``True`` and the execution fails for any reason,
    this call will issue a critical exit. By default, the critical flag is
    enabled (``critical=True``) which differs from ``releng_execute_rv``.

    A caller may wish to capture the provided output from a process for
    examination. If a list is provided in the call argument ``capture``, the
    list will be populated with the output provided from an invoked process.

    An example when using in the context of script helpers is as follows:

    .. code-block:: python

        releng_execute(['echo', '$TEST'], env={'TEST': 'this is a test'})

    Args:
        args: the list of arguments to execute
        args_str: invoke arguments as a single string
        capture: list to capture output into
        critical: whether or not to stop execution on failure
        cwd: working directory to use
        env: environment variables to use for the process
        env_update: environment variables to append for the process
        expand: perform variable expansion on arguments
        ignore_stderr: ignore any stderr output
        poll: obsolete/ignored argument
        quiet: whether or not to suppress output

    Returns:
        ``True`` if the execution has completed with no error; ``False`` if the
        execution has failed

    Raises:
        RelengToolCriticalException: if the execution operation fails with
            ``critical=True``
    """

    if poll:
        warn('use of poll is deprecated on execute calls')

    rv = _execute(
        args,
        args_str=args_str,
        capture=capture,
        critical=critical,
        cwd=cwd,
        env=env,
        env_update=env_update,
        expand=expand,
        ignore_stderr=ignore_stderr,
        quiet=quiet,
    )
    return rv == 0

def execute_rv(
    command: str,
    *args: str | os.PathLike[str],
    args_str: bool = False,
    critical: bool = False,
    cwd: str | bytes | os.PathLike[str] | None = None,
    env: Mapping[str, str | os.PathLike[str]] | None = None,
    env_update: Mapping[str, str | os.PathLike[str]] | None = None,
    expand: bool = True,
    ignore_stderr: bool = False,
    newline: str = '\n',
) -> tuple[int, str]:
    """
    execute the provided command/arguments

    .. versionadded:: 0.8
    .. versionchanged:: 1.13 Add support for ``expand``.
    .. versionchanged:: 1.14 Add support for ``args_str``.
    .. versionchanged:: 2.0 Add support for ``ignore_stderr``.
    .. versionchanged:: 3.1 Correct support for expansion by default.
    .. versionchanged:: 3.1 Add support for ``newline``.
    .. versionchanged:: 4.4 Add support for ``critical``.
    .. versionchanged:: 4.4 Arguments and environment values accept paths.

    Runs the command ``command`` with provided ``args`` until completion. A
    caller can adjust the working directory of the executed command by
    explicitly setting the directory in ``cwd``. The execution request will
    return the command's return code as well as any captured output.

    If ``critical`` is set to ``True`` and the execution fails for any reason,
    this call will issue a critical exit. By default, the critical flag is
    disabled (``critical=False``) which differs from ``releng_execute``.

    An example when using in the context of script helpers is as follows:

    .. code-block:: python

        rv, out = releng_execute_rv('echo', '1', '2', '3')
        # rv: 0
        # out: 1 2 3

    The environment variables used on execution can be manipulated in two ways.
    First, the environment can be explicitly controlled by applying a new
    environment content using the ``env`` dictionary. Key of the dictionary will
    be used as environment variable names, whereas the respective values will be
    the respective environment variable's value. If ``env`` is not provided, the
    existing environment of the executing context will be used. Second, a caller
    can instead update the existing environment by using the ``env_update``
    option. Like ``env``, the key-value pairs match to respective environment
    key-value pairs. The difference with this option is that the call will use
    the original environment values and update select values which match in the
    updated environment request. When ``env`` and ``env_update`` are both
    provided, ``env_update`` will be updated options based off of ``env``
    instead of the original environment of the caller.

    .. code-block:: python

        _, out = releng_execute_rv('echo', 'env-$TEST', env={'TEST': 'test'})
        # out: env-test

    Args:
        command: the command to invoke
        *args: arguments to add to the command
        args_str: invoke arguments as a single string
        critical: whether or not to stop execution on failure
        cwd: working directory to use
        env: environment variables to use for the process
        env_update: environment variables to append for the process
        expand: perform variable expansion on arguments
        ignore_stderr: ignore any stderr output
        newline: newline value to use or defaults to ``\\n``

    Returns:
        the return code and output of the execution request

    Raises:
        RelengToolCriticalException: if the execution operation fails with
            ``critical=True``
    """

    out: list[str] = []
    rv = _execute(
        [command, *list(args)],
        args_str=args_str,
        capture=out,
        critical=critical,
        cwd=cwd,
        env=env,
        env_update=env_update,
        expand=expand,
        ignore_stderr=ignore_stderr,
        quiet=True,
    )
    return rv, newline.join(out)


@critical_handler(invert=True)
def _execute(
    args: str | os.PathLike[str] | Sequence[str | os.PathLike[str]],
    *,
    args_str: bool = False,
    capture: list[str] | None = None,
    critical: bool = True,
    cwd: str | bytes | os.PathLike[str] | None = None,
    env: Mapping[str, str | os.PathLike[str]] | None = None,
    env_update: Mapping[str, str | os.PathLike[str]] | None = None,
    expand: bool = True,
    ignore_stderr: bool = False,
    quiet: bool | None = None,
) -> int:
    """
    execute the provided command/arguments

    Runs the command described by ``args`` until completion. A caller can adjust
    the working directory of the executed command by explicitly setting the
    directory in ``cwd``. The execution request will return the command's return
    code as well as any captured output.

    The environment variables used on execution can be manipulated in two ways.
    First, the environment can be explicitly controlled by applying a new
    environment content using the ``env`` dictionary. Key of the dictionary will
    be used as environment variable names, whereas the respective values will be
    the respective environment variable's value. If ``env`` is not provided, the
    existing environment of the executing context will be used. Second, a caller
    can instead update the existing environment by using the ``env_update``
    option. Like ``env``, the key-value pairs match to respective environment
    key-value pairs. The difference with this option is that the call will use
    the original environment values and update select values which match in the
    updated environment request. When ``env`` and ``env_update`` are both
    provided, ``env_update`` will be updated options based off of ``env``
    instead of the original environment of the caller.

    If ``critical`` is set to ``True`` and the execution fails for any reason,
    this call will issue a critical exit. By default, the critical flag is
    enabled (``critical=True``).

    A caller may wish to capture the provided output from a process for
    examination. If a list is provided in the call argument ``capture``, the
    list will be populated with the output provided from an invoked process.

    Args:
        args: the list of arguments to execute
        args_str: invoke arguments as a single string
        capture: list to capture output into
        critical: whether or not to stop execution on failure
        cwd: working directory to use
        env: environment variables to use for the process
        env_update: environment variables to append for the process
        expand: perform variable expansion on arguments
        ignore_stderr: ignore any stderr output
        quiet: whether or not to suppress output

    Returns:
        the return code of the execution request

    Raises:
        RelengToolCriticalException: if the execution operation fails with
            ``critical=True``
    """

    # flexible execute request
    #
    # Prepares a list of string arguments. This process does a couple of
    # things:
    #  - Converts PathLike's into string.
    #  - Force any `None` arguments to empty strings, as a subprocess request
    #    will not accept it; ideally, a call should not be passing a `None`
    #    entry, but providing flexibility when it has been done
    CmdArgType = Sequence[str | bytes | os.PathLike[str] | os.PathLike[bytes]]
    cmd_args: CmdArgType = (
        [_execute_flex(arg) for arg in args]
        if isinstance(args, Iterable) and not isinstance(args, (str, bytes))
        else [_execute_flex(args)]
    )

    # append provided environment updates (if any) to the provided or existing
    # environment dictionary
    final_env: dict[str, str] | None = (
        {k: _execute_flex(v) for k, v in env.items()}
        if env is not None else None
    )

    if env_update:
        if final_env is None:
            final_env = dict(os.environ)

        final_env = {
            **final_env,
            **{k: _execute_flex(v) for k, v in env_update.items()},
        }

    # if quiet is undefined, default its state based on whether or not the
    # caller wishes to capture output to a list
    if quiet is None:
        quiet = capture is not None

    cmd_str = None
    rv = 1
    if cmd_args:
        # expand any variables
        if expand:
            cmd_args = expand_util(cmd_args, kv=final_env)

        # attempt to always invoke using a script's interpreter (if any) to
        # help deal with long-path calls
        if sys.platform != 'win32':
            cmd_args = prepend_shebang_interpreter(cmd_args)

        if is_verbose():
            debug('(wd) {}', Path(
                path_input(cwd) if cwd else os.getcwd()).as_posix())
            cmd_str = cmd_args_to_str(cmd_args)
            verbose('invoking: ' + cmd_str)
            THREE_ARGS = 3
            if len(cmd_args) >= THREE_ARGS and is_debug('execute-args'):
                arg_str = '\n ' + cmd_arg_to_str(cmd_args[0])
                for arg in cmd_args[1:]:
                    arg_val = cmd_arg_to_str(arg)
                    arg_str += f'\n  {arg_val}'
                debug(arg_str)
            if final_env and is_debug('execute-env'):
                env_str = '(env)'
                for k, v in sorted(final_env.items()):
                    env_str += f'\n  {k}: {v}'
                debug(env_str)

        try:
            run_args: CmdArgType | str
            if args_str:
                run_args = ' '.join(os.fsdecode(arg) for arg in cmd_args)
            else:
                run_args = cmd_args

            # allow a caller to ignore the stderr output, if they are only
            # interested in the stdout stream
            stderr = subprocess.DEVNULL if ignore_stderr else subprocess.STDOUT

            proc = subprocess.Popen(
                run_args,
                bufsize=0,
                cwd=cwd,
                env=final_env,
                stderr=stderr,
                stdout=subprocess.PIPE,
            )
            assert proc.stdout is not None
            buffered_stdout = io.BufferedReader(cast(io.RawIOBase, proc.stdout))

            line = bytearray()
            while True:
                data = buffered_stdout.read1(1024)
                if not data:
                    proc.wait()
                    break
                line += data

                while data and line:
                    for idx, c in enumerate(line):
                        if c in (ord('\r'), ord('\n')):
                            decoded_line = line[:idx+1].decode('utf_8')
                            if capture is not None:
                                capture_line = decoded_line.rstrip()
                                if capture_line:
                                    capture.append(capture_line)
                            if not quiet:
                                log(decoded_line, end='', expand=False)
                            line = line[idx+1:]
                            break
                    else:
                        break

            if line:
                decoded_line = line.decode('utf_8')
                if capture is not None:
                    capture_line = decoded_line.rstrip()
                    if capture_line:
                        capture.append(capture_line)
                if not quiet:
                    log(decoded_line, expand=False)

            proc.communicate()

            rv = proc.returncode
        except OSError as e:
            if not quiet:
                if not cmd_str:
                    cmd_str = cmd_args_to_str(cmd_args)

                err('unable to execute command: {}\n'
                    '    {}', cmd_str, e)

    if rv != 0:
        if critical:
            cmd_str = cmd_args_to_str(cmd_args) if cmd_args else '<empty>'
            err('failed to issue command ({}): {}', rv, cmd_str)
        elif cmd_args:
            debug('failed to issue last command ({})', rv)
        else:
            debug('failed to issue an empty command ({})', rv)

    return rv


def _execute_flex(
    val: object,
) -> str:
    """
    flexible argument/environment conversion

    This call accepts an entry that will either be passed into an execute
    argument or planned to be added into an environment variable. releng-tool
    internally will aim to rely on type checks to ensure properly values are
    appropriately provided, but we want to be extremely flexible if callers
    do provide special values (e.g. an integer into the argument string).

    A provided `None` value will always be an empty string, over a string
    value of `None`. Path-like's will all be processed by `os.fspath`. In all
    other scenarios, a string conversion will be made.

    Args:
        val: the value to acquire am argument/environment representation from

    Returns:
        the string representation
    """

    if val is None:
        return ''

    if isinstance(val, (str, bytes, os.PathLike)):
        return os.fsdecode(val)

    return str(val)
