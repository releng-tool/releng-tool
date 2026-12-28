# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from dataclasses import dataclass
from pathlib import Path
from releng_tool.apimode import API_STATE
from releng_tool.apimode import ApiSubState
from releng_tool.defs import PackageInstallType
from releng_tool.defs import PackageType
from releng_tool.defs import PythonSetupType
from releng_tool.defs import VcsType
from releng_tool.tool.git import GIT
from releng_tool.tool.hg import HG
from typing import Any
from typing import Self


@dataclass(eq=False)
class RelengPackage:
    """
    a releng package

    A package tracks the name, options and dependencies of the package.

    Attributes:
        asc_file: file containing ascii-armored data to validate this package
        autotools_autoreconf: flag to invoke autoreconf
        build_defs: package-type build definitions
        build_dir: directory for a package's buildable content
        build_env: package-type build environment overrides
        build_opts: package-type build option overrides
        build_output_dir: build output directory for the package process
        build_subdir: override for a package's buildable content (if applicable)
        build_tree: the build tree directory for a package
        cache_dir: cache directory for the package (if applicable)
        cache_file: cache file for the package (if applicable)
        cargo_depargs: generated patch arguments for detected dependencies
        cargo_name: name of the cargo package
        cargo_noinstall: flag to disable the install stage for a cargo project
        cargo_target: cargo target to use
        cmake_build_type: cmake build type to use
        cmake_noinstall: flag to disable the install stage for a cmake project
        conf_defs: package-type configuration definitions
        conf_env: package-type configuration environment overrides
        conf_opts: package-type configuration option overrides
        def_dir: directory for the package definition
        def_file: package definition script (if applicable)
        deps: list of dependencies for this package
        devmode: whether the package has a devmode revision
        devmode_ignore_cache: whether or not cache files should be ignored
        devmode_patches: patch application in devmode
        devmode_skip_ic: whether to skip integrity checks in devmode
        exclude_sbom: whether to exclude in an sbom
        ext_modifiers: extension-defined modifiers (dict)
        extract_type: extraction type override (for extensions, if applicable)
        fetch_opts: fetch options (if applicable)
        fixed_jobs: fixed job count for this specific package
        git_config: git config options to apply (if applicable)
        git_depth: git fetch depth (if applicable)
        git_object_format: git object format to use (if configured)
        git_refspecs: additional git refspecs to fetch (if applicable)
        git_submodules: fetch any git submodules (if applicable)
        git_verify_revision: verify signed git revisions
        hash_file: file containing hashes to validate this package
        hash_relaxed: whether hash checks can be relaxed
        host_provides: host tools the package will provide
        ignore_patches: whether to ignore patches
        install_defs: package-type installation definitions
        install_env: package-type installation environment overrides
        install_opts: package-type installation option overrides
        install_type: install container for the package (target, staged, etc.)
        is_internal: whether or not this package is an project internal package
        license: license(s) of the package
        license_files: list of files in sources holding license information
        local_srcs: whether this package is acquired locally
        make_configure: executable to invoke for configuration state
        make_noinstall: flag to disable the install stage for a make project
        max_jobs: maximum job count for this specific package
        meson_build_type: meson build type to use
        meson_noinstall: flag to disable the install stage for a meson project
        name: name of the package
        network_isolation: enforce network isolation on non-fetch stages
        no_extraction: whether or not this package will extract
        no_mirror: whether this package should never use a mirror configuration
        nv: name-version value of the package
        only_devmode: whether package only applies in development mode
        patch_subdir: override for a package's patch base (if applicable)
        preextract: whether this package will extract before any build phase
        prefix: system root prefix override (if applicable)
        python_dist_path: output folder for dist
        python_installer_interpreter: interpreter to use for installation
        python_installer_launcher_kind: launcher kind to use for installation
        python_installer_scheme: scheme to use for installation
        python_interpreter: python interpreter to invoke stages with
        python_setup_type: setup type to build/install with
        revision: revision to use to fetch from vcs (if applicable)
        revision_forced: flag that the revision was forced
        scons_noinstall: flag to disable the install stage for a scons project
        site: site to acquire package assets
        strip_count: archive extraction strip count (if applicable)
        type: package type (script-based, cmake, etc.)
        vcs_type: vcs type of the package (git, file, etc.)
        version: package version
        vsdevcmd: vsdevcmd configuration
        vsdevcmd_products: vsdevcmd products configuration
        waf_noinstall: flag to disable the install stage for a waf project
        xmake_build_type: xmake build type to use
        xmake_noinstall: flag to disable the install stage for a xmake project
    """

    asc_file: Path
    autotools_autoreconf: bool | None
    build_defs: dict[str, str] | None
    build_dir: str
    build_env: dict[str, str] | None
    build_env_pkg: dict[str, str] | None
    build_opts: dict[str, str] | list[str] | None
    build_output_dir: str
    build_subdir: str | None
    build_tree: str
    cache_dir: str
    cache_file: str
    cargo_depargs: list[str]
    cargo_name: str
    cargo_noinstall: bool | None
    cargo_target: str | None
    cmake_build_type: str
    cmake_noinstall: bool | None
    conf_defs: dict[str, str] | None
    conf_env: dict[str, str] | None
    conf_env_pkg: dict[str, str] | None
    conf_opts: dict[str, str] | list[str] | None
    def_dir: str
    def_file: Path
    deps: list[Self]
    devmode: bool
    devmode_ignore_cache: bool | None
    devmode_patches: Any
    devmode_skip_ic: bool | None
    exclude_sbom: bool | None
    ext_modifiers: dict[str, Any] | None
    extract_type: str | None
    fetch_opts: Any
    fixed_jobs: int | None
    git_config: dict[str, str] | None
    git_depth: int | None
    git_object_format: str | None
    git_refspecs: list[str] | None
    git_submodules: bool | None
    git_verify_revision: bool | None
    hash_file: Path
    hash_relaxed: bool
    host_provides: set[str] | None
    ignore_patches: Any
    install_defs: dict[str, str] | None
    install_env: dict[str, str] | None
    install_env_pkg: dict[str, str] | None
    install_opts: dict[str, str] | list[str] | None
    install_type: PackageInstallType | None
    is_internal: bool
    license: str | list[str] | None
    license_files: str | list[str] | None
    local_srcs: bool
    make_configure: str | None
    make_noinstall: bool | None
    max_jobs: int | None
    meson_build_type: str
    meson_noinstall: bool | None
    name: str
    network_isolation: bool | None
    no_extraction: bool | None
    no_mirror: bool | None
    nv: str
    only_devmode: bool | None
    patch_subdir: str | None
    preextract: bool | None
    prefix: str | None
    python_dist_path: str | None
    python_installer_interpreter: str | None
    python_installer_launcher_kind: str | None
    python_installer_scheme: dict[str, str] | str | None
    python_interpreter: str | None
    python_setup_type: PythonSetupType | None
    revision: Any
    revision_forced: bool
    scons_noinstall: bool | None
    site: str | None
    strip_count: int | None
    type: PackageType
    vcs_type: VcsType
    version: str | None
    vsdevcmd: bool | str | None
    vsdevcmd_products: str | None
    waf_noinstall: bool | None
    xmake_build_type: str | None
    xmake_noinstall: bool | None

    def __str__(
        self,
    ) -> str:
        """
        return a string representation of this class

        Returns:
            string representation of this class
        """
        return self.name

    def populate_api(
        self,
        base: ApiSubState | None = None,
    ) -> None:
        """
        populate the global api state with this package's details

        Args:
            base (optional): base api tag to store package information in
        """

        if base is not None:
            api_data = base
        else:
            api_data = API_STATE['packages'][self.name].fetch()

        api_data['build-dir'] = self.build_dir and \
            Path(self.build_dir).as_posix()
        api_data['build-output-dir'] = self.build_output_dir \
            and Path(self.build_output_dir).as_posix()
        api_data['def-dir'] = self.def_dir and Path(self.def_dir).as_posix()
        api_data['def-file'] = self.def_file and self.def_file.as_posix()
        api_data['durations'].fetch()
        api_data['install-type'] = self.install_type \
            or PackageInstallType.TARGET
        api_data['internal'] = self.is_internal
        api_data['license'] = self.license
        api_data['license-files'] = self.license_files
        api_data['revision'] = self.revision
        api_data['site'] = self.site
        api_data['stages'] = []
        api_data['type'] = self.type
        api_data['vcs-type'] = self.vcs_type
        api_data['version'] = self.version

    @property
    def resolved_revision(
        self,
    ) -> str | None:
        """
        attempt to acquire the resolved revision of a package

        A package will define a version/revision value. This value may be a
        label that points to a package's VCS type final revision (e.g. a Git
        tag/branch to a commit hash).

        Take into consideration the stage when resolving revisions. Calling
        this request when package objects are first setup but have not applied
        updated revisions through a fetch stage may result in stale revisions
        on already cached environments.

        Returns:
            the resolved revision or ``None` if not available/applicable at
            this point in time
        """

        # do not attempt to resolve if we have not even configured a vcs type
        if not self.vcs_type:
            return None

        # do not attempt to resolve if we have no reference revision to use
        if not self.revision:
            return None

        # never a resolved revision without a cache directory to process
        if not self.cache_dir:
            return None

        match self.vcs_type:
            case VcsType.GIT:
                rv, detected_revision = GIT.execute_rv(
                    f'--git-dir={self.cache_dir}',
                    'rev-parse',
                    f'{self.revision}^{{commit}}',
                )
                if rv == 0:
                    return detected_revision

            case VcsType.HG:
                rv, detected_revision = HG.execute_rv(
                    '--repository',
                    self.cache_dir,
                    'log',
                    '--rev',
                    self.revision,
                    '--template',
                    '{node}',
                )
                if rv == 0:
                    return detected_revision

        return None
