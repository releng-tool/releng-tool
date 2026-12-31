# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from __future__ import annotations
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from releng_tool.exceptions import RelengToolCriticalException
from releng_tool.util.io_mkdir import mkdir
from releng_tool.util.io_path import path_input
from releng_tool.util.io_remove import path_remove
from releng_tool.util.io_wd import wd as work_dir
from releng_tool.util.log import warn
import errno
import os
import sys
import tempfile


@contextmanager
def temp_dir(
    dir_: str | bytes | os.PathLike | None = None,
    *args: str | bytes | os.PathLike,
    wd: bool = False,
) -> Iterator[str]:
    """
    generate a context-supported temporary directory

    .. versionchanged:: 2.2 Accepts a str, bytes or os.PathLike.
    .. versionchanged:: 2.2 Add support for ``*args`` and ``wd``.
    .. versionchanged:: 2.7 Provided directory will now expand variables.
    .. versionchanged:: 5.0 Exception thrown is now based on
        ``RelengToolCriticalException``.

    Creates a temporary directory in the provided directory ``dir_`` (or system
    default, if not provided). This is a context-supported call and will
    automatically remove the directory when completed. If the provided
    directory does not exist, it will be created. If the directory could not be
    created, a ``RelengToolCriticalException`` exception will be thrown.

    An example when using in the context of script helpers is as follows:

    .. code-block:: python

        with releng_tmpdir() as dir_:
            log(dir_)

    To use the temporary directory as the working directory:

    .. code-block:: python

        with releng_tmpdir(wd=True) as dir_:
            # invoked in temporary folder

        # invoked in original working directory

    To create a temporary directory inside a base folder:

    .. code-block:: python

        with releng_tmpdir(OUTPUT_DIR) as dir_:
            log(dir_)

    The base directory can also be provided in parts:

    .. code-block:: python

        with releng_tmpdir(OUTPUT_DIR, 'sub-folder') as dir_:
            log(dir_)

    Args:
        dir\\_: the directory path to create the temporary directory in
        *args: additional components of the directory path
        wd: whether to use the temporary directory as the working directory

    Raises:
        RelengToolCriticalException: the base directory does not exist and
            could not be created
    """

    base_dir = None
    if dir_:
        base_dir = Path(path_input(dir_), *map(path_input, args))
        if not mkdir(base_dir):
            raise FailedToPrepareBaseDirectoryError(base_dir)

    tmp_dir = tempfile.mkdtemp(prefix='.releng-tmp-', dir=base_dir)

    # resolve Windows 8.3 filenames
    if sys.platform == 'win32':
        tmp_dir = os.path.realpath(tmp_dir)

    try:
        if wd:
            with work_dir(tmp_dir):
                yield tmp_dir
        else:
            yield tmp_dir
    finally:
        try:
            path_remove(tmp_dir)
        except OSError as e:
            if e.errno != errno.ENOENT:
                warn('unable to cleanup temporary directory: {}\n'
                     '    {}', tmp_dir, e)


class FailedToPrepareBaseDirectoryError(RelengToolCriticalException):
    """
    raised when a base directory could not be prepared
    """
