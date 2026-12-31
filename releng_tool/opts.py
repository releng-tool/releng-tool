# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from argparse import Namespace
from collections.abc import Callable
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from releng_tool.defs import GBL_LSRCS
from releng_tool.defs import GlobalAction
from releng_tool.defs import PkgAction
from releng_tool.defs import UNSET_VALUES
from releng_tool.util.ci_build_id import detect_build_id
from releng_tool.util.cpu import calculate_usable_cores
from releng_tool.util.env import env_flag
from releng_tool.util.log import hint
from releng_tool.util.log import verbose
from releng_tool.util.log import warn
from releng_tool.util.string import normalize
from releng_tool.util.version import str_to_version
from typing import Any
from typing import Self
import contextlib
import os
import re
import ssl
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


@dataclass
class RelengEngineOptions:
    """
    engine options

    Configuration options to be passed into an engine instance.

    Attributes:
        build_dir: directory container for all builds
        build_id: identifier to use for this execution run
        build_variant: variant value to use for this execution run
        cache_dir: directory container for cache (vcs bare sources)
        cache_ext_transform: transform for cache extension from site path
        conf_point: releng project's configuration
        debug: whether or not debug messages are shown
        debug_extended: whether extended debug mode is enabled
        default_cargo_rust_tc: default rust toolchain for cargo packages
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

    build_dir: str
    build_id: int | None
    build_variant: str | None
    cache_dir: str
    cache_ext_transform: Callable[[str], str | None] | None
    conf_point: str
    debug: bool
    debug_extended: bool
    default_cargo_rust_tc: str | None
    default_cargo_target: str | None
    default_cmake_build_type: str | None
    default_dev_ignore_cache: bool | None
    default_internal_pkgs: bool
    default_meson_build_type: str | None
    default_pkg_dir: str
    default_xmake_build_type: str | None
    delay_start: bool
    devmode: Any
    dl_dir: str
    environment: dict[str, str]
    extern_pkg_dirs: Sequence[str]
    extract_override: dict[str, str]
    ff_devmode: Path
    ff_local_srcs: Path
    force: bool
    forward_args: Sequence[str] | None
    gbl_action: GlobalAction | None
    host_dir: str
    images_dir: str
    injected_kv: dict[str, str]
    jobs: int
    jobsconf: int
    license_dir: str
    license_header: str | None
    lint_max_version: list[int] | None
    local_srcs: dict[str, str | None]
    network_isolation: bool
    no_color_out: bool
    only_mirror: bool
    out_dir: str
    pkg_action: PkgAction | None
    prerequisites: list[Path]
    profiles: list[str]
    quirks: list[str]
    release: bool
    revisions: dict[str, str] | None
    root_dir: str
    sbom_format: Sequence[str]
    spdx: dict[str, dict[str, dict[str, Any]]]
    staging_dir: Any
    symbols_dir: Path
    sysroot_prefix: str
    target_action: str | None
    target_action_input: Any
    target_dir: Any
    url_mirror: str | None
    urlopen_context: ssl.SSLContext | None
    verbose: bool
    vsdevcmd: bool | str | None
    vsdevcmd_products: str | None

    @classmethod
    def populate(
        cls,
        args: Namespace | None = None,
        forward_args: Sequence[str] | None = None,
    ) -> Self:
        """
        populate options from provided arguments

        Args:
            args: handle user-provided configuration options (argparse) and
                apply them to respective attributes
            forward_args: handle arguments provided by the user which can be
                forwarded to the releng-tool project's configuration
        """

        env = os.environ

        # root directory
        if args and args.root_dir:
            root_dir = Path(args.root_dir).expanduser()
            root_dir = Path(os.path.abspath(root_dir))
        else:
            root_dir = Path.cwd()

        project_folder = root_dir.name

        # assets directory
        if args and args.assets_dir is not None:
            assets_dir = Path(args.assets_dir) if args.assets_dir else None
        else:
            raw_assets_dir = env.get('RELENG_ASSETS_DIR')
            assets_dir = Path(raw_assets_dir) if raw_assets_dir else None
            if assets_dir:
                verbose('configured asset directory from environment')

            if not assets_dir:
                raw_cdir = env.get('RELENG_GLOBAL_ASSETS_CONTAINER_DIR')
                cdir = Path(raw_cdir) if raw_cdir else None
                if cdir:
                    assets_dir = cdir / project_folder

                    hinted_path = assets_dir.as_posix()
                    hint(f'using user-defined assets container: {hinted_path}')

        if assets_dir:
            assets_dir = Path(assets_dir).expanduser()
            assets_dir = Path(os.path.abspath(assets_dir))

        # output directory
        images_base_dir: Path | None = None

        if args and args.out_dir is not None:
            out_dir = Path(args.out_dir) if args.out_dir else None
        elif args and args.output_dir is not None:
            out_dir = Path(args.output_dir) if args.output_dir else None
        else:
            raw_out_dir = env.get('RELENG_OUTPUT_DIR')
            out_dir = Path(raw_out_dir) if raw_out_dir else None
            if out_dir:
                verbose('configured output directory from environment')

            if not out_dir:
                raw_cdir = env.get('RELENG_GLOBAL_OUTPUT_CONTAINER_DIR')
                cdir = Path(raw_cdir) if raw_cdir else None
                if cdir:
                    out_dir = cdir / project_folder

                    hinted_path = out_dir.as_posix()
                    hint(f'using user-defined output container: {hinted_path}')

                    # users may opt-out of placing generates images in an
                    # output container path, allowing build effort to be
                    # done in a container area but allow generates images to
                    # be local
                    if env.get('RELENG_GLOBAL_OUTPUT_CONTAINER_NO_IMAGES'):
                        images_base_dir = root_dir / DEFAULT_OUTPUT_DIR
                        verbose(
                            'ignoring user-defined output container for images')
                    else:
                        images_base_dir = Path(os.path.abspath(out_dir))

        if out_dir:
            out_dir = Path(out_dir).expanduser()
            out_dir = Path(os.path.abspath(out_dir))
        else:
            out_dir = root_dir / DEFAULT_OUTPUT_DIR

        # build directory
        build_dir = out_dir / DEFAULT_BUILD_DIR

        # build identifier
        build_id = None

        if args and args.build_id is not None:
            build_id = args.build_id or None
        else:
            raw_build_key, raw_build_id = detect_build_id()
            if raw_build_key and raw_build_id:
                try:
                    bid = int(raw_build_id)
                    if bid >= 0:
                        verbose('configured build identifier from environment')
                        build_id = bid
                    else:
                        warn(f'ignoring out-of-range {raw_build_key}: {bid}')
                except ValueError:
                    warn(f'ignoring invalid {raw_build_key}: {raw_build_id}')

        # build variant
        build_variant = None

        if args and args.build_variant is not None:
            build_variant = args.build_variant or None
        else:
            build_variant = os.environ.get('RELENG_BUILD_VARIANT') or None
            if build_variant:
                verbose('configured build variant from environment')

        # cache cache_dir
        if args and args.cache_dir is not None:
            cache_dir = Path(args.cache_dir) if args.cache_dir else None
        else:
            raw_cache_dir = env.get('RELENG_CACHE_DIR')
            cache_dir = Path(raw_cache_dir) if raw_cache_dir else None
            if cache_dir:
                verbose('configured cache directory from environment')

        if not cache_dir and assets_dir:
            cache_dir = assets_dir / DEFAULT_CACHE_DIR
        elif cache_dir:
            cache_dir = Path(cache_dir).expanduser()
            cache_dir = Path(os.path.abspath(cache_dir))
        else:
            cache_dir = root_dir / DEFAULT_CACHE_DIR

        # configuration point (releng-tool.rt)
        raw_conf_point = (args and args.config) or None
        conf_point = Path(raw_conf_point) if raw_conf_point else None

        # debugging flag
        debug_flag = bool(args and args.debug)

        # debugging (extended) flag
        debug_extended = bool(args and args.debug_extended)

        # default package directory
        default_pkg_dir = root_dir / DEFAULT_PKG_DIR

        # check if a user has configured a delayed start via environment
        delay_start = env_flag('RELENG_DELAYED_START')

        # development mode
        devmode = (args and args.development) or None

        # download directory
        if args and args.dl_dir is not None:
            dl_dir = Path(args.dl_dir) if args.dl_dir else None
        else:
            raw_dl_dir = env.get('RELENG_DL_DIR')
            dl_dir = Path(raw_dl_dir) if raw_dl_dir else None
            if dl_dir:
                verbose('configured download directory from environment')

        if not dl_dir and assets_dir:
            dl_dir = assets_dir / DEFAULT_DL_DIR
        elif dl_dir:
            dl_dir = Path(dl_dir).expanduser()
            dl_dir = Path(os.path.abspath(dl_dir))
        else:
            dl_dir = root_dir / DEFAULT_DL_DIR

        # file flags
        ff_devmode = root_dir / (FF_PREFIX + FF_DEVMODE_NAME)
        ff_local_srcs = root_dir / (FF_PREFIX + FF_LOCALSRCS_NAME)

        # force mode
        force = bool(args and args.force)

        # host directory
        host_dir = out_dir / DEFAULT_HOST_DIR

        # images directory
        if args and args.images_dir is not None:
            images_dir = Path(args.images_dir) if args.images_dir else None
        else:
            raw_images_dir = env.get('RELENG_IMAGES_DIR')
            images_dir = Path(raw_images_dir) if raw_images_dir else None
            if images_dir:
                verbose('configured images directory from environment')

        if images_dir:
            images_dir = Path(images_dir).expanduser()
            images_dir = Path(os.path.abspath(images_dir))
        elif images_base_dir:
            images_dir = images_base_dir / DEFAULT_IMAGES_DIR
        else:
            images_dir = out_dir / DEFAULT_IMAGES_DIR

        # injected key-value configurations
        injected_kv = (args and args.injected_kv) or {}

        # jobs (configuration)
        jobsconf = (args and args.jobs) or 0

        if not jobsconf and 'RELENG_PARALLEL_LEVEL' in os.environ:
            raw_jobs = os.environ.get('RELENG_PARALLEL_LEVEL')
            if raw_jobs:
                with contextlib.suppress(ValueError):
                    jobsconf = int(raw_jobs)

                if jobsconf:
                    verbose('configured job count from environment')

        # jobs (applied)
        jobs = jobsconf

        ## provided fixed job count with auto-configuration (value: 0)
        ##
        ## The option ``jobsconf`` defines the number of jobs the user wants
        ## to use for the process. When providing this information to tools, a
        ## value of zero allows a tool to configure its own automatic parallel
        ## processing. In some scenarios, a tool may not provide the ability to
        ## automatically determine job count to use. For these cases, the value
        ## ``jobs`` can be used which either be a value matching ``jobsconf``
        ## if non-zero, or the value will be a non-zero value matching the CPU
        ## count of the running system.
        if jobs < 1:
            jobs = calculate_usable_cores()

        ## if a negative jobs configuration was provided, use this value to
        ## subtract this many jobs for the detected job count
        if jobsconf < 0:
            jobs = max(jobs + jobsconf, 1)

        # license directory
        license_dir = out_dir / DEFAULT_LICENSE_DIR

        # lint maximum version
        lint_max_version = None

        rlmv = os.environ.get('RELENG_LINT_MAX_VERSION')
        if rlmv:
            try:
                lint_max_version = str_to_version(rlmv)
                if lint_max_version:
                    verbose('configured maximum lint version from environment')
            except ValueError:
                warn(f'ignoring invalid RELENG_LINT_MAX_VERSION: {rlmv}')

        # local sources mode
        #
        # cycle through the provided local source arguments to configure
        # global and package-specific local sources modes; we use the `:`/`@`
        # character to indicate module-specific paths, which if the trailing
        # portion is empty being an indicate to not fetch the specific
        # package locally; note that `local_src_ref` may be set to `None`,
        # which is a special indication to activate for local sources mode,
        # but we are targeting "default" paths found in the folder/container
        # of the configured root path (the "original" local sources mode)
        local_srcs = {}

        if args and args.local_sources:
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

                local_srcs[module] = path or None

        # no color mode
        no_color_out = bool(args and args.nocolorout)

        # only mirror mode
        only_mirror = bool(args and args.only_mirror)

        # profiles
        profiles = []

        if args and args.profile:
            for entry in args.profile:
                for subentry in re.split(',|;', entry):
                    profile = normalize(subentry)
                    if profile and profile not in profiles:
                        profiles.append(profile)

        # quirks
        quirks = []

        if args and args.quirk:
            for entry in args.quirk:
                quirk = entry.strip()
                if quirk and quirk not in quirks:
                    quirks.append(quirk)

        # release mode
        release = bool(args and args.release)

        # sbom format
        sbom_format = (args and args.sbom_format) or []

        # staging directory
        staging_dir = out_dir / DEFAULT_STAGING_DIR

        # symbols directory
        symbols_dir = out_dir / DEFAULT_SYMBOLS_DIR

        # target directory
        target_dir = out_dir / DEFAULT_TARGET_DIR

        # verbose mode
        verbose_flag = bool(args and args.verbose)

        # actions
        gbl_action = None
        pkg_action = None
        target_action = None
        target_action_input = None

        if args and args.action:
            action_val = args.action.lower().replace('-', '_')
            if action_val in GlobalAction:
                gbl_action = action_val
            else:
                # assume target action is a provided package, unless we
                # find out below we are performing a package action
                target_action = args.action

                for subaction_val in PkgAction:
                    if action_val.endswith('_' + subaction_val):
                        pkg_action = subaction_val
                        idx = action_val.rindex(subaction_val) - 1
                        target_action = args.action[:idx]
                        break

                # if a provided action starts with a "package/" prefix
                # (a result of shell completion of users looking for a
                #  specific packaging in the file system), strip the
                # package folder prefix and use the resulting value as
                # the target
                target_action = target_action \
                    .replace(os.sep, '/') \
                    .removeprefix(f'{DEFAULT_PKG_DIR}/') \
                    .removesuffix('/')

            # if an action that takes input, populate the input from the
            # detected action input; or, if set, fallback to the forwarded
            # arguments
            if GlobalAction.takes_input(gbl_action) or \
                    PkgAction.takes_input(pkg_action):
                if args.action_input:
                    target_action_input = args.action_input
                elif forward_args:
                    target_action_input = forward_args

        return cls(
            build_dir=str(build_dir),
            build_id=build_id,
            build_variant=build_variant,
            cache_dir=str(cache_dir),
            cache_ext_transform=None,
            conf_point=str(conf_point) if conf_point else '',
            debug=debug_flag,
            debug_extended=debug_extended,
            default_cargo_rust_tc=None,
            default_cargo_target=None,
            default_cmake_build_type=None,
            default_dev_ignore_cache=None,
            default_internal_pkgs=False,
            default_meson_build_type=None,
            default_pkg_dir=str(default_pkg_dir),
            default_xmake_build_type=None,
            delay_start=delay_start,
            devmode=devmode,
            dl_dir=str(dl_dir),
            environment={},
            extern_pkg_dirs=[],
            extract_override={},
            ff_devmode=ff_devmode,
            ff_local_srcs=ff_local_srcs,
            force=force,
            forward_args=forward_args,
            gbl_action=gbl_action,
            host_dir=str(host_dir),
            images_dir=str(images_dir),
            injected_kv=injected_kv,
            jobs=jobs,
            jobsconf=jobsconf,
            license_dir=str(license_dir),
            license_header=None,
            lint_max_version=lint_max_version,
            local_srcs=local_srcs,
            network_isolation=False,
            no_color_out=no_color_out,
            only_mirror=only_mirror,
            out_dir=str(out_dir),
            pkg_action=pkg_action,
            prerequisites=[],
            profiles=profiles,
            quirks=quirks,
            release=release,
            revisions=None,
            root_dir=str(root_dir),
            sbom_format=sbom_format,
            spdx={},
            staging_dir=str(staging_dir),
            symbols_dir=symbols_dir,
            sysroot_prefix=DEFAULT_SYSROOT_PREFIX,
            target_action=target_action,
            target_action_input=target_action_input,
            target_dir=str(target_dir),
            url_mirror=None,
            urlopen_context=None,
            verbose=verbose_flag,
            vsdevcmd=None,
            vsdevcmd_products=None,
        )
