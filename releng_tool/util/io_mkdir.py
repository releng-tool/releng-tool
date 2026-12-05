# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from __future__ import annotations
from pathlib import Path
from releng_tool.util.critical import critical_handler
from releng_tool.util.io_path import path_input
from releng_tool.util.log import err
import os


def mkdir(
    dir_: str | bytes | os.PathLike,
    *args: str | bytes | os.PathLike,
    quiet: bool = False,
) -> Path | None:
    """
    ensure the provided directory exists

    Create the provided directory. If the directory already exists, this method
    has no effect. If the directory does not exist and could not be created,
    this method will return ``None``. For error scenarios, an error message
    will be pushed to the output stream (unless ``quiet=True``).

    Args:
        dir\\_: the directory
        *args: additional components of the directory
        quiet: whether or not to suppress output

    Returns:
        the directory that exists; ``None`` if the directory could not
        be created
    """

    final_dir = Path(path_input(dir_), *map(path_input, args))
    try:
        final_dir.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        if not quiet:
            err('unable to create directory: {}\n'
                '    {}', final_dir, e)
        return None

    return final_dir


@critical_handler()
def releng_mkdir(
    dir_: str | bytes | os.PathLike,
    *args: str | bytes | os.PathLike,
    critical: bool = True,  # noqa: ARG001
    quiet: bool = False,
) -> Path | None:
    """
    ensure the provided directory exists (default-critical)

    .. versionadded:: 0.3
    .. versionchanged:: 0.13 Add support for ``critical``.
    .. versionchanged:: 1.3 Accepts multiple paths components.
    .. versionchanged:: 1.3 Returns the created path.
    .. versionchanged:: 2.2 Accepts a str, bytes or os.PathLike.
    .. versionchanged:: 2.7 Provided directory will now expand variables.
    .. versionchanged:: 4.4 Defaults to ``critical=True``.
    .. versionchanged:: 4.4 Exception thrown is now based on
        ``RelengToolCriticalException``.

    Create the provided directory. If the directory already exists, this method
    has no effect. If the directory does not exist and could not be created,
    this call will default issue a critical exit. If ``critical=False``, this
    method will return ``None``. For error scenarios, an error message will be
    pushed to the output stream (unless ``quiet=True``).

    An example when using in the context of script helpers is as follows:

    .. code-block:: python

        releng_mkdir('my-directory')
        log('directory exists or was created')

        target_dir = releng_mkdir(TARGET_DIR, 'sub-folder', critical=False)
        if target_dir:
            # output] target directory: <target>/sub-folder
            log('target directory:', target_dir)
        else:
            log('directory was not created')

    Args:
        dir\\_: the directory
        *args: additional components of the directory
        critical: whether or not to stop execution on failure
        quiet: whether or not to suppress output

    Returns:
        the directory that exists; ``None`` if the directory could not
        be created

    Raises:
        RelengToolCriticalException: if the directory could not be created
            when ``critical=True``
    """

    final_dir = Path(path_input(dir_), *map(path_input, args))
    try:
        final_dir.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        if not quiet:
            err('unable to create directory: {}\n'
                '    {}', final_dir, e)
        return None

    return mkdir(
        dir_,
        *args,
        quiet=quiet,
    )
