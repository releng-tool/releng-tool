# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from __future__ import annotations
from pathlib import Path
from releng_tool.util.critical import critical_handler
from releng_tool.util.log import debug
from releng_tool.util.log import err
from releng_tool.util.string import expand
import os
import sys


def path_input(path: str | bytes | os.PathLike) -> Path:
    """
    decoded and expand a raw path into an path object

    This call helps take a path value on various types and generates a Path
    object. The argument is decoded (``os.fsdecode``). The decoded path is
    expanded on for any variables that may be provided. The resulting path is
    prepared in a ``Path`` entity.

    Args:
        path: the path

    Returns:
        the decoded expanded path as a Path object
    """

    return Path(expand(os.fsdecode(path)))


@critical_handler()
def register_env_path(
    dir_: str | bytes | os.PathLike,
    *,
    critical: bool = True,  # noqa: ARG001
    force: bool = False,
    key: str = 'PATH',
    prepend: bool = False,
) -> bool:
    """
    register a provided directory into an environment path

    .. versionadded:: 4.2
    .. versionchanged:: 4.4 Added the ``force`` argument.
    .. versionchanged:: 4.4 Added the ``key`` argument.
    .. versionchanged:: 4.4 Exception thrown is now based on
        ``RelengToolCriticalException``.

    This call will register a provided path into an environment path. By
    default, this will be ``PATH`` unless caller provides another environment
    key to be used. This can be useful for registering custom paths for host
    tooling already setup in user's build environments. If ``critical`` is set
    to ``True`` and the specified directory could not be registered for any
    reason, this call will issue a critical exit.

    If the provided path is already registered, the call is ignored and will
    return as if a registration was made (``True``).

    An example when using in the context of script helpers is as follows:

    .. code-block:: python

        releng_register_env_path(ROOT_DIR.parent / 'my-other-folder')

    Args:
        dir\\_: the directory to register
        critical: whether or not to stop execution on failure
        key: the environment key to use
        force: force add even if the directory does not exist
        prepend: whether this path should be prepended

    Returns:
        ``True`` if the path has been registered; ``False`` if the registration
        has failed

    Raises:
        RelengToolCriticalException: if the registration fails with
            ``critical=True``
    """
    success = False

    path = path_input(dir_)

    if path.is_dir() or force:
        # paths in environments are always held as strings
        path_str = str(path)

        # extract any original paths on this key (if any)
        original_paths = os.getenv(key, '')

        # split all paths into a list for processing
        paths = original_paths.split(os.pathsep)

        # if the path is not found in the list, either prepend/append it
        if path_str not in paths:
            if prepend:
                new_path = path_str + os.pathsep + original_paths
            else:
                new_path = original_paths + os.pathsep + path_str
            os.environ[key] = new_path
            debug(f'registered environment path ({key}): {path}')

        success = True
    else:
        err(f'unable to register missing directory into {key}\n'
            f'    {path}')

    return success


@critical_handler()
def register_python_path(
    dir_: str | bytes | os.PathLike,
    *,
    critical: bool = True,  # noqa: ARG001
    force: bool = False,
    prepend: bool = False,
) -> bool:
    """
    register a provided directory into python's module search path

    .. versionadded:: 2.7
    .. versionchanged:: 4.2 This call was originally named
        ``releng_register_path``.
    .. versionchanged:: 4.2 Added the ``prepend`` argument.
    .. versionchanged:: 4.4 Added the ``force`` argument.
    .. versionchanged:: 4.4 Exception thrown is now based on
        ``RelengToolCriticalException``.

    This call will register a provided path into the Python module search path
    (``sys.path``). This can be useful for situations when trying to load a
    local/relative folder containing extensions or other enhancements a
    developer wants to use/import. If ``critical`` is set to ``True`` and the
    specified directory could not be registered for any reason, this call will
    issue a critical exit.

    If the provided path is already registered, the call is ignored and will
    return as if a registration was made (``True``).

    An example when using in the context of script helpers is as follows:

    .. code-block:: python

        releng_register_python_path(ROOT_DIR.parent / 'my-other-folder')

    Args:
        dir\\_: the directory to register
        critical: whether or not to stop execution on failure
        force: force add even if the directory does not exist
        prepend: whether this path should be prepended

    Returns:
        ``True`` if the path has been registered; ``False`` if the registration
        has failed

    Raises:
        RelengToolCriticalException: if the registration fails with
            ``critical=True``
    """
    success = False

    path = path_input(dir_)
    if path.is_dir() or force:
        path_str = str(path)
        if path_str not in sys.path:
            if prepend:
                sys.path.insert(0, path_str)
            else:
                sys.path.append(path_str)
            debug(f'registered module search path: {path}')
        success = True
    else:
        err('unable to register missing directory into module search path\n'
            f'    {path}')

    return success
