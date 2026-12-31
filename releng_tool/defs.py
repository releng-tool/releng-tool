# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from releng_tool.util.strccenum import StrCcEnum


class ConfKey(StrCcEnum):
    """
    configuration file keys

    Defines a series of attributes which define every support project
    configuration key supported by this tool. Project configuration keys
    are in a lowercase format.

    Attributes:
        CACHE_EXT_TRANSFORM: cache extension transform
        DEFINTERN: packages are internal (implicitly)
        DEF_CARGO_RUST_TOOLCHAIN: default rust toolchain for cargo packages
        DEF_CARGO_TARGET: configure a default target for cargo packages
        DEF_CMAKE_BUILD_TYPE: configure a default build type for cmake packages
        DEF_DEV_IGNORE_CACHE: development mode no-cache default state
        DEF_MESON_BUILD_TYPE: configure a default build type for meson packages
        DEF_XMAKE_BUILD_TYPE: configure a default build type for xmake packages
        ENVIRONMENT: project environment options to apply
        EXTENSIONS: project releng-extension list
        EXTEN_PKGS: project external packages list
        EXTRA_LEXCEPTS: project-permitted spdx exceptions
        EXTRA_LICENSES: project-permitted spdx licenses
        LICENSE_HEADER: license header information
        LINT_MAX_VERSION: lint maximum version
        NETWORK_ISOLATION: enforce network isolation on all packages
        OVERRIDE_TOOLS: extract-tool overriding
        PKGS: project's package (name) list
        PREREQUISITES: project's host-tool prerequisites
        QUIRKS: configure quirks to apply
        REVISIONS: configure package-specific revisions
        SBOM_FORMAT: project's default sbom format to generate
        SYSROOT_PREFIX: project's default sys-root prefix
        URL_MIRROR: mirror base site for url fetches
        URLOPEN_CONTEXT: context to use for urlopen
    """
    CACHE_EXT_TRANSFORM = 'cache_ext'
    DEFINTERN = 'default_internal'
    DEF_CARGO_RUST_TOOLCHAIN = 'default_cargo_rust_toolchain'
    DEF_CARGO_TARGET = 'default_cargo_target'
    DEF_CMAKE_BUILD_TYPE = 'default_cmake_build_type'
    DEF_DEV_IGNORE_CACHE = 'default_devmode_ignore_cache'
    DEF_MESON_BUILD_TYPE = 'default_meson_build_type'
    DEF_XMAKE_BUILD_TYPE = 'default_xmake_build_type'
    ENVIRONMENT = 'environment'
    EXTENSIONS = 'extensions'
    EXTEN_PKGS = 'external_packages'
    EXTRA_LEXCEPTS = 'extra_license_exceptions'
    EXTRA_LICENSES = 'extra_licenses'
    LICENSE_HEADER = 'license_header'
    LINT_MAX_VERSION = 'lint_max_version'
    NETWORK_ISOLATION = 'network_isolation'
    OVERRIDE_TOOLS = 'override_extract_tools'
    PKGS = 'packages'
    PREREQUISITES = 'prerequisites'
    QUIRKS = 'quirks'
    REVISIONS = 'revisions'
    SBOM_FORMAT = 'sbom_format'
    SYSROOT_PREFIX = 'sysroot_prefix'
    URL_MIRROR = 'url_mirror'
    URLOPEN_CONTEXT = 'urlopen_context'
    VSDEVCMD = 'vsdevcmd'
    VSDEVCMD_PRODUCTS = 'vsdevcmd_products'


