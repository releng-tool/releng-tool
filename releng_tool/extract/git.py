# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from pathlib import Path
from releng_tool.api import RelengExtractOptions
from releng_tool.packages import pkg_cache_key
from releng_tool.tool.git import GIT
from releng_tool.tool.git import RelengToolUnexpectedGitSubmoduleError
from releng_tool.util.io_copy import path_copy_into
from releng_tool.util.log import debug
from releng_tool.util.log import err
from releng_tool.util.log import log
from releng_tool.util.log import verbose
from releng_tool.util.log import warn


def extract(
    opts: RelengExtractOptions,
) -> bool:
    """
    support extraction (checkout) of a git cache into a build directory

    With provided extraction options, the extraction stage will be processed.
    A Git extraction process will populate a working tree based off the
    cached Git tree acquired from the fetch stage.

    Args:
        opts: the extraction options

    Returns:
        ``True`` if the extraction stage is completed; ``False`` otherwise
    """

    cache_dir = opts.cache_dir
    git_submodules = opts._git_submodules  # type: ignore[attr-defined]
    revision = opts.revision
    work_dir = opts.work_dir

    if not GIT.exists():
        err('unable to extract package; git is not installed')
        return False

    # extract the package
    if not _workdir_extract(opts, cache_dir, work_dir, revision):
        return False

    # extract submodules (if configured to do so)
    if git_submodules:
        if not _process_submodules(opts, cache_dir, work_dir, revision):
            return False

    return True


def _process_submodules(
    opts: RelengExtractOptions,
    cache_dir: Path,
    work_dir: Path,
    revision: str,
) -> bool:
    """
    process submodules for an extracted repository

    After extracting a repository to a working tree, this call can be used to
    extract any tracked submodules configured on the repository. The
    ``.gitmodules`` file is parsed for submodules and caches will be populated
    for each submodule. This call is recursive.

    Args:
        opts: the extraction options
        cache_dir: the cache repository that may be holding submodules
        work_dir: the working directory to look for submodules
        revision: the revision of the repository that may be holding submodules

    Returns:
        ``True`` if submodules have been processed; ``False`` otherwise

    Raises:
        RelengToolUnexpectedGitSubmoduleError: if an unexpected issues was
            detected processing submodule configuration
    """

    git_dir = f'--git-dir={cache_dir}'

    git_modules_file = work_dir / '.gitmodules'
    if not git_modules_file.exists():
        return True

    debug('parsing git submodules file: {}', git_modules_file)
    cfg = GIT.parse_cfg_file(git_modules_file)
    if not cfg:
        err('failed to parse git submodule')
        return False

    for sec_name in cfg.sections():
        if not sec_name.startswith('submodule'):
            continue

        if not cfg.has_option(sec_name, 'path') or \
                not cfg.has_option(sec_name, 'url'):
            debug('submodule section missing path/url')
            continue

        submodule_path = cfg.get(sec_name, 'path')
        if not submodule_path:
            err('unable to determine submodule path: (empty)')
            raise RelengToolUnexpectedGitSubmoduleError
        debug('submodule path: {}', submodule_path)

        submodule_url = cfg.get(sec_name, 'url')
        if not submodule_url:
            err('unable to determine submodule url: (empty)')
            raise RelengToolUnexpectedGitSubmoduleError
        debug('submodule url: {}', submodule_url)

        if not GIT.is_valid_submodule_path(work_dir, submodule_path):
            err(f'invalid submodule path detected: {submodule_path}')
            raise RelengToolUnexpectedGitSubmoduleError

        rev_ref = f'{revision}:{submodule_path}'
        rv, submodule_revision = GIT.execute_rv(git_dir, 'rev-parse', rev_ref)
        if rv != 0:
            err(f'unable to determine submodule revision: {submodule_path}')
            return False

        log('extracting submodule ({}): {}', opts.name, submodule_path)
        debug('submodule revision: {}', submodule_revision)

        ckey = pkg_cache_key(submodule_url)
        sm_cache_dir = opts.cache_dir.absolute().parent / ckey
        sm_work_dir = (work_dir / submodule_path).resolve()

        if not _workdir_extract(
                opts, sm_cache_dir, sm_work_dir, submodule_revision):
            return False

        # process nested submodules
        if not _process_submodules(
                opts, sm_cache_dir, sm_work_dir, submodule_revision):
            return False

    return True


def _workdir_extract(
    opts: RelengExtractOptions,
    cache_dir: Path,
    work_dir: Path,
    revision: str,
) -> bool:
    """
    extract a provided revision from a cached repository to a work tree

    Using a provided cached repository (``cache_dir``) and a working tree
    (``work_dir``), extract the contents of the repository using the providing
    ``revision`` value. This call will force the working directory to match the
    target revision. In the case where the work tree is diverged, the contents
    will be replaced with the origin's revision.

    Args:
        opts: the extraction options
        cache_dir: the cache repository
        work_dir: the working directory
        revision: the revision

    Returns:
        ``True`` if the extraction has succeeded; ``False`` otherwise
    """

    git_dir = f'--git-dir={cache_dir}'
    quirks = opts._quirks  # type: ignore[attr-defined]
    work_tree = f'--work-tree={work_dir}'

    log(f'checking out revision ({revision}) into work tree')
    if not GIT.execute([git_dir, work_tree, '-c', 'advice.detachedHead=false',
                'checkout', '--force', revision],
            cwd=work_dir):
        err('unable to checkout revision')
        return False

    verbose('ensure target revision is up-to-date in work tree')
    origin_revision = f'origin/{revision}'
    output: list[str] = []
    if GIT.execute([git_dir, 'rev-parse', '--quiet', '--verify',
            origin_revision], quiet=True, capture=output):
        remote_revision = ''.join(output)

        output = []
        GIT.execute([git_dir, 'rev-parse', '--quiet', '--verify', 'HEAD'],
            quiet=True, capture=output)
        local_revision = ''.join(output)

        debug('remote revision: {}', remote_revision)
        debug('local revision: {}', local_revision)

        if local_revision != remote_revision:
            warn(f'''\
diverged revision detected; attempting to correct...
  local: {local_revision}
 remote: {remote_revision}''')

            if not GIT.execute(
                    [
                        git_dir,
                        work_tree,
                        'reset',
                        '--hard',
                        origin_revision,
                    ], cwd=work_dir):
                err('unable to checkout revision')
                return False

    # always dump git hash to aid in logging
    output = []
    GIT.execute([git_dir, 'rev-parse', '--quiet', '--verify', 'HEAD'],
        quiet=True, capture=output)
    local_revision = ''.join(output)
    if revision != local_revision:
        log(f'working tree hash: {local_revision}')

    # Setup a `.git` file with a path to the cache directory. This should
    # help provide a way for developers to interact with Git inside a
    # package's build directory for development/testing purposes.
    #
    # Also, there is an alternative quirk which just performs a full copy
    # of the cache into the output directory. This can be useful in mixed
    # partition/permission environments, where the Git client may complain
    # about the referenced cache directory not being a safe directory.
    git_file = work_dir / '.git'
    if not git_file.exists():
        if 'releng.git.replicate_cache' in quirks:
            debug('attempting to replicate .git directory')
            if not path_copy_into(cache_dir, git_file, critical=False):
                verbose('failed to replicate .git directory')
        else:
            with open(git_file, 'w') as f:
                f.write(f'gitdir: {cache_dir}\n')

    return True
