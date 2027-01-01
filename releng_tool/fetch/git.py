# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from dataclasses import dataclass
from pathlib import Path
from releng_tool.api import RelengFetchOptions
from releng_tool.packages import pkg_cache_key
from releng_tool.tool.git import GIT
from releng_tool.tool.git import RelengToolUnexpectedGitSubmoduleError
from releng_tool.util.io_mkdir import mkdir
from releng_tool.util.io_remove import path_remove
from releng_tool.util.log import debug
from releng_tool.util.log import err
from releng_tool.util.log import log
from releng_tool.util.log import note
from releng_tool.util.log import verbose
from releng_tool.util.log import warn
from releng_tool.util.strccenum import StrCcEnum
import os


class GitExistsType(StrCcEnum):
    """
    git exists type

    Enumeration of types of existence states when verifying a configured
    revision exists in a Git repository.

    Attributes:
        EXISTS_BRANCH: branch exists
        EXISTS_HASH: hash exists
        EXISTS_TAG: tag exists
        MISSING: revision does not exist
        MISSING_HASH: a hash-provided revision does not exist
    """
    EXISTS_BRANCH = 'exists_branch'
    EXISTS_HASH = 'exists_hash'
    EXISTS_TAG = 'exists_tag'
    MISSING = 'missing'
    MISSING_HASH = 'missing_hash'


class GitObjectFormat(StrCcEnum):
    """
    support git object formats

    Enumeration of Git object format types supported.

    Attributes:
        SHA1: SHA-1 object format
        SHA256: SHA-256 object format
    """
    SHA1 = 'sha1'
    SHA256 = 'sha256'


@dataclass
class GitSubmodule:
    """
    git submodule reference

    Tracks a detected submodule for a Git project.

    Attributes:
        cache_dir: the cache directory for this submodule
        path: the path/name of this submodule entry
        revision: the revision of the submodule
        url: the origin url of the submodule
    """
    cache_dir: Path
    path: str
    revision: str
    url: str


# types indicating a revision exists
REVISION_EXISTS = [
    GitExistsType.EXISTS_BRANCH,
    GitExistsType.EXISTS_HASH,
    GitExistsType.EXISTS_TAG,
]


def fetch(
    opts: RelengFetchOptions,
) -> Path | None:
    """
    support fetching from git sources

    With provided fetch options, the fetch stage will be processed.

    Args:
        opts: fetch options

    Returns:
        the fetched cache directory; ``None`` if fetching has failed
    """

    if not GIT.exists():
        err('unable to fetch package; git is not installed')
        return None

    # restrict protocols set to known-safe protocols; users can opt-out by
    # manually configuring GIT_ALLOW_PROTOCOL
    restrict_protocols = 'GIT_ALLOW_PROTOCOL' not in os.environ
    if restrict_protocols:
        os.environ['GIT_ALLOW_PROTOCOL'] = 'http:https:ssh:git'

    try:
        if opts._local_srcs:  # type: ignore[attr-defined]
            return fetch_local_srcs(opts)

        return fetch_default(opts)
    finally:
        # restore any restricted protocol state, if it was automatically set
        if restrict_protocols:
            os.environ.pop('GIT_ALLOW_PROTOCOL', None)