class ListenerEvent(StrCcEnum):
    """
    releng listener event types

    Defines a series of event types that are supported for an extension to
    listen on.

    Attributes:
        CONFIG_LOADED: event after a configuration is processed
        PKG_BOOTSTRAP_FINISHED: event after a packages bootstrap event
        PKG_BOOTSTRAP_STARTED: event before a packages bootstrap event
        PKG_BUILD_FINISHED: event after a packages build event
        PKG_BUILD_STARTED: event before a packages build event
        PKG_CONFIGURE_FINISHED: event after a packages configure event
        PKG_CONFIGURE_STARTED: event before a packages configure event
        PKG_INSTALL_FINISHED: event after a packages install event
        PKG_INSTALL_STARTED: event before a packages install event
        PKG_POSTPROCESS_FINISHED: event after a packages post-processing event
        PKG_POSTPROCESS_STARTED: event before a packages post-processing event
        POST_BUILD_STARTED: event before a post-build event starts
        POST_BUILD_FINISHED: event after a post-build event ends
    """
    CONFIG_LOADED = 'config-loaded'
    PKG_BOOTSTRAP_FINISHED = 'package-bootstrap-finished'
    PKG_BOOTSTRAP_STARTED = 'package-bootstrap-started'
    PKG_BUILD_FINISHED = 'package-build-finished'
    PKG_BUILD_STARTED = 'package-build-started'
    PKG_CONFIGURE_FINISHED = 'package-configure-finished'
    PKG_CONFIGURE_STARTED = 'package-configure-started'
    PKG_INSTALL_FINISHED = 'package-install-finished'
    PKG_INSTALL_STARTED = 'package-install-started'
    PKG_POSTPROCESS_FINISHED = 'package-postprocess-finished'
    PKG_POSTPROCESS_STARTED = 'package-postprocess-started'
    POST_BUILD_STARTED = 'post-build-started'
    POST_BUILD_FINISHED = 'post-build-finished'


