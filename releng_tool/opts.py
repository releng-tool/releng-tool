# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from pathlib import Path
from releng_tool.defs import GBL_LSRCS
from releng_tool.defs import GlobalAction
from releng_tool.defs import PkgAction
from releng_tool.defs import UNSET_VALUES
from releng_tool.util.ci_build_id import detect_build_id
from releng_tool.util.log import hint
from releng_tool.util.log import verbose
from releng_tool.util.log import warn
from releng_tool.util.string import normalize
from releng_tool.util.version import str_to_version
import contextlib
import multiprocessing
import os
import re
import sys

# default directory/file paths
DEFAULT_BUILD_DIR = 'build'       # default build container directory
DEFAULT_CACHE_DIR = 'cache'       # default cache container directory
DEFAULT_DL_DIR = 'dl'             # default download container directory
DEFAULT_HOST_DIR = 'host'         # default host container directory
DEFAULT_IMAGES_DIR = 'images'     # default images container directory
DEFAULT_LICENSE_DIR = 'licenses'  # default licenses container directory
DEFAULT_OUTPUT_DIR = 'output'     # default output container directory
DEFAULT_PKG_DIR = 'package'       # default package container directory
DEFAULT_STAGING_DIR = 'staging'   # default staging container directory
DEFAULT_SYMBOLS_DIR = 'symbols'   # default symbols container directory
DEFAULT_TARGET_DIR = 'target'     # default target container directory

# default directory/file paths
RELENG_CONF_NAME = 'releng-tool'     # conf. script filename
FF_PREFIX = '.releng-flag-'          # prefix for all file flags
FF_DEVMODE_NAME = 'devmode'          # suffix for development mode file flag
FF_LOCALSRCS_NAME = 'local-sources'  # suffix for local sources mode file flag

# default sysroot prefix
if sys.platform == 'win32':
    DEFAULT_SYSROOT_PREFIX = ''
else:
    DEFAULT_SYSROOT_PREFIX = os.sep + 'usr'


