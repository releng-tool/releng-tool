# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from pathlib import Path
from releng_tool.apimode import API_STATE
from releng_tool.defs import PackageInstallType
from releng_tool.defs import VcsType
from releng_tool.tool.git import GIT
from releng_tool.tool.hg import HG


class RelengPackage:
    """
    a releng package

    A package tracks the name, options and dependencies of the package.

    Args:
        name: the name of the package
        version: the version of the package

    Attributes:
        asc_file: file containing ascii-armored data to validate this package
        build_dir: directory for a package's buildable content
        build_output_dir: build output directory for the package process
        build_subdir: override for a package's buildable content (if applicable)
        build_tree: the build tree directory for a package
        cache_dir: cache directory for the package (if applicable)
        cache_file: cache file for the package (if applicable)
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
        install_type: install container for the package (target, staged, etc.)
        is_internal: whether or not this package is an project internal package
        license: license(s) of the package
        license_files: list of files in sources holding license information
        local_srcs: whether this package is acquired locally
        max_jobs: maximum job count for this specific package
        name: name of the package
        network_isolation: enforce network isolation on non-fetch stages
        no_extraction: whether or not this package will extract
        no_mirror: whether this package should never use a mirror configuration
        nv: name-version value of the package
        only_devmode: whether package only applies in development mode
        patch_subdir: override for a package's patch base (if applicable)
        preextract: whether this package will extract before any build phase
        prefix: system root prefix override (if applicable)
        revision: revision to use to fetch from vcs (if applicable)
        revision_forced: flag that the revision was forced
        site: site to acquire package assets
        strip_count: archive extraction strip count (if applicable)
        type: package type (script-based, cmake, etc.)
        vcs_type: vcs type of the package (git, file, etc.)
        version: package version
        vsdevcmd: vsdevcmd configuration
        vsdevcmd_products: vsdevcmd products configuration
        (package type - common)
        build_defs: package-type build definitions
        build_env: package-type build environment overrides
        build_opts: package-type build option overrides
        conf_defs: package-type configuration definitions
        conf_env: package-type configuration environment overrides
        conf_opts: package-type configuration option overrides
        install_defs: package-type installation definitions
        install_env: package-type installation environment overrides
        install_opts: package-type installation option overrides
        (package type - autotools)
        autotools_autoreconf: flag to invoke autoreconf
        (package type - cargo)
        cargo_depargs: generated patch arguments for detected dependencies
        cargo_name: name of the cargo package
        cargo_noinstall: flag to disable the install stage for a cargo project
        cargo_target: cargo target to use
        (package type - cmake)
        cmake_build_type: cmake build type to use
        cmake_noinstall: flag to disable the install stage for a cmake project
        (package type - make)
        make_configure: executable to invoke for configuration state
        make_noinstall: flag to disable the install stage for a make project
        (package type - meson)
        meson_build_type: meson build type to use
        meson_noinstall: flag to disable the install stage for a meson project
        (other - python)
        python_dist_path: output folder for dist
        python_installer_interpreter: interpreter to use for installation
        python_installer_launcher_kind: launcher kind to use for installation
        python_installer_scheme: scheme to use for installation
        python_interpreter: python interpreter to invoke stages with
        python_setup_type: setup type to build/install with
        (package type - scons)
        scons_noinstall: flag to disable the install stage for a scons project
        (package type - waf)
        waf_noinstall: flag to disable the install stage for a waf project
        (package type - xmake)
        xmake_build_type: xmake build type to use
        xmake_noinstall: flag to disable the install stage for a xmake project
    """
    def __init__(self, name, version):
        self.name = name
        self.version = version
        if version:
            self.nv = f'{name}-{version}'
        else:
            self.nv = self.name
        # (commons)
        self.asc_file: Path | None = None
        self.build_dir = None
        self.build_output_dir = None
        self.build_subdir = None
        self.build_tree = None
        self.cache_dir = None
        self.cache_file = None
        self.def_dir = None
        self.def_file = None
        self.deps = []
        self.devmode = None
        self.devmode_ignore_cache = None
        self.devmode_patches = None
        self.devmode_skip_ic = None
        self.exclude_sbom = False
        self.ext_modifiers = None
        self.extract_type = None
        self.fetch_opts = None
        self.fixed_jobs = None
        self.hash_file = None
        self.hash_relaxed = None
        self.host_provides = None
        self.ignore_patches = None
        self.install_type = None
        self.is_internal = None
        self.license = None
        self.license_files = None
        self.local_srcs = False
        self.max_jobs = None
        self.network_isolation = False
        self.no_extraction = False
        self.no_mirror = False
        self.only_devmode = False
        self.patch_subdir = None
        self.preextract = None
        self.prefix = None
        self.revision = None
        self.revision_forced = False
        self.site = None
        self.strip_count = None
        self.type = None
        self.vcs_type = None
        self.vsdevcmd = None
        self.vsdevcmd_products = None
        # (package type - common)
        self.build_defs = None
        self.build_env = None
        self.build_env_pkg = None
        self.build_opts = None
        self.conf_defs = None
        self.conf_env = None
        self.conf_env_pkg = None
        self.conf_opts = None
        self.install_defs = None
        self.install_env = None
        self.install_env_pkg = None
        self.install_opts = None
        # (package type - autotools)
        self.autotools_autoreconf = None
        # (package type - cargo)
        self.cargo_depargs = []
        self.cargo_name = None
        self.cargo_noinstall = None
        self.cargo_target = None
        # (package type - cmake)
        self.cmake_build_type = None
        self.cmake_noinstall = None
        # (package type - make)
        self.make_configure = None
        self.make_noinstall = None
        # (package type - meson)
        self.meson_build_type = None
        self.meson_noinstall = None
        # (other - git)
        self.git_config = None
        self.git_depth = None
        self.git_object_format = None
        self.git_refspecs = None
        self.git_submodules = None
        self.git_verify_revision = None
        # (other - python)
        self.python_dist_path = None
        self.python_installer_interpreter = None
        self.python_installer_launcher_kind = None
        self.python_installer_scheme = None
        self.python_interpreter = None
        self.python_setup_type = None
        # (package type - scons)
        self.scons_noinstall = None
        # (package type - waf)
        self.waf_noinstall = None
        # (package type - xmake)
        self.xmake_build_type = None
        self.xmake_noinstall = None

    def __str__(self) -> str:
        return self.name

    def populate_api(self, base=None):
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
    def resolved_revision(self) -> str | None:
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