def fetch_default(
    opts: RelengFetchOptions,
) -> Path | None:
    """
    support fetching from git sources in a default operating mode

    With provided fetch options, the fetch stage will be processed.

    Args:
        opts: fetch options

    Returns:
        the fetched cache directory; ``None`` if fetching has failed
    """

    cache_dir = opts.cache_dir
    git_refspecs = opts._git_refspecs  # type: ignore[attr-defined]
    git_submodules = opts._git_submodules  # type: ignore[attr-defined]
    git_verify_rev = opts._git_verify_revision  # type: ignore[attr-defined]
    name = opts.name
    revision = opts.revision

    git_dir = f'--git-dir={cache_dir}'

    # check if we have the target revision cached; if so, package is ready
    if cache_dir.is_dir() and not opts.ignore_cache:
        erv = revision_exists(git_dir, revision)
        if erv in REVISION_EXISTS:
            # ensure configuration is properly synchronized
            if not _sync_git_configuration(opts):
                return None

            # if no explicit ignore-cache request and if the revision is a
            # branch, force ignore-cache on and allow fetching to proceed
            if opts.ignore_cache is None and erv == GitExistsType.EXISTS_BRANCH:
                opts.ignore_cache = True
            # verify revision if configured to do so
            elif git_verify_rev and not _verify_revision(
                    git_dir, revision, quiet=True):
                opts.ignore_cache = True
            # if configured for sub-modules, also check if we have the
            # sub-modules fetched
            elif git_submodules:
                debug('validating submodules are also cached')
                submodules = _extract_submodules(opts, cache_dir, revision)

                for submodule in submodules:
                    if not submodule.cache_dir.is_dir():
                        debug(f'missing submodule cache: {submodule.path}')
                        opts.ignore_cache = True
                        break

                    erv = revision_exists(
                        f'--git-dir={submodule.cache_dir}', submodule.revision)
                    if erv not in REVISION_EXISTS:
                        debug('missing submodule revision '
                             f'({submodule.revision}): {submodule.path}')
                        opts.ignore_cache = True
                        break

            # all cache checks pass, return the cache directory
            if not opts.ignore_cache:
                return cache_dir

    note('fetching {}...', name)

    # validate any cache directory (if one exists)
    has_cache, bad_validation = _validate_cache(cache_dir)
    if bad_validation:
        return None

    # if we have no cache for this repository, build one
    if not has_cache:
        if not mkdir(cache_dir):
            return None

        if not _create_bare_git_repo(opts, cache_dir, opts.site):
            return None

    # ensure configuration is properly synchronized
    if not _sync_git_configuration(opts):
        return None

    # fetch sources for this repository
    if not _fetch_srcs(opts, cache_dir, revision, refspecs=git_refspecs):
        return None

    # verify revision (if configured to check it)
    if git_verify_rev:
        if not _verify_revision(git_dir, revision):
            err('''\
failed to validate git revision

Package has been configured to require the verification of the GPG signature
for the target revision. The verification has failed. Ensure that the revision
is signed and that the package's public key has been registered in the system.

      Package: {}
     Revision: {}''', name, revision)
            return None

    # fetch submodules (if configured to do so)
    if git_submodules:
        if not _fetch_submodules(opts, cache_dir, revision):
            return None

    return cache_dir