class RelengEngineOptions:
    """
    engine options

    Configuration options to be passed into an engine instance.

    Args:
        args (optional): handle user-provided configuration options (argparse)
            and apply them to respective attributes
        forward_args (optional): handle arguments provided by the user which can
            be forwarded to the releng-tool project's configuration

    Attributes:
        assets_dir: directory container for cache/download directories
        build_dir: directory container for all builds
        build_id: identifier to use for this execution run
        build_variant: variant value to use for this execution run
        cache_dir: directory container for cache (vcs bare sources)
        cache_ext_transform: transform for cache extension from site path
        conf_point: releng project's configuration
        debug: whether or not debug messages are shown
        debug_extended: whether extended debug mode is enabled
        default_cargo_target: default target for cargo packages
        default_cmake_build_type: default build type for cmake packages
        default_dev_ignore_cache: default flag state for devmode ignore cache
        default_internal_pkgs: whether or not packages are implicitly internal
        default_meson_build_type: default build type for meson packages
        default_pkg_dir: default package directory
        default_xmake_build_type: default build type for xmake packages
        delay_start: whether to delay the start of a run after printing versions
        devmode: whether or not development mode is enabled
        dl_dir: directory container for download (archives)
        environment: environment options to apply
        extern_pkg_dirs: external package directories (if any)
        extract_override: dictionary to override extraction commands
        ff_devmode: the file flag path for development mode detection
        ff_local_srcs: the file flag path for local sources mode detection
        force: whether or not the force flag is set
        forward_args: command line arguments forwarded to configuration script
        gbl_action: the specific global-action to perform (if any)
        host_dir: directory container for host tools
        images_dir: directory container for (final) images
        injected_kv: injected key-value entries for script/env context
        jobs: number of calculated jobs to allow at a given time
        jobsconf: number of jobs to allow at a given time (0: auto)
        license_dir: directory container for license information
        license_header: header content for a generated license file (if any)
        lint_max_version: maximum lint version to check (if any)
        local_srcs: dictionary of local source configurations
        network_isolation: network isolation for packages non-fetch stages
        no_color_out: whether or not colored messages are shown
        only_mirror: require mirror for external packages
        out_dir: directory container for all output data
        pkg_action: the specific package-action to perform (if any)
        prerequisites: list of required host tools (if any)
        profiles: the active profiles for this run
        quirks: advanced configuration quirks for the running instance
        release: flag to hint that release checks are desired for a project
        revisions: dictionary to configure revision values
        root_dir: directory container for all (configuration, output, etc.)
        sbom_format: format(s) to use for sbom generation
        spdx: spdx license database
        staging_dir: directory container for staged content
        symbols_dir: directory container for symbols content
        sysroot_prefix: system root prefix
        target_action: the specific package to work on (if any)
        target_action_input: a target action input (if any)
        target_dir: directory container for target content
        url_mirror: mirror base site for url fetches
        urlopen_context: context to apply for all url open calls
        verbose: whether or not verbose messages are shown
        vsdevcmd: configuration for loading vsdevcmd environment variables
        vsdevcmd_products: vswhere products to search for
    """
    def __init__(self, args=None, forward_args=None):
        self.assets_dir = None
        self.build_dir = None
        self.build_id = None
        self.build_variant = None
        self.cache_dir = None
        self.cache_ext_transform = None
        self.conf_point = None
        self.debug = False
        self.debug_extended = False
        self.default_cargo_target = None
        self.default_cmake_build_type = None
        self.default_dev_ignore_cache = None
        self.default_internal_pkgs = False
        self.default_meson_build_type = None
        self.default_pkg_dir = None
        self.default_xmake_build_type = None
        self.delay_start = None
        self.devmode = None
        self.dl_dir = None
        self.environment = {}
        self.extern_pkg_dirs = []
        self.extract_override = None
        self.ff_devmode = None
        self.ff_local_srcs = None
        self.force = False
        self.forward_args = forward_args
        self.gbl_action = None
        self.host_dir = None
        self.images_dir = None
        self.injected_kv = {}
        self.jobs = 1
        self.jobsconf = 0
        self.license_dir = None
        self.license_header = None
        self.lint_max_version = None
        self.local_srcs = {}
        self.network_isolation = False
        self.no_color_out = False
        self.only_mirror = False
        self.out_dir = None
        self.pkg_action = None
        self.prerequisites = []
        self.profiles = []
        self.quirks = []
        self.release = False
        self.revisions = None
        self.root_dir = None
        self.sbom_format = []
        self.spdx = {}
        self.staging_dir = None
        self.symbols_dir = None
        self.sysroot_prefix = DEFAULT_SYSROOT_PREFIX
        self.target_action = None
        self.target_action_input = None
        self.target_dir = None
        self.url_mirror = None
        self.urlopen_context = None
        self.verbose = False
        self.vsdevcmd = None
        self.vsdevcmd_products = None

        # default have an empty license/exception entries, until SPDX data
        # is loaded into the options
        self.spdx['exceptions'] = {}
        self.spdx['licenses'] = {}

        if args:
            self._handle_arguments(args)
        self._handle_environment_opts()
        self._finalize_options()

    def _handle_arguments(self, args):
        """
        handle argparse-processed arguments to populate engine options

        Accepts the result of an argparse's parsed arguments and updates
        engine options with respective argument options.

        Args:
            args: the arguments
        """
        if args.assets_dir:
            self.assets_dir = os.path.abspath(args.assets_dir)
        if args.cache_dir:
            self.cache_dir = os.path.abspath(args.cache_dir)
        if args.dl_dir:
            self.dl_dir = os.path.abspath(args.dl_dir)
        if args.images_dir:
            self.images_dir = os.path.abspath(args.images_dir)
        if args.out_dir:
            self.out_dir = os.path.abspath(args.out_dir)
        elif args.output_dir:
            self.out_dir = os.path.abspath(args.output_dir)
        if args.root_dir:
            self.root_dir = os.path.abspath(args.root_dir)

        self.build_id = args.build_id
        self.build_variant = args.build_variant
        self.conf_point = args.config
        self.debug = args.debug
        self.debug_extended = args.debug_extended
        self.force = args.force
        self.jobs = self.jobsconf = (args.jobs or 0)
        self.no_color_out = args.nocolorout
        self.only_mirror = args.only_mirror
        self.release = args.release
        self.verbose = args.verbose

        if args.development:
            self.devmode = args.development
        if args.injected_kv:
            self.injected_kv = args.injected_kv
        if args.sbom_format:
            self.sbom_format = args.sbom_format

        # add any new profile entries
        if args.profile:
            for entry in args.profile:
                for subentry in re.split(',|;', entry):
                    profile = normalize(subentry)
                    if profile not in self.profiles:
                        self.profiles.append(profile)

        # add any new quirks
        if args.quirk:
            for entry in args.quirk:
                quirk = entry.strip()
                if quirk not in self.quirks:
                    self.quirks.append(quirk)

        # cycle through the provided local source arguments to configure
        # global and package-specific local sources modes; we use the `:`/`@`
        # character to indicate module-specific paths, which if the trailing
        # portion is empty being an indicate to not fetch the specific
        # package locally; note that `local_src_ref` may be set to `None`,
        # which is a special indication to activate for local sources mode,
        # but we are targeting "default" paths found in the folder/container
        # of the configured root path (the "original" local sources mode)
        if args.local_sources:
            for local_src_ref in args.local_sources:
                module = GBL_LSRCS
                path = local_src_ref

                # if an absolute path is provided, just use it for the path;
                # avoiding the need to check/extract for a module-specific
                # path, as well as preventing path extraction issues on win32
                # with drive prefix values (that use `:`)
                if path and os.path.isabs(path):
                    pass
                elif path and any(sep in path for sep in [':', '@']):
                    module, path = re.split(':|@', path, maxsplit=1)

                    # path provided in a shell environment may not resolve
                    # `~` when prefixed with the leading `<pkg>@` hint;
                    # attempt to expand a user hint after extracting the path
                    path = os.path.expanduser(path)

                # if windows and provided a posix absolute path, most likely
                # running in a posix-supported shell environment; try to
                # convert the path to a windows path
                if path and sys.platform == 'win32' and \
                        re.match(r'^/[a-zA-Z](/|$)', path):
                    path = re.sub(r'^/([a-zA-Z])(/|$)', r'\1:\2', path)

                # acquire the absolute path for the part, to prevent
                # issues associated with the path if the working directory
                # changes (ignoring unset values)
                if path and path not in UNSET_VALUES:
                    path = os.path.abspath(path)

                # remove any package-prefix on a module to allow users to
                # easily use shell completion to populate packages when
                # populating a local-sources argument on the command line
                module = module \
                    .replace(os.sep, '/') \
                    .removeprefix(f'{DEFAULT_PKG_DIR}/') \
                    .removesuffix('/')

                self.local_srcs[module] = path or None

        if args.action:
            action_val = args.action.lower().replace('-', '_')
            if action_val in GlobalAction:
                self.gbl_action = action_val
            else:
                target_action = None

                for subaction_val in PkgAction:
                    if action_val.endswith('_' + subaction_val):
                        self.pkg_action = subaction_val
                        idx = action_val.rindex(subaction_val) - 1
                        target_action = args.action[:idx]
                        break

                if not self.pkg_action:
                    target_action = args.action

                # if a provided action starts with a "package/" prefix
                # (a result of shell completion of users looking for a
                #  specific packaging in the file system), strip the
                # package folder prefix and use the resulting value as
                # the target
                target_action = target_action \
                    .replace(os.sep, '/') \
                    .removeprefix(f'{DEFAULT_PKG_DIR}/') \
                    .removesuffix('/')

                self.target_action = target_action

            # if an action that takes input, populate the input from the
            # detected action input; or, if set, fallback to the forwarded
            # arguments
            if GlobalAction.takes_input(self.gbl_action) or \
                    PkgAction.takes_input(self.pkg_action):
                if args.action_input:
                    self.target_action_input = args.action_input
                elif self.forward_args:
                    self.target_action_input = self.forward_args

    def _handle_environment_opts(self):
        """
        handle environment variables to populate engine options

        Configure various options which support assignment from an
        environment variable.
        """

        if not self.assets_dir:
            self.assets_dir = os.environ.get('RELENG_ASSETS_DIR')
            if self.assets_dir:
                verbose('configured asset directory from environment')
        if not self.build_id:
            raw_build_key, raw_build_id = detect_build_id()
            if raw_build_key and raw_build_id:
                try:
                    bid = int(raw_build_id)
                    if bid >= 0:
                        verbose('configured build identifier from environment')
                        self.build_id = bid
                    else:
                        warn(f'ignoring out-of-range {raw_build_key}: {bid}')
                except ValueError:
                    warn(f'ignoring invalid {raw_build_key}: {raw_build_id}')
        if not self.build_variant:
            self.build_variant = os.environ.get('RELENG_BUILD_VARIANT')
            if self.build_variant:
                verbose('configured build variant from environment')
        if not self.cache_dir:
            self.cache_dir = os.environ.get('RELENG_CACHE_DIR')
            if self.cache_dir:
                verbose('configured cache directory from environment')
        if not self.dl_dir:
            self.dl_dir = os.environ.get('RELENG_DL_DIR')
            if self.dl_dir:
                verbose('configured download directory from environment')
        if not self.images_dir:
            self.images_dir = os.environ.get('RELENG_IMAGES_DIR')
            if self.images_dir:
                verbose('configured images directory from environment')
        if not self.out_dir:
            self.out_dir = os.environ.get('RELENG_OUTPUT_DIR')
            if self.out_dir:
                verbose('configured output directory from environment')

        if not self.jobs and 'RELENG_PARALLEL_LEVEL' in os.environ:
            with contextlib.suppress(ValueError):
                self.jobs = self.jobsconf = \
                    int(os.environ.get('RELENG_PARALLEL_LEVEL'))
                if self.jobs:
                    verbose('configured job count from environment')

        rlmv = os.environ.get('RELENG_LINT_MAX_VERSION')
        if rlmv:
            try:
                self.lint_max_version = str_to_version(rlmv)
                if self.lint_max_version:
                    verbose('configured maximum lint version from environment')
            except ValueError:
                warn(f'ignoring invalid RELENG_LINT_MAX_VERSION: {rlmv}')

    def _finalize_options(self):
        """
        finalize all engine options for use

        Ensures all options are properly configured to expected values to ensure
        default values are set which may depend on other currently provided
        options.
        """
        if not self.root_dir:
            self.root_dir = os.getcwd()

        env = os.environ
        join = os.path.join
        root = self.root_dir

        # asset container
        if not self.assets_dir:
            container_dir = env.get('RELENG_GLOBAL_ASSETS_CONTAINER_DIR')
            if container_dir:
                project_folder = os.path.basename(root)
                self.assets_dir = join(container_dir, project_folder)

                hinted_path = Path(self.assets_dir).as_posix()
                hint(f'using user-defined assets container: {hinted_path}')

        if self.assets_dir:
            if not self.cache_dir:
                self.cache_dir = join(self.assets_dir, DEFAULT_CACHE_DIR)
            if not self.dl_dir:
                self.dl_dir = join(self.assets_dir, DEFAULT_DL_DIR)

        # special output directory override
        images_base_dir = None

        if not self.out_dir:
            container_dir = env.get('RELENG_GLOBAL_OUTPUT_CONTAINER_DIR')
            if container_dir:
                project_folder = os.path.basename(root)
                self.out_dir = join(container_dir, project_folder)

                hinted_path = Path(self.out_dir).as_posix()
                hint(f'using user-defined output container: {hinted_path}')

                # users may opt-out of placing generates images in an output
                # container path, allowing build effort to be done in a
                # container area but allow generates images to be local
                if env.get('RELENG_GLOBAL_OUTPUT_CONTAINER_NO_IMAGES'):
                    verbose('ignoring user-defined output container for images')
                else:
                    images_base_dir = self.out_dir

        # root container
        if not self.cache_dir:
            self.cache_dir = join(root, DEFAULT_CACHE_DIR)
        if not self.default_pkg_dir:
            self.default_pkg_dir = join(root, DEFAULT_PKG_DIR)
        if not self.dl_dir:
            self.dl_dir = join(root, DEFAULT_DL_DIR)
        if not self.out_dir:
            self.out_dir = join(root, DEFAULT_OUTPUT_DIR)
        if not images_base_dir:
            images_base_dir = join(root, DEFAULT_OUTPUT_DIR)

        # output container
        if not self.build_dir:
            self.build_dir = join(self.out_dir, DEFAULT_BUILD_DIR)
        if not self.host_dir:
            self.host_dir = join(self.out_dir, DEFAULT_HOST_DIR)
        if not self.images_dir:
            self.images_dir = join(images_base_dir, DEFAULT_IMAGES_DIR)
        if not self.license_dir:
            self.license_dir = join(self.out_dir, DEFAULT_LICENSE_DIR)
        if not self.staging_dir:
            self.staging_dir = join(self.out_dir, DEFAULT_STAGING_DIR)
        if not self.symbols_dir:
            self.symbols_dir = join(self.out_dir, DEFAULT_SYMBOLS_DIR)
        if not self.target_dir:
            self.target_dir = join(self.out_dir, DEFAULT_TARGET_DIR)

        # files
        if not self.ff_devmode:
            self.ff_devmode = join(root, FF_PREFIX + FF_DEVMODE_NAME)
        if not self.ff_local_srcs:
            self.ff_local_srcs = join(root, FF_PREFIX + FF_LOCALSRCS_NAME)

        # provided fixed job count with auto-configuration (value: 0)
        #
        # The option ``jobsconf`` defines the number of jobs the user wants to
        # use for the process. When providing this information to tools, a value
        # of zero allows a tool to configure its own automatic parallel
        # processing. In some scenarios, a tool may not provide the ability to
        # automatically determine job count to use. For these cases, the value
        # ``jobs`` can be used which either be a value matching ``jobsconf`` if
        # non-zero, or the value will be a non-zero value matching the CPU count
        # of the running system.
        if self.jobs < 1:
            self.jobs = self._calculate_physical_cores()

        # if a negative jobs configuration was provided, use this value to
        # subtract this many jobs for the detected job count
        if self.jobsconf < 0:
            self.jobs = max(self.jobs + self.jobsconf, 1)

        # check if a user has configured a delayed start via environment
        if self.delay_start is None:
            delayed_start_value = env.get('RELENG_DELAYED_START')
            if delayed_start_value:
                self.delay_start = True

    def _calculate_physical_cores(self) -> int:
        """
        calculate the number of physical cores detected on the platform

        The following attempts to detect the number of physical cores detected
        on the platform.

        Returns:
            the assumed number of physical cores
        """
        try:
            # if `sched_getaffinity` is available, use the call the acquire
            # the number of physical cores on the system
            return len(os.sched_getaffinity(0))  # type: ignore[attr-defined]
        except AttributeError:
            # if we cannot guarantee the number of physical cores, make an
            # assumption that the physical core count is half of the
            # (possible logical) core count provided by `cpu_count`
            cpu_count = multiprocessing.cpu_count()
            return max(int(cpu_count / 2), 1)  # fuzzy physical core count
