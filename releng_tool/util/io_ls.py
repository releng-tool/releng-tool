# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from __future__ import annotations
from pathlib import Path
from releng_tool.util.io_path import path_input
from releng_tool.util.log import log
import os


def ls(
    dir_: str | bytes | os.PathLike | None = None,
    *,
    recursive: bool = False,
) -> bool:
    """
    list a directory's contents

    .. versionadded:: 0.11
    .. versionchanged:: 2.0 Add support for ``recursive``.
    .. versionchanged:: 2.2 Accepts a str, bytes or os.PathLike.
    .. versionchanged:: 2.7 Provided directory will now expand variables.
    .. versionchanged:: 3.1 Directories always output POSIX path separators.
    .. versionchanged:: 3.1 Directory is optional (using working directory).

    Attempt to read a directory for its contents and prints this information
    to the configured output stream. If no directory is provided, the working
    directory will be used.

    An example when using in the context of script helpers is as follows:

    .. code-block:: python

        releng_ls('my-dir/')
        # another-dir/
        # file-a.txt
        # second-file.tgz

    Or when using the ``recursive`` argument.

    .. code-block:: python

        releng_ls('test-dir/', recursive=True)
        # another-dir/
        # another-dir/sub-dir/
        # another-dir/sub-dir/file-b.txt
        # file-c.txt

    The default output stream is standard output unless the runtime is
    configured in an API mode.

    Args:
        dir\\_: the directory or the working directory
        recursive: recursive search of entries

    Returns:
        ``True`` if the directory could be read and its contents have been
        printed to the standard output; ``False`` if the directory could not
        be read
    """

    if dir_:
        path = path_input(dir_)
    else:
        path = Path.cwd()

    if not path.is_dir():
        return False

    if recursive:
        path_obs = path.rglob('*')
    else:
        path_obs = path.iterdir()

    for p in sorted(path_obs):
        log(f'{p.relative_to(path).as_posix()}{_desc(p)}')

    return True


def _desc(path: Path) -> str:
    """
    provide a description of a path entry

    Args:
        path: the path

    Returns:
        a path description
    """

    desc = ''

    if path.is_dir():
        desc += '/'

    if path.is_symlink():
        desc += f' -> {path.readlink()}'

    return desc
