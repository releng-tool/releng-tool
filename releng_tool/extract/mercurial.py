# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from releng_tool.api import RelengExtractOptions
from releng_tool.tool.hg import HG
from releng_tool.util.io_execute import TextOrPath
from releng_tool.util.log import err
from releng_tool.util.log import log


def extract(
    opts: RelengExtractOptions,
) -> bool:
    """
    support extraction (checkout) of a mercurial cache into a build directory

    With provided extraction options, the extraction stage will be processed.
    A Mercurial extraction process will populate a working tree based off
    the cached Mercurial repository acquired from the fetch stage.

    Args:
        opts: the extraction options

    Returns:
        ``True`` if the extraction stage is completed; ``False`` otherwise
    """

    cache_dir = opts.cache_dir
    revision = opts.revision
    work_dir = opts.work_dir

    if not HG.exists():
        err('unable to extract package; mercurial (hg) is not installed')
        return False

    extract_args: list[TextOrPath] = [
        '--verbose',
        'clone',
        '--rev', revision,
        cache_dir,
        work_dir,
    ]

    log(f'checking out revision ({revision}) into work tree')
    if not HG.execute(extract_args, cwd=work_dir):
        err('unable to checkout revision')
        return False

    return True