class Rpk(StrCcEnum):
    """
    releng package keys (postfixes)

    Defines a series of attributes which define every support package
    configuration key supported by this tool. Package configuration keys
    are in an uppercase format.

    Attributes:
        BUILD_SUBDIR: sub-directory in fetched to find root src
        DEPS: list of package dependencies (deprecated; see NEEDS)
        DEVMODE_IGNORE_CACHE: whether or not ignore cache
        DEVMODE_PATCHES: configure patches for use in development mode
        DEVMODE_REVISION: devmode-rev to acquire from srcs
        DEVMODE_SKIP_INTEGRITY_CHECK: skip checks when in development mode
        EXCLUDE_SBOM: whether to exclude in an sbom
        EXTENSION: filename extension for package (if needed)
        EXTERNAL: whether or not package is considered "external"
        EXTOPT: extension-defined package modifiers (if any)
        EXTRACT_TYPE: extraction type for sources
        FETCH_OPTS: fetch options (if any)
        FIXED_JOBS: fixed job count for the project
        FORCE_REVISION: force a revision value over any other configuration
        GIT_CONFIG: git configurations to set (if any)
        GIT_DEPTH: git fetch depth (if any)
        GIT_OBJECT_FORMAT: git object format to use (if any)
        GIT_REFSPECS: additional git refspecs to fetch (if any)
        GIT_SUBMODULES: fetch any submodules (if any)
        GIT_VERIFY_REVISION: verify signed revisions
        HOST_PROVIDES: host tools the package will provide
        IGNORE_PATCHES: suppress patch use in non-development mode
        INSTALL_TYPE: install container target for the package
        INTERNAL: whether or not package is considered "internal"
        LICENSE: license information for the package
        LICENSE_FILES: source file(s) with license information
        MAX_JOBS: maximum job count for the project
        NEEDS: list of package dependencies
        NETWORK_ISOLATION: enforce network isolation on non-fetch stages
        NO_EXTRACTION: whether or not package extraction is done
        ONLY_DEVMODE: whether package only applies in development mode
        PATCH_SUBDIR: sub-directory in fetched to apply patches
        PREEXTRACT: package should extract before other projects are built
        PREFIX: system root prefix override (if needed)
        REVISION: revision to acquire from sources (if any)
        SITE: site where to fetch package sources
        STRIP_COUNT: strip count for archive extract
        TYPE: type of project the package is
        VCS_TYPE: type of project the package's fetch source is
        VERSION: the version of the package
        VSDEVCMD: configuration for loading vsdevcmd environment variables
        VSDEVCMD_PRODUCTS: vswhere products to search for
        # (package type - common)
        CONF_DEFS: package-type configuration definitions
        CONF_ENV: package-type configuration environment values
        CONF_OPTS: package-type configuration options
        BUILD_DEFS: package-type build definitions
        BUILD_ENV: package-type build environment values
        BUILD_OPTS: package-type build options
        ENV: package-type environment values (all stages)
        INSTALL_DEFS: package-type install definitions
        INSTALL_ENV: package-type install environment values
        INSTALL_OPTS: package-type install options
        # (package type - autotools)
        AUTOTOOLS_AUTORECONF: autotools /w autoreconf
        # (package type - cargo)
        CARGO_NAME: name of the cargo package
        CARGO_NOINSTALL: skip cargo install stage
        CARGO_RUST_TOOLCHAIN: cargo rust toolchain
        CARGO_TARGET: cargo target
        # (package type - cmake)
        CMAKE_BUILD_TYPE: the cmake build type to use
        CMAKE_NOINSTALL: skip cmake install stage
        # (package type - make)
        MAKE_CONFIGURE: executable to invoke for configuration state
        MAKE_NOINSTALL: skip make install stage
        # (package type - meson)
        MESON_BUILD_TYPE: the meson build type to use
        MESON_NOINSTALL: skip meson install stage
        # (package type - python)
        PYTHON_DIST_PATH: output folder for dist
        PYTHON_INSTALLER_INTERPRETER: interpreter to use for installation
        PYTHON_INSTALLER_LAUNCHER_KIND: launcher kind to use for installation
        PYTHON_INSTALLER_SCHEME: scheme to use for installation
        PYTHON_INTERPRETER: python interpreter
        PYTHON_SETUP_TYPE: python setup type to build/install with
        # (package type - scons)
        SCONS_NOINSTALL: skip scons install stage
        # (package type - waf)
        WAF_NOINSTALL: skip waf install stage
        # (package type - xmake)
        XMAKE_BUILD_TYPE: the xmake build type to use
        XMAKE_NOINSTALL: skip xmake install stage
    """
    BUILD_SUBDIR = 'BUILD_SUBDIR'
    DEPS = 'DEPENDENCIES'  # deprecated
    DEVMODE_IGNORE_CACHE = 'DEVMODE_IGNORE_CACHE'
    DEVMODE_PATCHES = 'DEVMODE_PATCHES'
    DEVMODE_REVISION = 'DEVMODE_REVISION'
    DEVMODE_SKIP_INTEGRITY_CHECK = 'DEVMODE_SKIP_INTEGRITY_CHECK'
    EXCLUDE_SBOM = 'EXCLUDE_SBOM'
    EXTENSION = 'EXTENSION'
    EXTERNAL = 'EXTERNAL'
    EXTOPT = 'EXTOPT'
    EXTRACT_TYPE = 'EXTRACT_TYPE'
    FETCH_OPTS = 'FETCH_OPTS'
    FIXED_JOBS = 'FIXED_JOBS'
    FORCE_REVISION = 'FORCE_REVISION'
    GIT_CONFIG = 'GIT_CONFIG'
    GIT_DEPTH = 'GIT_DEPTH'
    GIT_OBJECT_FORMAT = 'GIT_OBJECT_FORMAT'
    GIT_REFSPECS = 'GIT_REFSPECS'
    GIT_SUBMODULES = 'GIT_SUBMODULES'
    GIT_VERIFY_REVISION = 'GIT_VERIFY_REVISION'
    HOST_PROVIDES = 'HOST_PROVIDES'
    IGNORE_PATCHES = 'IGNORE_PATCHES'
    INSTALL_TYPE = 'INSTALL_TYPE'
    INTERNAL = 'INTERNAL'
    LICENSE = 'LICENSE'
    LICENSE_FILES = 'LICENSE_FILES'
    MAX_JOBS = 'MAX_JOBS'
    NEEDS = 'NEEDS'
    NETWORK_ISOLATION = 'NETWORK_ISOLATION'
    NO_EXTRACTION = 'NO_EXTRACTION'
    NO_MIRROR = 'NO_MIRROR'
    ONLY_DEVMODE = 'ONLY_DEVMODE'
    PATCH_SUBDIR = 'PATCH_SUBDIR'
    PREEXTRACT = 'PREEXTRACT'
    PREFIX = 'PREFIX'
    REVISION = 'REVISION'
    SITE = 'SITE'
    STRIP_COUNT = 'STRIP_COUNT'
    TYPE = 'TYPE'
    VCS_TYPE = 'VCS_TYPE'
    VERSION = 'VERSION'
    VSDEVCMD = 'VSDEVCMD'
    VSDEVCMD_PRODUCTS = 'VSDEVCMD_PRODUCTS'
    # (package type - common)
    CONF_DEFS = 'CONF_DEFS'
    CONF_ENV = 'CONF_ENV'
    CONF_OPTS = 'CONF_OPTS'
    BUILD_DEFS = 'BUILD_DEFS'
    BUILD_ENV = 'BUILD_ENV'
    BUILD_OPTS = 'BUILD_OPTS'
    ENV = 'ENV'
    INSTALL_DEFS = 'INSTALL_DEFS'
    INSTALL_ENV = 'INSTALL_ENV'
    INSTALL_OPTS = 'INSTALL_OPTS'
    # (package type - autotools)
    AUTOTOOLS_AUTORECONF = 'AUTOTOOLS_AUTORECONF'
    # (package type - cargo)
    CARGO_NAME = 'CARGO_NAME'
    CARGO_NOINSTALL = 'CARGO_NOINSTALL'
    CARGO_RUST_TOOLCHAIN = 'CARGO_RUST_TOOLCHAIN'
    CARGO_TARGET = 'CARGO_TARGET'
    # (package type - cmake)
    CMAKE_BUILD_TYPE = 'CMAKE_BUILD_TYPE'
    CMAKE_NOINSTALL = 'CMAKE_NOINSTALL'
    # (package type - make)
    MAKE_CONFIGURE = 'MAKE_CONFIGURE'
    MAKE_NOINSTALL = 'MAKE_NOINSTALL'
    # (package type - meson)
    MESON_BUILD_TYPE = 'MESON_BUILD_TYPE'
    MESON_NOINSTALL = 'MESON_NOINSTALL'
    # (package type - python)
    PYTHON_DIST_PATH = 'PYTHON_DIST_PATH'
    PYTHON_INSTALLER_INTERPRETER = 'PYTHON_INSTALLER_INTERPRETER'
    PYTHON_INSTALLER_LAUNCHER_KIND = 'PYTHON_INSTALLER_LAUNCHER_KIND'
    PYTHON_INSTALLER_SCHEME = 'PYTHON_INSTALLER_SCHEME'
    PYTHON_INTERPRETER = 'PYTHON_INTERPRETER'
    PYTHON_SETUP_TYPE = 'PYTHON_SETUP_TYPE'
    # (package type - scons)
    SCONS_NOINSTALL = 'SCONS_NOINSTALL'
    # (package type - waf)
    WAF_NOINSTALL = 'WAF_NOINSTALL'
    # (package type - xmake)
    XMAKE_BUILD_TYPE = 'XMAKE_BUILD_TYPE'
    XMAKE_NOINSTALL = 'XMAKE_NOINSTALL'