def _fetch_srcs(
    opts: RelengFetchOptions,
    cache_dir: Path,
    revision: str,
    desc: str | None = None,
    refspecs: list[str] | None = None,
) -> bool:
    """
    invokes a git fetch call of the configured origin into a bare repository

    With a provided cache directory (``cache_dir``; bare repository), fetch the
    contents of a configured origin into the directory. The fetch call will
    use a restricted depth, unless configured otherwise. In the event a target
    revision cannot be found (if provided), an unshallow fetch will be made.

    This call may be invoked without a revision provided -- specifically, this
    can occur for submodule configurations which do not have a specific revision
    explicitly set.

    Args:
        opts: fetch options
        cache_dir: the bare repository to fetch into
        revision: expected revision desired from the repository
        desc: description to use for error message
        refspecs: additional refspecs to add to the fetch call

    Returns:
        ``True`` if the fetch was successful; ``False`` otherwise
    """

    git_depth = opts._git_depth  # type: ignore[attr-defined]
    git_dir = f'--git-dir={cache_dir}'
    quirks = opts._quirks  # type: ignore[attr-defined]

    if not desc:
        desc = f'repository: {opts.name}'

    log('fetching most recent sources')
    prepared_fetch_cmd = [
        git_dir,
        'fetch',
        '--progress',
        '--prune',
        'origin',
    ]

    # limit fetch depth
    target_depth = 1
    if git_depth is not None:
        target_depth = git_depth
    limited_fetch = (target_depth and 'releng.git.no_depth' not in quirks)

    depth_cmds = [
        '--depth',
        str(target_depth),
    ]

    # if a revision is provided, first attempt to do a revision-specific fetch
    quick_fetch = 'releng.git.no_quick_fetch' not in quirks
    if revision and quick_fetch:
        ls_cmd = [
            'ls-remote',
            '--exit-code',
            'origin',
        ]
        debug('checking if tag exists on remote')
        if GIT.execute([*ls_cmd, '--tags', f'refs/tags/{revision}'],
                cwd=cache_dir, quiet=True):
            debug('attempting a tag reference fetch operation')
            fetch_cmd = list(prepared_fetch_cmd)
            fetch_cmd.append(f'+refs/tags/{revision}:refs/tags/{revision}')
            if limited_fetch:
                fetch_cmd.extend(depth_cmds)

            if GIT.execute(fetch_cmd, cwd=cache_dir):
                debug('found the reference')
                return True

        debug('checking if reference exists on remote')
        if GIT.execute([*ls_cmd, '--heads', f'refs/heads/{revision}'],
                cwd=cache_dir, quiet=True):
            debug('attempting a head reference fetch operation')
            fetch_cmd = list(prepared_fetch_cmd)
            fetch_cmd.append(
                f'+refs/heads/{revision}:refs/remotes/origin/{revision}')
            if limited_fetch:
                fetch_cmd.extend(depth_cmds)

            if GIT.execute(fetch_cmd, cwd=cache_dir):
                debug('found the reference')
                return True

    # fetch standard (and configured) refspecs
    std_refspecs = [
        '+refs/heads/*:refs/remotes/origin/*',
        '+refs/tags/*:refs/tags/*',
    ]
    prepared_fetch_cmd.extend(std_refspecs)

    # allow fetching addition references if configured (e.g. pull requests)
    if refspecs:
        for ref in refspecs:
            prepared_fetch_cmd.append(
                f'+refs/{ref}:refs/remotes/origin/{ref}')

    fetch_cmd = list(prepared_fetch_cmd)
    if limited_fetch:
        fetch_cmd.extend(depth_cmds)

    if not GIT.execute(fetch_cmd, cwd=cache_dir):
        err('unable to fetch branches/tags from remote repository')
        return False

    if revision:
        verbose('verifying target revision exists')
        exists_state = revision_exists(git_dir, revision)
        if exists_state in REVISION_EXISTS:
            pass
        elif (exists_state == GitExistsType.MISSING_HASH and
                limited_fetch and git_depth is None):
            warn('failed to find hash on depth-limited fetch; fetching all...')

            fetch_cmd = list(prepared_fetch_cmd)
            fetch_cmd.append('--unshallow')

            if not GIT.execute(fetch_cmd, cwd=cache_dir):
                err('unable to unshallow fetch state')
                return False

            if revision_exists(git_dir, revision) not in REVISION_EXISTS:
                err(f'unable to find matching revision in {revision}\n'
                    f' (revision: {desc})')
                return False
        else:
            err(f'unable to find matching revision in {desc}\n'
                f' (revision: {revision})')
            return False

    return True


def revision_exists(
    git_dir: str,
    revision: str,
) -> GitExistsType:
    """
    check if the provided revision exists

    With attempt to find if the provided revision values (be it a branch, tag or
    hash value) exists in the provided Git directory.

    Args:
        git_dir: the Git directory
        revision: the revision (branch, tag, hash) to look for

    Returns:
        a value of ``GitExistsType``
    """

    if GIT.execute([git_dir, 'rev-parse', '--quiet', '--verify',
            'refs/tags/' + revision], quiet=True):
        return GitExistsType.EXISTS_TAG

    output: list[str] = []
    if not GIT.execute([git_dir, 'rev-parse', '--quiet', '--verify',
            revision], quiet=True, capture=output):
        if not GIT.execute([git_dir, 'rev-parse', '--quiet', '--verify',
                'origin/' + revision], quiet=True, capture=output):
            return GitExistsType.MISSING

    # confirm a hash-provided revision exists
    #
    # A call to `rev-parse` with a full hash may succeed even through the
    # hash does not exist in a repository (short hashes are valid though).
    # To handle this case, check if the revision matches the returned hash
    # valid provided. If so, perform a `cat-file` request to ensure the long
    # hash entry is indeed a valid commit.
    if output and output[0] == revision:
        if GIT.execute([git_dir, 'cat-file', '-t', revision], quiet=True):
            return GitExistsType.EXISTS_HASH

        return GitExistsType.MISSING_HASH

    return GitExistsType.EXISTS_BRANCH


