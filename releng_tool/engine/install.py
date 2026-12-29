# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from __future__ import annotations
from releng_tool.api import RelengInstallOptions
from releng_tool.defs import PackageInstallType
from releng_tool.defs import PackageType
from releng_tool.engine.autotools.install import install as install_autotools
from releng_tool.engine.cargo.install import install as install_cargo
from releng_tool.engine.cmake.install import install as install_cmake
from releng_tool.engine.make.install import install as install_make
from releng_tool.engine.meson.install import install as install_meson
from releng_tool.engine.python.install import install as install_python
from releng_tool.engine.scons.install import install as install_scons
from releng_tool.engine.script.install import install as install_script
from releng_tool.engine.waf.install import install as install_waf
from releng_tool.engine.xmake.install import install as install_xmake
from releng_tool.packages.package import RelengPackage
from releng_tool.util import nullish_coalescing as NC
from releng_tool.util.api import replicate_package_attribs
from releng_tool.util.io_wd import wd
from releng_tool.util.log import err
from releng_tool.util.log import note
from releng_tool.util.log import verbose
from releng_tool.util.path import P
from typing import Any
from typing import TYPE_CHECKING
import importlib
import sys

if TYPE_CHECKING:
    from releng_tool.engine import RelengEngine


def stage(
    engine: RelengEngine,
    pkg: RelengPackage,
    script_env: dict[str, Any],
) -> bool:
    """
    handles the installation stage for a package

    With a provided engine and package instance, the installation stage will be
    processed.

    Args:
        engine: the engine
        pkg: the package being built
        script_env: script environment information

    Returns:
        ``True`` if the installation stage is completed; ``False`` otherwise
    """

    # check if a package is not using the installation stage
    skip_install = False

    if pkg.type == PackageType.CARGO:
        skip_install = pkg.cargo_noinstall
    elif pkg.type == PackageType.CMAKE:
        skip_install = pkg.cmake_noinstall
    elif pkg.type == PackageType.MAKE:
        skip_install = pkg.make_noinstall
    elif pkg.type == PackageType.MESON:
        skip_install = pkg.meson_noinstall
    elif pkg.type == PackageType.SCONS:
        skip_install = pkg.scons_noinstall
    elif pkg.type == PackageType.WAF:
        skip_install = pkg.waf_noinstall
    elif pkg.type == PackageType.XMAKE:
        skip_install = pkg.xmake_noinstall

    if skip_install:
        verbose('skipping installation stage for {}', pkg.name)
        return True

    note('installing {}...', pkg.name)

    if pkg.build_subdir:
        build_dir = pkg.build_subdir
    else:
        build_dir = pkg.build_dir

    pkg_install_type = NC(pkg.install_type, PackageInstallType.TARGET)

    if pkg_install_type == PackageInstallType.HOST:
        dest_dirs = [
            P(engine.opts.host_dir),
        ]
    elif pkg_install_type == PackageInstallType.IMAGES:
        dest_dirs = [
            P(engine.opts.images_dir),
        ]
    elif pkg_install_type == PackageInstallType.STAGING:
        dest_dirs = [
            P(engine.opts.staging_dir),
        ]
    elif pkg_install_type == PackageInstallType.STAGING_AND_TARGET:
        dest_dirs = [
            P(engine.opts.staging_dir),
            P(engine.opts.target_dir),
        ]
    else:
        # default to target directory
        dest_dirs = [
            P(engine.opts.target_dir),
        ]

    install_opts = RelengInstallOptions()
    replicate_package_attribs(install_opts, pkg)
    install_opts.build_base_dir = P(engine.opts.build_dir)
    install_opts.build_dir = P(build_dir)
    install_opts.build_output_dir = P(pkg.build_output_dir)
    install_opts.cache_file = P(pkg.cache_file)
    install_opts.def_dir = P(pkg.def_dir)
    install_opts.dest_dirs = dest_dirs
    install_opts.env = script_env
    install_opts.ext = pkg.ext_modifiers
    install_opts.host_dir = P(engine.opts.host_dir)
    install_opts.images_dir = P(engine.opts.images_dir)
    install_opts.install_defs = pkg.install_defs
    install_opts.install_env = pkg.install_env
    install_opts.install_opts = pkg.install_opts
    install_opts.install_type = pkg_install_type
    install_opts.name = pkg.name
    install_opts.prefix = NC(pkg.prefix, engine.opts.sysroot_prefix)
    install_opts.staging_dir = P(engine.opts.staging_dir)
    install_opts.symbols_dir = P(engine.opts.symbols_dir)
    install_opts.target_dir = P(engine.opts.target_dir)
    install_opts.version = pkg.version
    install_opts._quirks = engine.opts.quirks  # type: ignore[attr-defined]

    installer = None
    if pkg.type in engine.registry.package_types:
        def _(
            opts: RelengInstallOptions,
        ) -> bool:
            return engine.registry.package_types[pkg.type].install(
                pkg.type, opts)
        installer = _
    elif pkg.type == PackageType.AUTOTOOLS:
        installer = install_autotools
    elif pkg.type == PackageType.CARGO:
        installer = install_cargo
    elif pkg.type == PackageType.CMAKE:
        installer = install_cmake
    elif pkg.type == PackageType.MAKE:
        installer = install_make
    elif pkg.type == PackageType.MESON:
        installer = install_meson
    elif pkg.type == PackageType.PYTHON:
        installer = install_python
    elif pkg.type == PackageType.SCONS:
        installer = install_scons
    elif pkg.type == PackageType.SCRIPT:
        installer = install_script
    elif pkg.type == PackageType.WAF:
        installer = install_waf
    elif pkg.type == PackageType.XMAKE:
        installer = install_xmake

    if installer is None:
        err('installer type is not implemented: {}', pkg.type)
        return False

    with wd(build_dir):
        installed = installer(install_opts)
        if not installed:
            return False

    # if this is a host package, force clear any cached python state to ensure
    # it can re-evaluate any newly added modules (if applicable)
    if pkg_install_type == PackageInstallType.HOST:
        cache = sys.path_importer_cache

        # clear any specific "FileFinder" instances from anything inside
        # the host directory
        for path in list(cache):
            if cache[path] is None or path.startswith(engine.opts.host_dir):
                cache.pop(path, None)

        # we also perform a generic cache invalidation, to prevent any other
        # cache instances that hold a reference to anything in our host
        # directory
        importlib.invalidate_caches()

    return True