class GlobalAction(StrCcEnum):
    """
    specific stage action to perform

    A user can request a (global) action to perform over the default process.
    For example, a user can request to "fetch" and only the fetching stage will
    occur for registered packages.

    Attributes:
        CLEAN: clean the working state
        DISTCLEAN: pristine state clean with cache/dl clear
        EXTRACT: process all packages through extraction stage
        FETCH: process all packages through fetch stage
        FETCH_FULL: process all packages through fetch-post stage
        INIT: initialize example structure
        LICENSES: generate license information for a project
        LINT: lint the project for quality issues
        MRPROPER: pristine state clean (e.g. configurations)
        PATCH: process all packages through patch stage
        PREREQUISITES: perform only prerequisite checks
        PRINTPKGS: print package names of the active configuration state
        PRINTVARS: print known variables applicable for the project
        PUNCH: process all packages with a forced re-configuration
        QUERY: query information about the project
        SBOM: generate sbom files for the project
        STATE: dump configuration state information
    """
    CLEAN = 'clean'
    DISTCLEAN = 'distclean'
    EXTRACT = 'extract'
    FETCH = 'fetch'
    FETCH_FULL = 'fetch_full'
    INIT = 'init'
    LICENSES = 'licenses'
    LINT = 'lint'
    MRPROPER = 'mrproper'
    PATCH = 'patch'
    PREREQUISITES = 'prerequisites'
    PRINTPKGS = 'printpkgs'
    PRINTVARS = 'printvars'
    PUNCH = 'punch'
    QUERY = 'query'
    SBOM = 'sbom'
    STATE = 'state'

    @classmethod
    def takes_input(cls, member: 'GlobalAction | str | None') -> bool:
        return member == cls.QUERY