def _create_bare_git_repo(
    opts: RelengFetchOptions,
    cache_dir: Path,
    site: str,
) -> bool:
    """
    create a bare git repository

    This call will build a bare Git repository in the provided cache
    directory. If the repository could not be created, an error message
    will be generated and this method will return ``False``.

    Args:
        opts: fetch options
        cache_dir: the cache/bare repository
        site: the origin of this repository

    Returns:
        ``True`` if the repository could be created; ``False`` otherwise
    """

    git_dir = f'--git-dir={cache_dir}'
    object_format = opts._git_object_format  # type: ignore[attr-defined]
    quirks = opts._quirks  # type: ignore[attr-defined]

    # We are about to create a bare repository. However, a bare repository
    # much match the object format of the remote is plans to bind to. If a
    # user explicitly indicates the object format to use, use it. For all
    # other cases, we will attempt to query the site for this information.
    if not object_format and 'releng.git.no_object_format' not in quirks:
        # query the remote's HEAD state with tracing enabled to help detected
        # the object format
        output: list[str] = []
        if GIT.execute(
                ['ls-remote', site, 'HEAD'],
                capture=output,
                env={'GIT_TRACE_PACKET': '1'},
                quiet=True,
            ):

            # parse output for any server response object format
            for line in output:
                if 'ls-remote< object-format=' in line:
                    raw_of = line.strip().split('object-format=')[1]
                    if raw_of in GitObjectFormat:
                        verbose(f'detected git object format: {raw_of}')
                        object_format = raw_of
                    else:
                        verbose(f'unsupported git object format: {raw_of}')

                    break
        else:
            err('failed to query git object format\n' + '\n'.join(output))
            return False
    elif object_format:
        debug(f'using explicit git object format: {object_format}')

    if not object_format:
        verbose('unknown git object format to use; using default')

    # prepare arguments to initialize the new local git repository
    git_init_args = [
        git_dir,
        'init',
        '--bare',
        '--quiet',
    ]

    if object_format:
        git_init_args.append(f'--object-format={object_format}')

    if GIT.execute(git_init_args, cwd=cache_dir):
        # After preparing the bare repository, remove the bare flag from the
        # configuration. This is to later allow interaction with this cache
        # for developers who may wish to interact with a Git file system
        # inside the build directory. During the extraction stage, we setup
        # a `.git` file with a reference to the cache directory. This should
        # allow users to invoke Git operations from inside the build
        # directory, but the Git client can complain that it is not a valid
        # repository setup. The error goes away when the configured Git
        # directory is not bare.
        if not GIT.execute([git_dir, 'config', '--unset', 'core.bare'],
                cwd=cache_dir):
            verbose('unable to remove bare configuration on repository')

        # Disable automatic garbage collection tasks on Git repositories
        # managed in the releng-tool playground -- repositories are interim;
        # no need for extra work.
        if not GIT.execute([git_dir, 'config', 'gc.auto', '0'],
                cwd=cache_dir):
            verbose('unable to disable maintenance mode on repository')

        # Disable automatic maintenance tasks on Git repositories managed in
        # the releng-tool playground -- repositories are interim; no need for
        # extra work.
        if not GIT.execute([git_dir, 'config', 'maintenance.auto', 'false'],
                cwd=cache_dir):
            verbose('unable to disable maintenance mode on repository')

        return True

    err('unable to initialize bare git repository')
    return False


def _sync_git_configuration(
    opts: RelengFetchOptions,
) -> bool:
    """
    ensure the git configuration is properly synchronized with this repository

    This call ensures that various Git configuration options are properly
    synchronized with the cached Git repository. This includes:

    - Ensuring the configured site is set as the origin of the repository. This
       is to help handle scenarios where a package's site has changed while
       content is already cached.
    - Ensure various `git config` options are set, if specific repository
       options need to be set (e.g. overriding `core.autocrlf`).

    Args:
        opts: fetch options

    Returns:
        ``True`` if the configuration has been synchronized; ``False`` otherwise
    """

    cache_dir = opts.cache_dir
    git_config = opts._git_config  # type: ignore[attr-defined]
    git_dir = f'--git-dir={cache_dir}'
    site = opts.site

    if not _sync_git_origin(cache_dir, site):
        return False

    # apply repository-specific configurations
    if git_config:
        for key, val in git_config.items():
            if not GIT.execute([git_dir, 'config', key, val], cwd=cache_dir):
                err('unable to apply configuration entry "{}" with value "{}"',
                    key, val)
                return False

    return True


