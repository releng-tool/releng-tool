# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from __future__ import annotations
from itertools import chain
from releng_tool.util.io_path import path_input
from shutil import copyfileobj
import os
import sys


def cat(
    file: str | bytes | os.PathLike,
    *args: str | bytes | os.PathLike,
) -> bool:
    """
    concatenate files and print on the output stream

    .. versionadded:: 0.11
    .. versionchanged:: 2.2 Accepts a str, bytes or os.PathLike.
    .. versionchanged:: 2.7 Provided file will now expand variables.

    Attempts to read one or more files provided to this call. For each file, it
    will be read and printed out to the output stream.

    An example when using in the context of script helpers is as follows:

    .. code-block:: python

        releng_cat('my-file')

    When attempting to output multiple files:

    .. code-block:: python

        releng_cat(
            'my-file1',
            'my-file2',
            'my-file3',
        )

    The default output stream is standard output unless the runtime is
    configured in an API mode.

    Args:
        file: the file
        *args: additional files to include

    Returns:
        ``True`` if all the files exist and were printed to the output stream;
        ``False`` if one or more files could not be read
    """

    files = []

    for f in chain([file], args):
        fentry = path_input(f)

        if not fentry.is_file():
            return False

        files.append(fentry)

    try:
        for fentry in files:
            with fentry.open(encoding='utf-8') as fp:
                copyfileobj(fp, sys.stdout)
    except OSError:
        return False
    else:
        return True
