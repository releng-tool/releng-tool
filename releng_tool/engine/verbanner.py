# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from releng_tool.defs import VcsType
from releng_tool.opts import RelengEngineOptions
from releng_tool.packages.package import RelengPackage
from releng_tool.util.log import log
from releng_tool.util.log import note
from releng_tool.util.log import verbose
import time


# duration to wait after displaying versions at the start of a run
DEFAULT_DELAY_START_SECONDS = 10


def package_versions_banner(
    opts: RelengEngineOptions,
    pkgs: list[RelengPackage],
    *,
    no_delay: bool = False,
    resolve_revisions: bool = False,
) -> None:
    """
    request to print package versions to the output stream

    This call will help print known package revisions during the start of a
    releng-tool run. This is primarily to help with logging inspection for
    runs such as CI, where developers can inspect what revisions are going to
    or have be used (without having to check content such as SBOMs).

    Args:
        opts: options used to configure the engine
        pkgs: the packages to be processed
        no_delay: never perform a delay
        resolve_revisions: attempt to resolve a package revision
    """

    # ignore for any explicit action run
    if opts.gbl_action or opts.pkg_action or opts.target_action:
        return

    # ignore banner if project opts out of printing this information
    if 'releng.log.skip_package_versions_banner' in opts.quirks:
        return

    # compile a list of package-versions to print before attempting to output
    #
    # We prepare ahead of time for two reasons:
    #  - Easily skip scenarios where we have no revisioned packages.
    #  - If resolving revisions, we want to pre-resolve to avoid the chance of
    #    debug/verbose prints mixing with execute-related output.
    entries: list[str] = []
    if resolve_revisions:
        verbose('compiling list of final package revisions...')

    for pkg in sorted(pkgs, key=lambda pkg: pkg.name):
        # if we have revision, use it in the print
        if pkg.revision:
            revision_desc = pkg.revision

            match pkg.vcs_type:
                # for SVN-based packages, handle special revision markers
                # where `HEAD` is used in combination with a version hint
                # over a raw SVN revision identifier
                case VcsType.SVN:
                    if pkg.revision == 'HEAD' and pkg.version:
                        revision_desc = f'{pkg.version} ({pkg.revision})'

            # append a resolved revision if asked/able
            if resolve_revisions:
                resolved_revision = pkg.resolved_revision
                if resolved_revision and pkg.revision != resolved_revision:
                    revision_desc += f' ({resolved_revision})'

            entries.append(f'{pkg.name}: {revision_desc}')
        # although, not all packages may have a revision (e.g. site-only fetch);
        # if we have a site, try printing it instead
        elif pkg.site:
            entries.append(f'{pkg.name}: {pkg.site}')

    # if we have no entries, stop
    if not entries:
        return

    # print version banner
    note('package version configuration')
    for entry in entries:
        log(entry)

    # if a user requests to wait a moment after dumping the revision
    # information, hold
    if opts.delay_start and not no_delay:
        verbose('delaying start for a moment (per user request)...')
        time.sleep(DEFAULT_DELAY_START_SECONDS)
