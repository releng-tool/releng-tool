# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from __future__ import annotations
from pathlib import Path
from releng_tool.util.io_path import path_input
import os


def touch(
    file: str | bytes | os.PathLike,
    *args: str | bytes | os.PathLike,
) -> bool:
    """
    update a file's access/modifications times

    .. versionchanged:: 2.2 Accepts a str, bytes or os.PathLike.
    .. versionchanged:: 2.2 Add support for ``*args``.
    .. versionchanged:: 2.7 Provided file will now expand variables.

    Attempts to update the access/modifications times on a file. If the file
    does not exist, it will be created. This utility call operates in the same
    fashion as the ``touch`` system command.

    An example when using in the context of script helpers is as follows:

    .. code-block:: python

        if releng_touch('my-file'):
            log('file was created/updated')
        else:
            log('file was not created/updated')

    The path can be provided in parts. For example, to touch a file under
    ``my-folder/my-file``, the following could be used:

    .. code-block:: python

        if releng_touch('my-folder', 'my-file'):
            log('file was created/updated')
        else:
            log('file was not created/updated')

    Args:
        file: the file path
        *args: additional components of the file path

    Returns:
        ``True`` if the file was created/updated; ``False`` if the file could
        not be created/updated
    """

    final_file = Path(path_input(file), *map(path_input, args))

    try:
        container = final_file.parent
        container.mkdir(parents=True, exist_ok=True)

        final_file.touch(exist_ok=True)
    except OSError:
        return False
    else:
        return True