def _sync_git_origin(
    cache_dir: Path,
    site: str,
) -> bool:
    """
    synchronize an origin site to a git configuration

    Ensures the configured site is set as the origin of the repository. This is
    to help handle scenarios where a package's site has changed while content is
    already cached.

    Args:
        cache_dir: the cache/bare repository
        site: the site that should be set

    Returns:
        ``True`` if the site is synchronized; ``False`` otherwise
    """

    git_dir = f'--git-dir={cache_dir}'

    # silently try to add origin first, to lazily handle a missing case
    GIT.execute([git_dir, 'remote', 'add', 'origin', site],
        cwd=cache_dir, quiet=True)

    if not GIT.execute([git_dir, 'remote', 'set-url', 'origin', site],
            cwd=cache_dir):
        err('unable to ensure origin is set on repository cache')
        return False

    return True


def _extract_submodules(
    opts: RelengFetchOptions,
    cache_dir: Path,
    revision: str,
) -> list[GitSubmodule]:
    """
    extract known submodules on a provided cache/bare repository

    Using a provided bare repository, query for submodules that exist for
    the configured revision.

    Args:
        opts: fetch options
        cache_dir: the cache/bare repository
        revision: the revision (branch, tag, hash) to fetch

    Returns:
        list of submodule entries

    Raises:
        RelengToolUnexpectedGitSubmoduleError: if an unexpected issues was
            detected querying for submodules
    """
    assert revision
    entries: list[GitSubmodule] = []

    git_dir = f'--git-dir={cache_dir}'

    # find a .gitmodules configuration on the target revision
    tree_ref = revision
    submodule_ref = f'{tree_ref}:.gitmodules'
    rv, raw_submodules = GIT.execute_rv(git_dir, 'show', submodule_ref)
    if rv != 0:
        tree_ref = f'origin/{revision}'
        submodule_ref = f'{tree_ref}:.gitmodules'
        rv, raw_submodules = GIT.execute_rv(git_dir, 'show', submodule_ref)
        if rv != 0:
            verbose('no git submodules file detected for this revision')
            return entries

    debug('parsing git submodules file...')
    cfg = GIT.parse_cfg_str(raw_submodules)
    if not cfg:
        verbose('no git submodules file detected for this revision')
        return entries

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
        verbose('detected submodule: {}', submodule_path)

        submodule_url = cfg.get(sec_name, 'url')
        if not submodule_url:
            err('unable to determine submodule url: (empty)')
            raise RelengToolUnexpectedGitSubmoduleError
        debug('submodule url: {}', submodule_url)

        dummy_path = opts.cache_dir
        if not GIT.is_valid_submodule_path(dummy_path, submodule_path):
            err(f'invalid submodule path detected: {submodule_path}')
            raise RelengToolUnexpectedGitSubmoduleError

        rev_ref = f'{tree_ref}:{submodule_path}'
        rv, submodule_revision = GIT.execute_rv(git_dir, 'rev-parse', rev_ref)
        if rv != 0:
            err(f'unable to determine submodule revision: {submodule_path}')
            raise RelengToolUnexpectedGitSubmoduleError

        debug('submodule revision: {}', submodule_revision)

        ckey = pkg_cache_key(submodule_url)
        root_cache_dir = opts.cache_dir.resolve().parent
        submodule_cache_dir = root_cache_dir / ckey

        submodule_entry = GitSubmodule(
            cache_dir=submodule_cache_dir,
            path=submodule_path,
            revision=submodule_revision,
            url=submodule_url,
        )
        entries.append(submodule_entry)

    return entries


def _fetch_submodules(
    opts: RelengFetchOptions,
    cache_dir: Path,
    revision: str,
) -> bool:
    """
    fetch the submodules on a provided cache/bare repository

    Using a provided bare repository, submodules configured at the provided
    revision will be fetched into the bare repository's modules directory. If it
    has been detected that a submodule contains additional submodules, they will
    also be fetched into a cache directory.

    Args:
        opts: fetch options
        cache_dir: the cache/bare repository
        revision: the revision (branch, tag, hash) to fetch

    Returns:
        ``True`` if submodules have been processed; ``False`` otherwise
    """

    submodules = _extract_submodules(opts, cache_dir, revision)

    for submodule in submodules:
        # fetch/cache the submodule repository
        if not _fetch_submodule(opts, submodule.path, submodule.cache_dir,
                submodule.revision, submodule.url):
            return False

        # process nested submodules
        if not _fetch_submodules(opts, submodule.cache_dir, submodule.revision):
            return False

    return True


