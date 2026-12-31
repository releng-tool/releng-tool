# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from collections.abc import Sequence
from pathlib import Path
from releng_tool.defs import PackageType
from releng_tool.defs import VcsType
from releng_tool.opts import RelengEngineOptions
from releng_tool.packages.package import RelengPackage
from releng_tool.tool.cargo import CARGO
from releng_tool.util.io_execute import TextOrPath
from releng_tool.util.io_wd import wd
from releng_tool.util.log import verbose
from releng_tool.util.log import warn
import os
import posixpath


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

    cmf = Path(pkg.build_tree) / CARGO_MANIFEST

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
        '--target-dir', Path(opts.build_dir) / CARGO_COMMON_TARGET,
        # clean the specific package
        '--package', pkg.cargo_name,
    ]

    # controlled dependencies... but be flexible for local projects
    if pkg.vcs_type != VcsType.LOCAL:
        cargo_args.append('--locked')

    # If the package does not define a specific profile to run, assume a
    # default "release" build.
    if not pkg.build_opts or '--profile' not in pkg.build_opts:
        cargo_args.append('--release')

    if pkg.cargo_depargs:
        cargo_args.extend(pkg.cargo_depargs)

    # invoke a package-specific clean
    with wd(pkg.build_tree):
        if not CARGO.execute(cargo_args):
            warn('failed to clean cargo contents: {}', pkg.name)


def cargo_register_pkg_deps(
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
    generating patch configurations for these packages. This call will check
    for dependencies of a Cargo package and check if the dependency is
    managed by the releng-tool project. If so, patch arguments will be
    generated and used when processing the Cargo package.

    Args:
        pkgs: packages to check for cargo types to populate patch arguments
    """

    # compile a list of potential path overrides to forward
    cargo_patch_args: dict[str, str] = {}
    cargo_pkg_deps: dict[RelengPackage, set[str]] = {}

    def resolve_deps(
        pkg: RelengPackage,
    ) -> set[str]:
        if pkg in cargo_pkg_deps:
            return cargo_pkg_deps[pkg]

        cargo_pkg_deps[pkg] = set()

        for dep in pkg.deps:
            # ignore non-cargo packages
            if dep.type != PackageType.CARGO:
                continue

            cargo_pkg_deps[pkg].add(dep.name)
            cargo_pkg_deps[pkg].update(resolve_deps(dep))

        return cargo_pkg_deps[pkg]

    for pkg in pkgs:
        # ignore non-cargo packages
        if pkg.type != PackageType.CARGO:
            continue

        # prepare the patch argument to use for this package
        cpth = pkg.build_tree.replace(os.sep, posixpath.sep)
        cargo_patch_args[pkg.name] = \
            f'patch.crates-io."{pkg.cargo_name}".path="{cpth}"'

        # compile a complete dependency tree for each cargo package
        resolve_deps(pkg)

    # stop if no cargo packages to process
    if not cargo_pkg_deps:
        return

    # build dependency chains for each individual cargo package; we will
    # need to provide each their own patch argument set for every package
    # they depend on (explicitly and through their own dependencies)
    for pkg, dep_names in cargo_pkg_deps.items():
        for dep_name in dep_names:
            patch_arg = cargo_patch_args.get(dep_name)
            if patch_arg:
                verbose(f'prepared cargo patch ({pkg.name}): {dep_name}')
                pkg.cargo_depargs.append('--config')
                pkg.cargo_depargs.append(patch_arg)
