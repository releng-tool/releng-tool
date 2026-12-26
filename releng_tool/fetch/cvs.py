# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from pathlib import Path
from releng_tool.api import RelengFetchOptions
from releng_tool.tool.cvs import CVS
from releng_tool.util.io import interpret_stem_extension
from releng_tool.util.io_mkdir import mkdir
from releng_tool.util.io_tar import tar_cachefile
from releng_tool.util.log import err
from releng_tool.util.log import log
from releng_tool.util.log import note
from releng_tool.util.log import verbose


def fetch(
    opts: RelengFetchOptions,
) -> Path | None:
    """
    support fetching from cvs sources

    With provided fetch options, the fetch stage will be processed.

    Args:
        opts: fetch options

    Returns:
        the fetched cache file; ``None`` if fetching has failed
    """

    if not CVS.exists():
        err('unable to fetch package; cvs is not installed')
        return None

    if opts._local_srcs:  # type: ignore[attr-defined]
        return fetch_local_srcs(opts)

    return fetch_default(opts)


def fetch_default(
    opts: RelengFetchOptions,
) -> Path | None:
    """
    support fetching from cvs sources in a default operating mode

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

    cache_basename = cache_file.name
    cache_stem, __ = interpret_stem_extension(cache_basename)

    note('fetching {}...', name)

    cvsroot, module = _extract_site(site)
    if not cvsroot or not module:
        return None

    log('checking out sources')
    if not CVS.execute(['-d', cvsroot, 'checkout', '-d', cache_stem,
            '-r', revision, module], cwd=work_dir):
        err('unable to checkout module')
        return None

    cvs_module_dir = work_dir / cache_stem
    if not cvs_module_dir.exists():
        err('no sources available for the provided revision')
        return None

    log('caching sources')
    if not tar_cachefile(cvs_module_dir, cache_file, cache_stem, 'CVS'):
        return None

    return cache_file


def fetch_local_srcs(
    opts: RelengFetchOptions,
) -> Path | None:
    """
    support fetching from cvs sources in a local-sources mode

    With provided fetch options, the fetch stage will be processed.

    Args:
        opts: fetch options

    Returns:
        the fetched cache file; ``None`` if fetching has failed
    """

    cache_dir = opts.cache_dir
    name = opts.name
    site = opts.site
    target_dir = opts._build_dir  # type: ignore[attr-defined]

    note('fetching {}...', name)

    cvsroot, module = _extract_site(site)
    if not cvsroot or not module:
        return None

    # cvs does not allow us to explicitly clone into a specific directory;
    # instead, adjust the working directory to where the folder will be held
    # and execute the checkout to specify the directory stem to use
    container_dir = target_dir.parent
    basename = target_dir.name

    # CVS requires the base directory exists before attempting to checkout
    verbose('preparing container directory')
    if not mkdir(container_dir):
        return None

    if not CVS.execute(['-d', cvsroot, 'checkout', '-d', basename, module],
            cwd=container_dir):
        err('unable to checkout module')
        return None

    return cache_dir


def _extract_site(
    site: str,
) -> tuple[str, str] | tuple[None, None]:
    """
    extracts the cvsroot and module from a configure site value

    When a CVS-specific site value is provided, it is combination of the
    CVSROOT and the module name (separated by a space). This call helps
    extract and returns the pair. If an issue is detected, an error is
    generated to the standard error string and `None` values are returned.

    Args:
        site: the site value

    Returns:
        tuple of the cvsroot and module
    """

    try:
        cvsroot, module = site.rsplit(' ', 1)
    except ValueError:
        err('''\
improper cvs site defined

The provided CVS site does not define both the CVSROOT as well as the target
module to checkout. For example:

    :pserver:anonymous@cvs.example.com:/var/lib/cvsroot mymodule

 Site: {}''', site)
        return None, None
    else:
        return cvsroot, module