def _fetch_submodule(
    opts: RelengFetchOptions,
    name: str,
    cache_dir: Path,
    revision: str,
    site: str,
) -> bool:
    """
    fetch a submodule into a provided cache/bar repository

    Fetches an individual submodule into the provided cache directory. The
    origin of the submodule is provided via the ``site`` argument. A revision,
    if provided, can be used to help verify the target revision desired for a
    submodule; however, it is not required (e.g. when a repository does not set
    an explicit submodule revision).

    Args:
        opts: fetch options
        name: the name of the submodule (for state messages)
        cache_dir: the cache/bare repository to fetch into
        revision: the revision (branch, tag, hash) to fetch
        site: the site to fetch the submodule from

    Returns:
        ``True`` if the submodule has been fetched; ``False`` otherwise
    """
    git_dir = f'--git-dir={cache_dir}'

    # check if we have the target revision cached; if so, submodule is ready
    if cache_dir.is_dir() and not opts.ignore_cache:
        if not revision:
            return _sync_git_origin(cache_dir, site)

        if revision_exists(git_dir, revision) in REVISION_EXISTS:
            return _sync_git_origin(cache_dir, site)

    log('processing submodule (package: {}) {}...', opts.name, name)

    # validate any cache directory (if one exists)
    has_cache, bad_validation = _validate_cache(cache_dir)
    if bad_validation:
        return False

    # if we have no cache for this repository, build one
    if not has_cache:
        if not mkdir(cache_dir):
            return False

        if not _create_bare_git_repo(opts, cache_dir, site):
            return False

    # ensure configuration is properly synchronized
    if not _sync_git_origin(cache_dir, site):
        return False

    # fetch sources for this submodule
    desc = f'submodule ({opts.name}): {name}'
    return _fetch_srcs(opts, cache_dir, revision, desc=desc)


def _validate_cache(
    cache_dir: Path,
) -> tuple[bool, bool]:
    """
    validate an existing cache directory to fetch on

    A fetch operation may occur on an existing cache directory, typically when
    a force-fetch or a configured revision has changed. This call helps
    validate the existing cache directory (from a bad state such as a corrupted
    repository). If a cache directory does exist,

    Args:
        cache_dir: the cache/bare repository to fetch into

    Returns:
        a 2-tuple (if a cache directory exists; and if validation failed)
    """

    git_dir = f'--git-dir={cache_dir}'

    bad_validation = False
    has_cache = False
    if cache_dir.is_dir():
        log('cache directory detected; validating')
        if GIT.execute([git_dir, 'rev-parse'], cwd=cache_dir, quiet=True):
            debug('cache directory validated')
            has_cache = True
        else:
            log('cache directory has errors; will re-downloaded')
            if not path_remove(cache_dir):
                err('unable to cleanup cache folder for package\n'
                   f' (cache folder: {cache_dir.as_posix()})')
                bad_validation = True

    return has_cache, bad_validation


def _verify_revision(
    git_dir: str,
    revision: str,
    *,
    quiet: bool = False,
) -> bool:
    """
    verify the gpg signature for a target revision

    The GPG signature for a provided revision (tag or commit) will be checked
    to validate the revision.

    Args:
        git_dir: the Git directory
        revision: the revision to verify
        quiet: whether or not the log if verification is happening

    Returns:
        ``True`` if the revision is signed; ``False`` otherwise
    """

    if not quiet:
        log('verifying the gpg signature on the target revision')
    else:
        verbose('verifying the gpg signature on the target revision')

    if GIT.execute([git_dir, 'rev-parse', '--quiet',
            '--verify', revision + '^{tag}'], quiet=True):
        verified_cmd = 'verify-tag'
    else:
        verified_cmd = 'verify-commit'

        # acquire the commit if (if not already set), to ensure we can verify
        # against commits or branches
        rv, revision = GIT.execute_rv(git_dir, 'rev-parse', revision)
        if rv != 0:
            verbose('failed to determine the commit id for a revision')
            return False

    return GIT.execute([git_dir, verified_cmd, revision], quiet=quiet)


def fetch_local_srcs(
    opts: RelengFetchOptions,
) -> Path | None:
    """
    support fetching from git sources in a local-sources mode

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

    if not GIT.execute(['clone', site, '--progress', target_dir]):
        err('unable to clone git repository')
        return None

    return cache_dir
