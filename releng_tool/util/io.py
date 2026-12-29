# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from collections.abc import Mapping
from collections.abc import Sequence
from releng_tool.support import releng_script_envs
from releng_tool.util.log import err
from runpy import run_path
from shlex import quote
from typing import Any
import os
import subprocess
import sys
import traceback


#: list of (lower-cased) extension with "multiple parts"
#: (see ``interpretStemExtension``)
MULTIPART_EXTENSIONS = [
    'tar.bz',
    'tar.bz2',
    'tar.gz',
    'tar.lzma',
    'tar.xz',
    'tar.z',
]


def cmd_arg_to_str(
    arg: str | bytes | os.PathLike[str] | os.PathLike[bytes],
) -> str:
    """
    convert an argument to a platform escaped string

    This call attempts to convert an argument (to be passed into a
    `subprocess.Popen` request) into a string value. This is primarily to help
    support logging commands for a user in error/verbose scenarios to minimize
    the effort needed to manually re-invoke a command in a shell.

    Args:
        arg: the argument

    Returns:
        the argument represented as a single string
    """
    if sys.platform == 'win32':
        return subprocess.list2cmdline([arg])

    if isinstance(arg, os.PathLike):
        arg = os.fspath(arg)

    if isinstance(arg, bytes):
        arg = arg.decode('utf_8')

    return quote(arg)


def cmd_args_to_str(
    args: Sequence[str | bytes | os.PathLike[str] | os.PathLike[bytes]],
) -> str:
    """
    convert an argument list to a platform escaped string

    This call attempts to convert a list of arguments (to be passed into a
    `subprocess.Popen` request) into a string value. This is primarily to help
    support logging commands for a user in error/verbose scenarios to minimize
    the effort needed to manually re-invoke a command in a shell.

    Args:
        args: the argument list

    Returns:
        the argument(s) represented as a single string
    """
    if sys.platform == 'win32':
        cmd_str = subprocess.list2cmdline(args)
    else:
        cmd_str = ''
        for arg in args:
            cmd_str += ' ' + cmd_arg_to_str(arg)
        cmd_str = cmd_str.strip()

    return cmd_str


def interpret_stem_extension(
    basename: str,
) -> tuple[str, str | None]:
    """
    interpret the stem and extension from a provided basename

    Attempts to return the stem value and the an assumed "complete" extension
    value from a provided ``basename``. While a file extension is more
    "commonly" the last dot part of a path's base name, this does not apply to
    resources where they may have multiple extension parts (e.g. my-file.tar.gz)
    or have no extension (my-file).

    Examples for some basenames are as follows:

     - my-file.txt -> (my-file, txt)
     - my-file.tar.gz -> (my-file, tar.gz)
     - my.file.name.dat -> (my.file.name, dat)
     - my-file -> (my-file, None)

    Args:
        basename: the basename to interpret

    Returns:
        a 2-tuple (stem, extension)
    """

    if not basename or '.' not in basename:
        return basename, None

    stem, ext = basename.split('.', 1)
    while '.' in ext:
        if ext.lower() in MULTIPART_EXTENSIONS:
            break

        part, ext = ext.split('.', 1)
        stem = f'{stem}.{part}'

    return stem, ext


def prepare_arguments(
    args: Mapping[str, object],
) -> list[str]:
    """
    prepares arguments from a dictionary

    With a provided dictionary of arguments in key-value pairs and builds them
    into an argument list. For example, if a dictionary contains a key ``foo``
    with a value ``bar``, the returns arguments will be a list with the values
    ``['foo', 'bar']``. If a key contains a value of ``None``, the key will be
    ignored and will not be part of the final argument list.

    Args:
        args: the arguments to process

    Returns:
        list of arguments
    """
    final = []

    if args:
        for key, val in args.items():
            if val is None:
                continue

            final.append(f'{key}')
            if val:
                final.append(f'{val}')

    return final


def prepare_definitions(
    defs: Mapping[str, object],
    prefix: str | None = None,
) -> list[str]:
    """
    prepares definitions from a dictionary

    With a provided dictionary of definitions in key-value pairs and builds them
    into an definition list. For example, if a dictionary contains a key ``foo``
    with a value ``bar``, the returns definitions will be a list with the values
    ``['foo=bar']``. If a key contains a value of ``None``, the key will be
    ignored and will not be part of the final definition list. If a ``prefix``
    value is provided, each definition entry will be prefixed with the provided
    value.

    Args:
        defs: the arguments to process
        prefix: prefix value to prefix each definition

    Returns:
        list of arguments
    """
    final = []

    if defs:
        for key, val in defs.items():
            if val is None:
                continue

            if prefix:
                key = prefix + key

            final.append(f'{key}={val}')

    return final


def prepend_shebang_interpreter(
    args: Sequence[str | bytes | os.PathLike[str] | os.PathLike[bytes]],
) -> Sequence[str | bytes | os.PathLike[str] | os.PathLike[bytes]]:
    """
    prepend interpreter program (if any) to argument list

    When invoking an executable defines an interpreter beyond system limits,
    the system may be unable to handle the request. Instead of relying on the
    system to extract the interpreter directive from a script, extract the value
    and prepend the program (and possibly argument) to the returned argument
    list. In the event that no interpreter directive exists (or is unsupported),
    this method will return the same ``args`` value.

    Args:
        args: the argument list

    Returns:
        the final argument list
    """
    try:
        with open(args[0], 'rb') as f:
            if f.read(2) == b'#!':
                MAXINTERP = 2048
                interp = f.readline(MAXINTERP + 1).rstrip()
                if len(interp) > MAXINTERP:
                    return args

                interp_args = interp.split(maxsplit=1)
                if not interp_args:
                    return args

                return interp_args + [os.fsencode(arg) for arg in args]
    except (IndexError, OSError, UnicodeError):
        pass

    return args


def run_script(
    script: str,
    globals_: Mapping[str, object],
    subject: str | None = None,
    *,
    catch: bool = True,
    ignore: tuple[type[Exception], ...] | None = None,
) -> dict[str, Any] | None:
    """
    execute the provided script and provide the resulting globals module

    With the provided ``script`` file, execute the code and return the resulting
    global module based on the execution results. This invoke is just a wrapper
    call for ``run_path`` but with improved formatting for user feedback when
    invoked in various stages of a releng-tool run. The provided ``globals``
    will be passed into the ``run_path`` call.

    When an issue occurs invoking the provided script, an error messaged is
    output to standard error. This includes an error message (tailored, if
    provided, by a ``subject`` value), the captured exception message and a
    stack trace. This call will return ``None`` when an error is detected.

    Args:
        script: the script
        globals_: dictionary to pre-populate script's globals
        subject: subject value to enhance a final error message
        catch: whether or not to catch any exceptions
        ignore: exceptions to not catch

    Returns:
        resulting globals module; ``None`` if an execution error occurs
    """

    with releng_script_envs(script, globals_) as script_env:
        if not catch:
            result = run_path(script, init_globals=script_env)
        else:
            try:
                result = run_path(script, init_globals=script_env)
            except Exception as e:
                if isinstance(e, tuple(ignore or ())):
                    raise

                err('{}\n'
                    'error running {}{}script: {}\n'
                    '    {}',
                    traceback.format_exc(),
                    subject, subject and ' ', script,
                    e)
                return None

    return result
