# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from collections.abc import Sequence
from pathlib import Path
from releng_tool.defs import VcsType
from releng_tool.opts import RelengEngineOptions
from releng_tool.packages.package import RelengPackage
from releng_tool.tool.cargo import CARGO
from releng_tool.util.io_execute import TextOrPath
from releng_tool.util.io_wd import wd
from releng_tool.util.log import debug
from releng_tool.util.log import verbose
from releng_tool.util.log import warn
import os
import posixpath
import tomllib


# folder name (under build) where all cargo packages will target
CARGO_COMMON_TARGET = '.releng-tool-cargo-target'

# manifest for cargo packages
CARGO_MANIFEST = 'Cargo.toml'


def cargo_package_clean(
    opts: RelengEngineOptions,
    pkg: RelengPackage,
) -> None:
    """
    perform a cargo package clean

    Cargo packages are treated differently for a build. Instead of having
    each Cargo package being contained in their own build directory, we
    "need" to place them into a common target (i.e. CARGO_COMMON_TARGET).
    Cargo has its own world for dealing with profile building, and there
    is no graceful way to manipulate Cargo to process packages to use
    releng-tool package-specific build directories along with a separate
    staging folder.

    Instead, we have all Cargo packages use a shared target directory.
    This can allow Cargo to build these packages together, versus having
    to rebuild each component per package. This does complicate releng-tool's
    package-specific clean capability, since it is more than just removing
    the build directory contents. To deal with this, this call can be made
    before cleaning the build directory to invoke a `cargo clean` call for the
    specific package. Ideally, this will remove just the package-specific
    content from within this common target folder.

    Args:
        opts: build options
        pkg: the package
    """

    if pkg.build_subdir:
        build_dir = pkg.build_subdir
    else:
        build_dir = pkg.build_dir

    cmf = Path(build_dir) / CARGO_MANIFEST

    # only attempt to clean if we have a manifest file
    if not cmf.exists():
        return

    cargo_args: list[TextOrPath] = [
        'clean',
        # provide an explicit cargo path (to prevent cargo from searching)
        '--manifest-path', cmf,
        # never perform online interaction in build stage
        '--offline',
        # configure target directory to this package's output folder
        '--target-dir',
        os.path.join(opts.build_dir, CARGO_COMMON_TARGET),
        # clean the specific package
        '--package',
        pkg.cargo_name,
    ]

    # controlled dependencies... but be flexible for local projects
    if pkg.vcs_type != VcsType.LOCAL:
        cargo_args.append('--locked')

    # If the package does not define a specific profile to run, assume a
    # default "release" build.
    if not pkg.build_opts or '--profile' not in pkg.build_opts:
        cargo_args.append('--release')

    # invoke a package-specific clean
    with wd(build_dir):
        if not CARGO.execute(cargo_args):
            warn('failed to clean cargo contents: {}', pkg.name)


def cargo_register_pkg_paths(
    pkgs: Sequence[RelengPackage],
) -> None:
    """
    populate patch configuration arguments for cargo packages

    For Cargo packages used in releng-tool, dependencies are typical vendored
    from crates.io. However, users may have specific dependencies they want
    to manage/use in a releng-tool project itself. A project can define
    Cargo library definitions and have them build as normal, however, we
    need a means to inform Cargo where to find these Cargo library
    definitions, instead of looking online. This can be achieved by
    generating patch configurations for these packages. This call will scan
    for dependencies of a Cargo package and check if the dependency is
    managed by the releng-tool project. If so, patch arguments will be
    generated and used when processing the Cargo package.

    Args:
        pkgs: cargo-specific packages to scan/populate patch arguments
    """

    # compile a list of potential path overrides to forward
    cargo_pkgs: list[RelengPackage] = []
    cargo_patches: dict[str, str] = {}

    for pkg in pkgs:
        cmf = Path(pkg.build_tree) / CARGO_MANIFEST
        if not cmf.exists():
            debug('could not find cargo manifest for package: {}', pkg.name)
            continue

        cargo_pkgs.append(pkg)

        cpth = pkg.build_tree.replace(os.sep, posixpath.sep)
        cargo_patches[pkg.cargo_name] = \
            f'patch.crates-io."{pkg.cargo_name}".path="{cpth}"'

    # extract all known dependencies from each cargo package
    cargo_deps: dict[str, list[str]] = {}

    for pkg in cargo_pkgs:
        cmf = Path(pkg.build_tree) / CARGO_MANIFEST
        with cmf.open('rb') as f:
            data = tomllib.load(f)

        dependencies = data.get('dependencies', {})
        if dependencies:
            for dependency in dependencies:
                cargo_deps.setdefault(pkg.cargo_name, []).append(dependency)

            if pkg.cargo_name in cargo_deps:
                debug('detected cargo dependencies ({}): {}', pkg.name,
                    ', '.join(cargo_deps[pkg.cargo_name]))

    # build dependency chains for each individual cargo package; we will
    # need to provide each their own patch argument set for every package
    # they depend on (explicitly and through their own dependencies)
    for pkg in cargo_pkgs:
        scan = cargo_deps.get(pkg.cargo_name, [])[:]
        seen = set(scan)

        while scan:
            dependency = scan.pop()

            for subdep in cargo_deps.get(dependency, []):
                if subdep not in seen:
                    scan.append(subdep)

            patch_arg = cargo_patches.get(dependency)
            if patch_arg:
                verbose('prepared cargo patch ({}): {}', pkg.name, dependency)
                pkg.cargo_depargs.append('--config')
                pkg.cargo_depargs.append(patch_arg)