class PkgAction(StrCcEnum):
    """
    package-specific stage action to perform

    A user can request a package action to perform over the default process.
    When a package-specific action is requested, the process will perform all
    dependencies for the target action's stage before completing the target
    stage. For example, a user can request to perform a package's "extract"
    stage, which will result in ensure the package's fetch stage is complete
    (and possibility other package dependencies) performing (and stopping after)
    the extraction stage.

    Attributes:
        BUILD: process a package till end of the build stage
        CLEAN: process a package till end of the clean stage
        CONFIGURE: process a package till end of the configure stage
        DISTCLEAN: pristine state clean state of the package with cache/dl clear
        EXEC: perform an action in the package's directory
        EXTRACT: process a package till end of the extraction stage
        FETCH: process a package till end of the fetch stage
        FETCH_FULL: process a package till end of the fetch-post stage
        FRESH: prepare a fresh package output (before configuration)
        INSTALL: process a package till end of the install stage
        LICENSE: generate license information for a package
        LINT: lint a package project for quality issues
        PATCH: process a package till end of the patch stage
        PRINTVARS: print known variables applicable for the package
        QUERY: query information about the package
        REBUILD: perform a re-build of a package
        REBUILD_ONLY: perform a re-build of a package and stop
        RECONFIGURE: perform a re-configuration of a package
        RECONFIGURE_ONLY: perform a re-configuration of a package and stop
        REINSTALL: perform a re-install of a package
    """
    BUILD = 'build'
    CLEAN = 'clean'
    CONFIGURE = 'configure'
    DISTCLEAN = 'distclean'
    EXEC = 'exec'
    EXTRACT = 'extract'
    FETCH = 'fetch'
    FETCH_FULL = 'fetch_full'
    FRESH = 'fresh'
    INSTALL = 'install'
    LICENSE = 'license'
    LINT = 'lint'
    PATCH = 'patch'
    PRINTVARS = 'printvars'
    QUERY = 'query'
    REBUILD = 'rebuild'
    REBUILD_ONLY = 'rebuild_only'
    RECONFIGURE = 'reconfigure'
    RECONFIGURE_ONLY = 'reconfigure_only'
    REINSTALL = 'reinstall'

    @classmethod
    def takes_input(cls, member: 'PkgAction | str | None') -> bool:
        return member in {
            cls.EXEC,
            cls.QUERY,
        }


class PackageType(StrCcEnum):
    """
    package types

    Defines supported package types for deciding which method if configuring,
    building and installing is performed.

    Attributes:
        AUTOTOOLS: autotools-based package
        CARGO: cargo-based package
        CMAKE: cmake-based package
        MAKE: make-based package
        MESON: meson-based package
        PYTHON: python-based package
        SCONS: scons-based package
        SCRIPT: releng script-based package
        WAF: waf-based package
        XMAKE: xmake-based package
    """
    AUTOTOOLS = 'autotools'
    CARGO = 'cargo'
    CMAKE = 'cmake'
    MAKE = 'make'
    MESON = 'meson'
    PYTHON = 'python'
    SCONS = 'scons'
    SCRIPT = 'script'
    WAF = 'waf'
    XMAKE = 'xmake'


