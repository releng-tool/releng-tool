# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from pathlib import Path
from releng_tool.api import RelengFetchOptions
from releng_tool.tool.svn import SVN
from releng_tool.util.io_tar import tar_cachefile
from releng_tool.util.log import err
from releng_tool.util.log import log
from releng_tool.util.log import note


def fetch(
    opts: RelengFetchOptions,
) -> Path | None:
    """
    support fetching from svn sources

    With provided fetch options, the fetch stage will be processed.

    Args:
        opts: fetch options

    Returns:
        the fetched cache content; ``None`` if fetching has failed
    """

    if not SVN.exists():
        err('unable to fetch package; svn is not installed')
        return None

    if opts._local_srcs:  # type: ignore[attr-defined]
        return fetch_local_srcs(opts)

    return fetch_default(opts)


def fetch_default(
    opts: RelengFetchOptions,
) -> Path | None:
    """
    support fetching from svn sources in a default operating mode

    With provided fetch options, the fetch stage will be processed.

    Args:
        opts: fetch options

    Returns:
        the fetched cache file; ``None`` if fetching has failed
    """

    cache_file = opts.cache_file
    name = opts.name
    revision = opts.revision
    site = opts.site
    work_dir = opts.work_dir

    note(f'fetching {name}...')

    log('checking out sources')
    if not SVN.execute(['checkout', '-r', revision, site, work_dir],
            cwd=work_dir):
        err('unable to checkout module')
        return None

    log('caching sources')
    if not tar_cachefile(work_dir, cache_file, name, '.svn'):
        return None

    return cache_file


def fetch_local_srcs(
    opts: RelengFetchOptions,
) -> Path | None:
    """
    support fetching from svn sources in a local-sources mode

    With provided fetch options, the fetch stage will be processed.

    Args:
        opts: fetch options

    Returns:
        the fetched cache directory; ``None`` if fetching has failed
    """

    cache_dir = opts.cache_dir
    name = opts.name
    site = opts.site
    target_dir = opts._build_dir  # type: ignore[attr-defined]

    note('fetching {}...', name)

    if not SVN.execute(['checkout', site, target_dir]):
        err('unable to checkout module')
        return None

    return cache_dir
