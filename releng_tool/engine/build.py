# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from __future__ import annotations
from releng_tool.api import RelengBuildOptions
from releng_tool.defs import PackageInstallType
from releng_tool.defs import PackageType
from releng_tool.packages.package import RelengPackage
from releng_tool.engine.autotools.build import build as build_autotools
from releng_tool.engine.cargo.build import build as build_cargo
from releng_tool.engine.cmake.build import build as build_cmake
from releng_tool.engine.make.build import build as build_make
from releng_tool.engine.meson.build import build as build_meson
from releng_tool.engine.python.build import build as build_python
from releng_tool.engine.scons.build import build as build_scons
from releng_tool.engine.script.build import build as build_script
from releng_tool.engine.waf.build import build as build_waf
from releng_tool.engine.xmake.build import build as build_xmake
from releng_tool.packages import clamp_jobs
from releng_tool.util import nullish_coalescing as NC
from releng_tool.util.api import replicate_package_attribs
from releng_tool.util.io_wd import wd
from releng_tool.util.log import err
from releng_tool.util.log import note
from releng_tool.util.path import P
from typing import Any
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from releng_tool.engine import RelengEngine


def stage(
    engine: RelengEngine,
    pkg: RelengPackage,
    script_env: dict[str, Any],
) -> bool:
    """
    handles the build stage for a package

    With a provided engine and package instance, the build stage will be
    processed.

    Args:
        engine: the engine
        pkg: the package being built
        script_env: script environment information

    Returns:
        ``True`` if the build stage is completed; ``False`` otherwise
    """

    note('building {}...', pkg.name)

    if pkg.build_subdir:
        build_dir = pkg.build_subdir
    else:
        build_dir = pkg.build_dir

    pkg_install_type = NC(pkg.install_type, PackageInstallType.TARGET)

    build_opts = RelengBuildOptions()
    replicate_package_attribs(build_opts, pkg)
    build_opts.build_base_dir = P(engine.opts.build_dir)
    build_opts.build_defs = pkg.build_defs
    build_opts.build_dir = P(build_dir)
    build_opts.build_env = pkg.build_env
    build_opts.build_opts = pkg.build_opts
    build_opts.build_output_dir = P(pkg.build_output_dir)
    build_opts.def_dir = P(pkg.def_dir)
    build_opts.env = script_env
    build_opts.ext = pkg.ext_modifiers
    build_opts.host_dir = P(engine.opts.host_dir)
    build_opts.install_type = pkg_install_type
    build_opts.name = pkg.name
    build_opts.prefix = NC(pkg.prefix, engine.opts.sysroot_prefix)
    build_opts.staging_dir = P(engine.opts.staging_dir)
    build_opts.symbols_dir = P(engine.opts.symbols_dir)
    build_opts.target_dir = P(engine.opts.target_dir)
    build_opts.version = pkg.version
    build_opts._quirks = engine.opts.quirks  # type: ignore[attr-defined]

    # if package has a job-override value, use it over any global option
    total_jobs = clamp_jobs(pkg, engine.opts.jobs)
    if total_jobs:
        build_opts.jobs = total_jobs
        build_opts.jobsconf = total_jobs
    else:
        build_opts.jobs = engine.opts.jobs
        build_opts.jobsconf = engine.opts.jobsconf

    builder = None
    if pkg.type in engine.registry.package_types:
        def _(
            opts: RelengBuildOptions,
        ) -> bool:
            return engine.registry.package_types[pkg.type].build(pkg.type, opts)
        builder = _
    elif pkg.type == PackageType.AUTOTOOLS:
        builder = build_autotools
    elif pkg.type == PackageType.CARGO:
        builder = build_cargo
    elif pkg.type == PackageType.CMAKE:
        builder = build_cmake
    elif pkg.type == PackageType.MAKE:
        builder = build_make
    elif pkg.type == PackageType.MESON:
        builder = build_meson
    elif pkg.type == PackageType.PYTHON:
        builder = build_python
    elif pkg.type == PackageType.SCONS:
        builder = build_scons
    elif pkg.type == PackageType.SCRIPT:
        builder = build_script
    elif pkg.type == PackageType.WAF:
        builder = build_waf
    elif pkg.type == PackageType.XMAKE:
        builder = build_xmake

    if builder is None:
        err('build type is not implemented: {}', pkg.type)
        return False

    with wd(build_dir):
        built = builder(build_opts)
        if not built:
            return False

    return True