class PackageInstallType(StrCcEnum):
    """
    package install types

    Defines supported package installation types for deciding which the location
    to push resources during the installation phase.

    Attributes:
        HOST: install to the host container
        IMAGES: install to the images container
        STAGING: install to the staging container
        STAGING_AND_TARGET: install to the staging and target containers
        TARGET: install to the target container
    """
    HOST = 'host'
    IMAGES = 'images'
    STAGING = 'staging'
    STAGING_AND_TARGET = 'staging_and_target'
    TARGET = 'target'


class PythonSetupType(StrCcEnum):
    """
    python setup types

    Defines supported Python setup types for deciding which method build and
    install commands/arguments are utilized.

    Attributes:
        DISTUTILS: distutils build packager
        FLIT: Flit build packager
        HATCH: Hatch build packager
        PDM: PDM build packager
        PEP517: pep517 build packager
        POETRY: Poetry build packager
        SETUPTOOLS: setuptools build packager
    """
    DISTUTILS = 'distutils'
    FLIT = 'flit'
    HATCH = 'hatch'
    PDM = 'pdm'
    PEP517 = 'pep517'
    POETRY = 'poetry'
    SETUPTOOLS = 'setuptools'


class SbomFormatType(StrCcEnum):
    """
    sbom format types

    Defines supported output formats for a generated SBOM file.

    Attributes:
        ALL: all supported format types
        CSV: a CSV file
        HTML: an HTML file
        JSON: a JSON file
        JSON_CYCLONEDX: a CycloneDX-compliant JSON file
        JSON_SPDX: a SPDX-compliant JSON file
        RDF_SPDX: a SPDX-compliant RDF (XML) file
        RDP_SPDX: legacy entry for bad naming of RDF_SPDX
        TEXT: a plain text file
        XML: an XML file
        XML_CYCLONEDX: a CycloneDX-compliant XML file
    """
    ALL = 'all'
    CSV = 'csv'
    HTML = 'html'
    JSON = 'json'
    JSON_CYCLONEDX = 'json-cyclonedx'
    JSON_SPDX = 'json-spdx'
    RDF_SPDX = 'rdf-spdx'
    RDP_SPDX = 'rdp-spdx'
    TEXT = 'text'
    XML = 'xml'
    XML_CYCLONEDX = 'xml-cyclonedx'


class VcsType(StrCcEnum):
    """
    version control system types

    Defines supported version control system types for decided which fetching
    processing is used when acquiring resources.

    Attributes:
        BRZ: breezy
        CVS: concurrent versions system
        GIT: git
        HG: mercurial
        FILE: file
        LOCAL: no version control (local interim-development package)
        LORE: lore
        NONE: no version control (placeholder package)
        P4: perforce
        RSYNC: rsync
        SCP: secure copy
        SVN: subversion
        URL: url (http, https, ftp, etc.)
    """
    BRZ = 'brz'
    CVS = 'cvs'
    GIT = 'git'
    HG = 'hg'
    FILE = 'file'
    LOCAL = 'local'
    LORE = 'lore'
    NONE = 'none'
    PERFORCE = 'perforce'
    RSYNC = 'rsync'
    SCP = 'scp'
    SVN = 'svn'
    URL = 'url'


# key used to track "global" local sources configuration
GBL_LSRCS = '*'

# default CMake build type to use
DEFAULT_CMAKE_BUILD_TYPE = 'RelWithDebInfo'

# default Meson build type to use
DEFAULT_MESON_BUILD_TYPE = 'debugoptimized'

# special value for a "default" entry
DEFAULT_ENTRY = '*'

# list of values to consider as "unset"
UNSET_VALUES = [
    '-',
    'unset',
]

# a void hint
#
# This is used to help indicate a value as not being applicable for scenarios
# where `None` has a special meaning over applicability.
VOID = frozenset()  # type: ignore[var-annotated]
