# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from collections.abc import Mapping
from datetime import UTC
from datetime import datetime
from difflib import get_close_matches
from pathlib import Path
from releng_tool import __version__ as releng_version
from releng_tool.defs import ConfKey
from releng_tool.defs import GBL_LSRCS
from releng_tool.defs import GlobalAction
from releng_tool.defs import ListenerEvent
from releng_tool.defs import PackageType
from releng_tool.defs import PkgAction
from releng_tool.defs import Rpk
from releng_tool.defs import UNSET_VALUES
from releng_tool.defs import VcsType
from releng_tool.engine.cargo import cargo_package_clean
from releng_tool.engine.cargo import cargo_register_pkg_paths
from releng_tool.engine.fetch import stage as fetch_stage
from releng_tool.engine.init import initialize_sample
from releng_tool.engine.license import LicenseManager
from releng_tool.engine.printpkgs import printpkgs
from releng_tool.engine.printvars import printvars
from releng_tool.engine.release_check import release_mode_check
from releng_tool.engine.script_env import prepare_script_environment
from releng_tool.engine.settings import get_package_names
from releng_tool.engine.settings import process_settings
from releng_tool.engine.state import output_state
from releng_tool.engine.suggest import suggest
from releng_tool.engine.verbanner import package_versions_banner
from releng_tool.engine.vsdevcmd import vsdevcmd_initialize
from releng_tool.exceptions import RelengToolInvalidConfigurationOption
from releng_tool.exceptions import RelengToolInvalidConfigurationScript
from releng_tool.exceptions import RelengToolInvalidConfigurationSettings
from releng_tool.exceptions import RelengToolMissingConfigurationError
from releng_tool.exceptions import RelengToolUnknownAction
from releng_tool.lint import lint
from releng_tool.opts import RELENG_CONF_NAME
from releng_tool.opts import RelengEngineOptions
from releng_tool.packages.exceptions import RelengToolMissingPackageScript
from releng_tool.packages.exceptions import RelengToolStageFailure
from releng_tool.packages.manager import RelengPackageManager
from releng_tool.packages.package import RelengPackage
from releng_tool.packages.pipeline import PipelineResult
from releng_tool.packages.pipeline import RelengPackagePipeline
from releng_tool.prerequisites import RelengPrerequisites
from releng_tool.query import query
from releng_tool.registry import RelengRegistry
from releng_tool.sbom import SbomManager
from releng_tool.stats import RelengStats
from releng_tool.tool.env import RELENG_TOOL_SANITIZE_ENV_KEYS
from releng_tool.tool.python import PYTHON
from releng_tool.util import nullish_coalescing as NC
from releng_tool.util.env import extend_script_env
from releng_tool.util.file_flags import FileFlag
from releng_tool.util.file_flags import check_file_flag
from releng_tool.util.file_flags import process_file_flag
from releng_tool.util.io import run_script
from releng_tool.util.io_mkdir import mkdir
from releng_tool.util.io_opt_file import opt_file
from releng_tool.util.io_remove import path_remove
from releng_tool.util.io_wd import FailedToPrepareWorkingDirectoryError
from releng_tool.util.io_wd import wd
from releng_tool.util.log import debug
from releng_tool.util.log import err
from releng_tool.util.log import hint
from releng_tool.util.log import log
from releng_tool.util.log import note
from releng_tool.util.log import releng_log_tag
from releng_tool.util.log import success
from releng_tool.util.log import verbose
from releng_tool.util.log import warn
from releng_tool.util.log import warn_wrap
from typing import Any
import json
import os
import re
import sys


class RelengEngine:
    """
    releng tool's engine

    The "engine" invokes the main components of a releng process such as
    downloading, configuring, building and more.

    Args:
        opts: options used to configure the engine

    Attributes:
        opts: options used to configure the engine
        pkgman: manager for package-related tasks
        registry: extension registry
        stats: statistics tracker
    """
    def __init__(
        self,
        opts: RelengEngineOptions,
    ) -> None:
        self.registry = RelengRegistry()
        self.opts = opts
        self.pkgman = RelengPackageManager(opts, self.registry, dvcs_cache=True)
        self.stats = RelengStats(opts)

        # sanitize various variables at the start of a run to prevent select
        # accidental host environment adjustments
        for key in list(os.environ.keys()):
            if RELENG_TOOL_SANITIZE_ENV_KEYS.search(key):
                if os.environ.pop(key, None):
                    debug(f'environment purge of: {key}')

        # load spdx license data
        engine_dir = os.path.dirname(__file__)
        self._base_dir = os.path.dirname(engine_dir)

        data_dir = os.path.join(self._base_dir, 'data')
        licenses_file = os.path.join(data_dir, 'licenses', 'data.json')

        debug('loading spdx license database: {}', licenses_file)
        with open(licenses_file) as f:
            self.opts.spdx = json.load(f)

        # if any quirks are defined in the environment, allow them to be
        # translated/used as if provided via arguments
        raw_qstr = os.environ.get('RELENG_QUIRKS', None)
        if raw_qstr:
            raw_quirks = re.split(r'[ ,;]+', raw_qstr) if raw_qstr else []
            if raw_quirks:
                debug('detected quirks in the user environment')
                opts.quirks.extend(raw_quirks)

        # debug log the configured quirks
        if opts.quirks:
            debug('configured quirks)')
            for quirk in opts.quirks:
                debug(f' {quirk}')

        # enable execute environment logging if the quirk is set
        if opts.debug_extended or 'releng.log.execute_args' in opts.quirks:
            releng_log_tag('execute-args')

        if opts.debug_extended or 'releng.log.execute_env' in opts.quirks:
            releng_log_tag('execute-env')

    def run(
        self,
    ) -> bool:
        """
        run the engine

        Starts the actual processing of the release engineering steps. When this
        method is returned, the process is completed.

        Returns:
            ``True`` if the engine has completed without error; ``False`` if an
            issue has occurred when interpreting or running the user's
            configuration/package definitions
        """

        opts = self.opts
        gaction = opts.gbl_action
        pa = opts.pkg_action

        if gaction == GlobalAction.INIT:
            return initialize_sample(opts)

        # share detected forward argument, unless this action takes input
        forward_args = opts.forward_args or []
        if not GlobalAction.takes_input(gaction) and \
                not PkgAction.takes_input(pa):
            forward_args = []

        start_time = datetime.now().replace(microsecond=0)  # noqa: DTZ005
        gbls: dict[str, Any] = {
            'releng_args': forward_args,
            'releng_version': releng_version,
        }

        if opts.profiles:
            verbose('operating with profiles: {}', ', '.join(opts.profiles))

        # if any force revision values are defined in the environment, allow
        # their use automatically (when not in a release mode)
        forced_revisions = {
            key: val for key, val in os.environ.items()
            if key.endswith(f'_{Rpk.FORCE_REVISION}') and val.strip()
        }
        if forced_revisions:
            if not opts.release:
                debug('adding forced revisions (env) into global context')
                gbls.update(forced_revisions)
            else:
                warn('ignoring forced revision (env) due to release mode')

        # if any injected key-value entries are provided, attempt to add them
        # into the global context
        if opts.injected_kv:
            debug('injecting key-value arguments into global context')
            gbls.update(opts.injected_kv)

        debug('total job count configured: {}', self.opts.jobs)

        debug('loading statistics...')
        self.stats.load()

        # verify the project's configuration exists before performing any
        # actions
        verbose('detecting project configuration...')
        if opts.conf_point:
            conf_point, conf_point_exists = opt_file(opts.conf_point)
        else:
            script_name = os.path.join(self.opts.root_dir, RELENG_CONF_NAME)
            conf_point, conf_point_exists = opt_file(script_name)

            if not conf_point_exists:
                deprecated_cfgs = [
                    'releng',  # deprecated
                ]

                for dcfg in deprecated_cfgs:
                    script_name = os.path.join(self.opts.root_dir, dcfg)
                    conf_point, conf_point_exists = opt_file(
                        script_name, warn_deprecated=False)
                    if os.path.isfile(conf_point):
                        warn('using deprecated configuration file "{}" which '
                             'support will be removed next release -- switch '
                             'to "{}.rt"',
                             os.path.basename(conf_point),
                             RELENG_CONF_NAME)
                        break

            if not conf_point_exists:
                conf_point = 'releng-tool.rt'

        # track the resolved configuration point
        opts.conf_point = conf_point

        if not conf_point_exists:
            extra = ''

            # if we cannot find a configuration but we also detect that the
            # target action is a directory, a user has most likely not
            # provided a `--root-dir` argument; suggest to them that this
            # may be the case
            if opts.target_action and os.path.isdir(opts.target_action):
                script_name = os.path.join(opts.target_action, RELENG_CONF_NAME)
                _, conf_point_exists = opt_file(script_name)
                if conf_point_exists:
                    extra = '\n\nMissing a "--root-dir" argument?'
                    extra += f'\n (e.g. --root-dir {self.opts.target_action})'

            raise RelengToolMissingConfigurationError(conf_point, extra)

        # file flag processing
        state = self._process_file_flags()
        if state is not None:
            debug('file-flag processing has triggered closure')
            return state

        # dump state information to the standard output stream
        if gaction == GlobalAction.STATE:
            output_state(self.opts)
            return True

        # inform the user of any active running modes
        if self.opts.devmode:
            if self.opts.devmode is True:
                postfix = ''
            else:
                postfix = f' ({self.opts.devmode})'
            hint('running in development mode' + postfix)

        if self.opts.local_srcs:
            local_srcs_state = ''
            if len(self.opts.local_srcs) > 1 or \
                    GBL_LSRCS not in self.opts.local_srcs:
                for key, val in sorted(self.opts.local_srcs.items()):
                    if not val:
                        val = '<parent>' if key == GBL_LSRCS else '<unset>'
                    else:
                        val = Path(val).as_posix()

                    entry = val
                    if key != GBL_LSRCS and not os.path.exists(val):
                        entry += warn_wrap('  (path does not exist)')

                    local_srcs_state += f'\n {key}: {entry}'

            hint(f'running in local-sources mode{local_srcs_state}')

        # register the project's root directory as a system path; permits a
        # project to import locally created modules in their build/etc. scripts
        debug('registering root directory in path...')
        sys.path.append(str(opts.root_dir))
        os.environ['PATH'] = os.environ['PATH'] + os.pathsep + opts.root_dir

        # prepare script environment to make helpers available to configuration
        # script(s)
        #
        # Note that some options prepared for the configuration script may
        # need to be updated after running the project's configuration (e.g.
        # possibly needing to update the `PREFIX` variable if `sysroot_prefix`
        # was configured). This is performed later in the engine run call.
        prepare_script_environment(gbls, opts)

        # prepare a `releng_config` call that a user can use to populate
        # project-specific options; we will store options in a dictionary
        # and process it during the settings stage
        cfg_args: dict[str, Any] = {}
        def releng_config(
            **kwargs: object,
        ) -> None:
            for key in kwargs:
                if key not in ConfKey:
                    extra = ''

                    detected = get_close_matches(key, ConfKey)
                    if detected:
                        detected.sort()
                    if detected:
                        if len(detected) == 1:
                            alt = f'"{detected[0]}"'
                        elif len(detected) == 2:  # noqa: PLR2004
                            alt = f'"{detected[0]}" or "{detected[1]}"'
                        else:
                            alt = '"{}" or "{}"'.format(
                                '", "'.join(detected[:-1]), detected[-1])

                        extra = f'\n\nDid you mean to use {alt}?'

                    err(f'''\
invalid configuration option provided: {key}

Project defines a `releng_config` call to setup various project options. An
unknown/unsupported option has been provided ("{key}").{extra}''')
                    raise RelengToolInvalidConfigurationOption

            cfg_args.update(kwargs)
        gbls['releng_config'] = releng_config

        verbose(f'loading project configuration: {conf_point}')
        settings = run_script(
            conf_point,
            gbls,
            subject='configuration',
            ignore=(
                RelengToolInvalidConfigurationOption,
            ),
        )
        if not settings:
            raise RelengToolInvalidConfigurationScript

        script_env = gbls.copy()
        extend_script_env(script_env, settings)
        self.pkgman.script_env = script_env
        verbose('configuration file loaded')

        # handle cleaning requests
        clean_actions = [
            GlobalAction.CLEAN,
            GlobalAction.DISTCLEAN,
            GlobalAction.MRPROPER,
        ]

        if gaction in clean_actions:
            return self._handle_clean_request(gaction)

        # determine package name(s)
        #
        # Compile a (minimum) list of package names to be processed; either from
        # the user explicitly provided package target or from the user's
        # configuration file.
        if opts.target_action:
            pkg_names = [opts.target_action]
        else:
            pkg_names = get_package_names(opts, settings, cfg_args)

        debug('target packages)')
        for pkg_name in pkg_names:
            debug(' {}', pkg_name)

        # processing additional settings
        if not process_settings(opts, self.registry, settings, cfg_args):
            raise RelengToolInvalidConfigurationSettings

        # check if we should preload environment variables from vsdevcmd
        if opts.vsdevcmd and sys.platform == 'win32':
            debug('attempting to load vsdevcmd variables')
            vsdevcmd_initialize(
                prodstr=opts.vsdevcmd_products,
                verstr=opts.vsdevcmd,
                env=os.environ,
            )

        # load project-defined environment options
        for key, val in opts.environment.items():
            os.environ[key] = val

        # notify extensions that configuration options have been processed
        with wd(opts.root_dir):
            self.registry.emit(ListenerEvent.CONFIG_LOADED, env=script_env)

        # register the project's host directory as a system path; lazily permits
        # loading host tools (not following prefix or bin container) built by a
        # project over the system
        debug(f'registering host directory in path: {opts.host_dir}')
        sys.path.insert(0, str(opts.host_dir))
        os.environ['PATH'] = opts.host_dir + os.pathsep + os.environ['PATH']

        # register the project's host-bin directory as a system path; lazily
        # permits loading host tools built by a project over the system
        host_sysroot_dir = opts.host_dir + opts.sysroot_prefix
        host_bin_dir = os.path.join(host_sysroot_dir, 'bin')
        debug(f'registering host bin directory in path: {host_bin_dir}')
        sys.path.insert(0, str(host_bin_dir))
        os.environ['PATH'] = host_bin_dir + os.pathsep + os.environ['PATH']

        # load and process packages
        try:
            pkgs = self.pkgman.load(pkg_names)
            if not pkgs:
                return False
        except RelengToolMissingPackageScript as ex:
            if not opts.target_action:
                raise

            extra = ''

            detected = suggest(opts, opts.target_action)
            if detected:
                if len(detected) == 1:
                    alt = f'"{detected[0]}"'
                elif len(detected) == 2:  # noqa: PLR2004
                    alt = f'"{detected[0]}" or "{detected[1]}"'
                else:
                    alt = '"{}" or "{}"'.format(
                        '", "'.join(detected[:-1]), detected[-1])

                extra = f'\n  Did you mean {alt}?'

            raise RelengToolUnknownAction({
                'action': opts.target_action,
                'extra': extra,
            }) from ex

        # check if a user just wants to print package names
        if gaction == GlobalAction.PRINTPKGS:
            printpkgs(pkgs)
            return True

        # check if a user just wants to print variables
        if gaction == GlobalAction.PRINTVARS or pa == PkgAction.PRINTVARS:
            if opts.target_action:
                pkg_names = [opts.target_action]
            else:
                pkg_names = [pkg.name for pkg in pkgs]

            printvars(pkg_names, script_env)
            return True

        # check if a user just wants to lint configurations
        if gaction == GlobalAction.LINT or pa == PkgAction.LINT:
            pkgs_to_lint = pkgs

            if opts.target_action:
                for pkg in pkgs:
                    if pkg.name == opts.target_action:
                        pkgs_to_lint = [pkg]
                        break

            return lint(opts, pkgs_to_lint)

        # check if a user wants to query something
        if gaction == GlobalAction.QUERY or pa == PkgAction.QUERY:
            return query(opts, script_env)

        # remove any packages flagged for only-devmode when not in devmode
        for pkg in pkgs[:]:
            if pkg.only_devmode:
                unregister_pkg = False

                if pkg.devmode:
                    # if the package defines a list of specific development
                    # modes it applies to, remove the package if the active
                    # development mode is not a noted mode
                    if pkg.only_devmode is not True and \
                            opts.devmode not in pkg.only_devmode:
                        unregister_pkg = True
                else:
                    unregister_pkg = True

                if unregister_pkg:
                    verbose(f'package removed since only-devmode: {pkg.name}')
                    pkgs.remove(pkg)

        # check if any local-source-defined packages are not internal packages
        if self.opts.local_srcs:
            for pkg in pkgs:
                if pkg.name in self.opts.local_srcs and not pkg.is_internal:
                    warn('local-sources configuration set for a package '
                        f'that is not an internal package: {pkg.name}')

        # if cleaning a package, remove it's build output directory and stop
        if pa in (PkgAction.CLEAN, PkgAction.DISTCLEAN, PkgAction.FRESH):
            for pkg in pkgs:
                if pkg.name != opts.target_action:
                    continue

                def pkg_verbose_clean(
                    desc: str,
                ) -> None:
                    pkg_name = pkg.name  # noqa: B023
                    verbose('{} for package: {}', desc, pkg_name)

                # cargo packages need to perform a custom pre-clean task
                if pkg.type == PackageType.CARGO:
                    pkg_verbose_clean('cleaning cargo output')
                    cargo_package_clean(opts, pkg)

                pkg_verbose_clean('removing output directory')
                rv = path_remove(pkg.build_output_dir)

                if pa == PkgAction.DISTCLEAN:
                    rv &= path_remove(pkg._ff_fetch)  # type: ignore[attr-defined]
                    if os.path.exists(pkg.cache_file):
                        pkg_verbose_clean('removing cache file')
                        rv &= path_remove(pkg.cache_file)
                    if os.path.isdir(pkg.cache_dir):
                        pkg_verbose_clean('removing cache directory')
                        rv &= path_remove(pkg.cache_dir)

                if rv and pa == PkgAction.FRESH:
                    break

                return rv

        # ensure any of required host tools do exist
        pcheck = 'releng.disable_prerequisites_check' not in opts.quirks
        requested_sbom = gaction == GlobalAction.SBOM

        if pcheck and not requested_sbom:
            exclude_host_check = set()
            for pkg in pkgs:
                if pkg.host_provides:
                    exclude_host_check.update(pkg.host_provides)

            prerequisites = RelengPrerequisites(pkgs, opts.prerequisites)
            if not prerequisites.check(exclude=exclude_host_check):
                return False

        if gaction == GlobalAction.PREREQUISITES:
            return True

        # verify any release mode checks (if applicable)
        release_mode_check(self, pkgs)

        # if applicable for the run state, dump the versions of packages at the
        # start of a run; this is to help developers be aware what explicit
        # revisions are being used (especially if a project configuration
        # utilizes different modes/dynamic overrides for revisions)
        package_versions_banner(opts, pkgs)

        # track if this action is "pre-configuration", where a package
        # dependency chain can be ignored
        requested_preconfig = pa in [
            PkgAction.EXTRACT,
            PkgAction.FETCH,
            PkgAction.FRESH,
            PkgAction.LICENSE,
            PkgAction.PATCH,
        ]

        # track if the run is a "specific action", where only a subset of
        # work will be done; do not consider the "punch" action a specific
        # action as we want to do everything in this case
        if self.opts.gbl_action == GlobalAction.PUNCH:
            is_action = False
        else:
            is_action = bool(gaction or pa or opts.target_action is not None)

        # determine if an explicit fetch request has been made
        only_fetch = None
        if gaction == GlobalAction.FETCH or pa == PkgAction.FETCH:
            only_fetch = True

        req_fetch = only_fetch
        if gaction == GlobalAction.FETCH_FULL or pa == PkgAction.FETCH_FULL:
            req_fetch = True

        try:
            # ensure all package sources are acquired first
            for pkg in pkgs:
                if not self._stage_init(pkg):
                    return False

                # if this is a package-specific pre-configure action, only
                # ensure a fetched this specific package
                if requested_preconfig and pkg.name != opts.target_action:
                    continue

                # none/local-vcs-type packages do not need to fetch
                if pkg.vcs_type in (VcsType.LOCAL, VcsType.NONE):
                    continue

                # skip if already fetched
                #
                # In the event that we are not explicitly fetching and the
                # package has already been fetched, skip the fetching stage.
                # We want to rely on a fetch-specific flag since we do not
                # want to constantly re-fetch unprocessed packages in certain
                # development mode states. For example, if a build fails,
                # a user re-triggers a build and all ignore-cache packages
                # will be re-fetched again (where really, we only want to
                # have the ignore-cache flag fetch once from a cleaned state).
                fflag = pkg._ff_fetch  # type: ignore[attr-defined]
                if not req_fetch and not pkg.local_srcs:
                    if check_file_flag(fflag) == FileFlag.EXISTS:
                        if os.path.exists(pkg.cache_dir) or \
                                os.path.exists(pkg.cache_file):
                            continue

                self.stats.track_duration_start(pkg.name, 'fetch')
                fetched = fetch_stage(
                    engine=self,
                    pkg=pkg,
                    ignore_cache=req_fetch,
                    extra_opts=pkg.fetch_opts,
                )
                self.stats.track_duration_end(pkg.name, 'fetch')
                if not fetched:
                    return False

                if process_file_flag(fflag, flag=True) != FileFlag.CONFIGURED:
                    return False

            # re-apply script environment to ensure previous script environment
            # changes have not manipulated the environment (from standard
            # helpers).
            prepare_script_environment(script_env, opts)

            # process each package (configuring, building, etc.)
            if not only_fetch and not requested_sbom:
                # pre-populate "common" directories
                #
                # The following will attempt to pre-populate common directories
                # before attempting to process a package pipeline. A package
                # configured in this pipeline may wish to populate any one of
                # these directories anytime between a configuration stage to a
                # post-package stage. Ensuring these directories exist ahead of
                # time can help prevent scenarios where developers try to file
                # a file into a directory, but instead create a file as the
                # common directory name (e.g. `TARGET_DIR` points to a file).
                common_dirs = [
                    opts.host_dir,
                    opts.staging_dir,
                    opts.symbols_dir,
                    opts.target_dir,
                ]
                for common_dir in common_dirs:
                    if not mkdir(common_dir):
                        return False

                pipeline = RelengPackagePipeline(self, opts, script_env)

                if not requested_preconfig:
                    cargo_pkgs = []

                    for pkg in pkgs:
                        should_prepatch = False

                        # check if a package is requested to pre-extract
                        # (e.g. for cyclic dependency requirements)
                        if pkg.preextract:
                            should_prepatch = True

                        # if we have any cargo actions, we will automatically
                        # process them up to the patch stage; as we need each
                        # package to have their `Cargo.toml` configurations
                        # ready so that releng-tool can provide path overrides
                        if pkg.type == PackageType.CARGO:
                            should_prepatch = True

                        if not should_prepatch:
                            continue

                        verbose(f'processing package (pre-process): {pkg.name}')
                        prv = pipeline.process(pkg, GlobalAction.PATCH)
                        if prv == PipelineResult.ERROR:
                            return False

                        if pkg.type == PackageType.CARGO:
                            cargo_pkgs.append(pkg)

                    # cargo patch any packages for local dependencies
                    cargo_register_pkg_paths(cargo_pkgs)

                # main package processing stage
                for pkg in pkgs:
                    # if this is a package-specific pre-configure action, only
                    # process the specific action
                    if requested_preconfig and pkg.name != opts.target_action:
                        continue

                    # if this was a host targeted python package, attempt to
                    # register additional host directories into the path to
                    # allow them to be used by later packages/post-scripts;
                    # only adds new paths if the package has a custom prefix
                    if pkg.type == PackageType.PYTHON and \
                            pkg.install_type == 'host' and \
                            not pkg.python_installer_scheme:
                        pfx = NC(pkg.prefix, opts.sysroot_prefix)
                        PYTHON.register_host_python(Path(opts.host_dir), pfx)

                    verbose('processing package: {}', pkg.name)
                    prv = pipeline.process(pkg)
                    if prv == PipelineResult.ERROR:
                        return False

                    if prv == PipelineResult.STOP:
                        return True

                if not is_action:
                    note('all packages have been processed')

        except RelengToolStageFailure:
            return False
        except FailedToPrepareWorkingDirectoryError as e:
            err('''\
unable to prepare a package's working directory

An attempt to prepare and move into a working directory for a package process
has failed. Ensure the following path is accessible for this user:

    {}''', e)
            return False

        # perform sbom generation
        generated_sboms = None
        if gaction == GlobalAction.SBOM or not is_action:
            note('generating sbom information...')
            sbom_manager = SbomManager(opts)
            sbom_cache = sbom_manager.build_cache(pkgs)
            if not sbom_manager.generate(sbom_cache):
                return False

            generated_sboms = list(sbom_manager.generated)

        # perform license generation
        generated_licenses = None
        if gaction == GlobalAction.LICENSES or pa == PkgAction.LICENSE \
                or not is_action:
            note('generating license information...')
            license_manager = LicenseManager(opts)
            license_cache = license_manager.build_cache(pkgs)
            if not license_manager.generate(license_cache):
                return False

            generated_licenses = list(license_manager.generated)

        # add extra script-env information before post-processing
        script_env['RELENG_GENERATED_SBOMS'] = generated_sboms
        script_env['RELENG_GENERATED_LICENSES'] = generated_licenses

        # perform post-processing and completion message if not performing a
        # specific action
        if not is_action:
            if not self._post_processing(script_env):
                err('failed to perform post-processing')
                return False

            end_time = datetime.now().replace(microsecond=0)  # noqa: DTZ005
            success('completed ({})', end_time - start_time)

        # generate some post-run information
        self._post_run_information()

        # attempt to generate a report at the end of a run
        self.stats.generate()

        # re-print package versions
        if os.getenv('RELENG_PRINT_VERSIONS_AT_END'):
            package_versions_banner(
                opts, pkgs, no_delay=True, resolve_revisions=True)

        return True

    def _stage_init(
        self,
        pkg: RelengPackage,
    ) -> bool:
        """
        initialize the package environment for processing

        Performs initialization steps when processing a package. For example,
        tracking/pre-cleanup of package-specific file flags.

        Args:
            pkg: the package being processed

        Returns:
            ``True`` if the stage has been properly initialized; ``False``
            otherwise
        """

        rv = True

        # punch/forced request
        #
        # When a punch/forced request is made, clear all file flags so these
        # stages can be invoked again.
        if self.opts.gbl_action == GlobalAction.PUNCH or self.opts.force:
            rv &= path_remove(pkg._ff_fetch)  # type: ignore[attr-defined]
            rv &= path_remove(pkg._ff_bootstrap)  # type: ignore[attr-defined]
            rv &= path_remove(pkg._ff_configure)  # type: ignore[attr-defined]
            rv &= path_remove(pkg._ff_build)  # type: ignore[attr-defined]
            rv &= path_remove(pkg._ff_install)  # type: ignore[attr-defined]
            rv &= path_remove(pkg._ff_post)  # type: ignore[attr-defined]

        # user invoking a package-specific override
        #
        # If the user is invoking a package rebuild, reconfiguration, etc.,
        # ensure existing file flags are cleared to ensure these stages are
        # invoked again.
        elif pkg.name == self.opts.target_action:
            if (self.opts.pkg_action in
                    (PkgAction.REBUILD, PkgAction.REBUILD_ONLY)):
                rv &= path_remove(pkg._ff_build)  # type: ignore[attr-defined]
                rv &= path_remove(pkg._ff_install)  # type: ignore[attr-defined]
                rv &= path_remove(pkg._ff_post)  # type: ignore[attr-defined]
            elif (self.opts.pkg_action in
                    (PkgAction.RECONFIGURE, PkgAction.RECONFIGURE_ONLY)):
                rv &= path_remove(pkg._ff_bootstrap)  # type: ignore[attr-defined]
                rv &= path_remove(pkg._ff_configure)  # type: ignore[attr-defined]
                rv &= path_remove(pkg._ff_build)  # type: ignore[attr-defined]
                rv &= path_remove(pkg._ff_install)  # type: ignore[attr-defined]
                rv &= path_remove(pkg._ff_post)  # type: ignore[attr-defined]
            elif self.opts.pkg_action == PkgAction.REINSTALL:
                rv &= path_remove(pkg._ff_install)  # type: ignore[attr-defined]
                rv &= path_remove(pkg._ff_post)  # type: ignore[attr-defined]

        return rv

    def _handle_clean_request(
        self,
        gaction: GlobalAction,
    ) -> bool:
        """
        handle a global clean request

        Performs a clean request for the working environment. A standard clean
        request will remove generated build, host, staging and target
        directories. In the event of "proper"-based cleans are requested,
        additional content such as the entire output directory (along with known
        file flags) can be removed.

        Args:
            gaction: the specific clean action being requested

        Returns:
            whether the clean request was successful
        """

        rv = True

        if gaction == GlobalAction.DISTCLEAN:
            verbose('removing cache directory')
            rv &= path_remove(self.opts.cache_dir)
            verbose('removing download directory')
            rv &= path_remove(self.opts.dl_dir)

        if gaction in (GlobalAction.MRPROPER, GlobalAction.DISTCLEAN):
            verbose('removing output directory')
            rv &= path_remove(self.opts.out_dir)

            verbose('removing file flags')
            if self.opts.ff_devmode.exists():
                if path_remove(self.opts.ff_devmode):
                    warn('development mode has been unconfigured')
                else:
                    rv = False
            if self.opts.ff_local_srcs.exists():
                if path_remove(self.opts.ff_local_srcs):
                    warn('local-sources mode has been unconfigured')
                else:
                    rv = False
        else:
            verbose('removing build directory')
            rv &= path_remove(self.opts.build_dir)
            verbose('removing host directory')
            rv &= path_remove(self.opts.host_dir)
            verbose('removing license directory')
            rv &= path_remove(self.opts.license_dir)
            verbose('removing staging directory')
            rv &= path_remove(self.opts.staging_dir)
            verbose('removing symbols directory')
            rv &= path_remove(self.opts.symbols_dir)
            verbose('removing target directory')
            rv &= path_remove(self.opts.target_dir)

        return rv

    def _post_processing(
        self,
        env: Mapping[str, object],
    ) -> bool:
        """
        perform post-processing of a release engineering process

        After processing all packages configured for a release engineering
        process, post-processing can be performed as the final stage (if the
        script exists). Typically, a build process will use this stage to
        package any generated results into a "final image".

        Args:
            env: environment settings to apply for processing script

        Returns:
            ``True`` if the post-processing script has executed correctly or no
            post-processing script exists; ``False`` if an error has occurred
            when processing the post-processing script
        """

        # notify extensions that a post-build event has started
        with wd(self.opts.target_dir):
            self.registry.emit(ListenerEvent.POST_BUILD_STARTED, env=env)

        RELENG_POST_BUILD_NAME = 'releng-tool-post-build'
        script_name = os.path.join(self.opts.root_dir, RELENG_POST_BUILD_NAME)
        build_script, postbuild_exists = opt_file(script_name)

        if not postbuild_exists:
            deprecated_posts = [
                'releng-post-build',
                'releng-post',
                'post.py',
            ]

            for deprecated_post in deprecated_posts:
                script_name = os.path.join(self.opts.root_dir, deprecated_post)
                build_script, postbuild_exists = opt_file(
                    script_name, warn_deprecated=False)
                if os.path.isfile(build_script):
                    warn('using deprecated post-processing file "{}" which '
                         'support will be removed next release -- switch '
                         'to "{}.rt"',
                         os.path.basename(build_script),
                         RELENG_POST_BUILD_NAME)
                    break

        if postbuild_exists:
            verbose('performing post-processing (build)...')

            # ensure images directory exists (as the post-processing script will
            # most likely populate it)
            if not mkdir(self.opts.images_dir):
                return False

            if not run_script(build_script, env, subject='post-build'):
                return False

            verbose('post-processing (build) completed')

        # notify extensions that a post-build event has completed
        with wd(self.opts.target_dir):
            self.registry.emit(ListenerEvent.POST_BUILD_FINISHED, env=env)

        return True

    def _post_run_information(
        self,
    ) -> None:
        """
        perform any post-run processing

        Performs any additional steps after a given run. This includes:

        - Generate a `skeleton-target.txt` file capturing the structure of the
           target directory.
        """

        target_path = Path(self.opts.target_dir)
        if not target_path.is_dir():
            return

        def _desc(path: Path) -> str:
            desc = ''

            if path.is_dir():
                desc += '/'

            if path.is_symlink():
                desc += f' -> {path.readlink()}'

            return desc

        target_skeleton = Path(self.opts.out_dir) / 'skeleton-target.txt'
        with target_skeleton.open('w') as f:
            capture_dt = datetime.now().astimezone(UTC).replace(microsecond=0)
            f.write(f'# {capture_dt}\n')
            for p in sorted(target_path.rglob('*')):
                f.write(f'{p.relative_to(target_path).as_posix()}{_desc(p)}\n')

    def _process_file_flags(
        self,
    ) -> bool | None:
        """
        check or configure known file flags

        For all known file flags, see if either respective flag options are set
        and/or configure file flags for which have been explicitly set to be
        enabled.

        Returns:
            ``None`` if the file flags has been processed and the options have
            been updated accordingly; ``True`` if the request to configure file
            flags has completed with no errors; ``False`` if the request to
            configure file flags failed to be performed
        """
        opts = self.opts
        configured = False
        err_flag = False

        # parse and populate development mode configuration
        devmode_changed = bool(opts.devmode)

        devmode_cfg = {}
        if opts.ff_devmode.is_file():
            # if we have an empty file, assume this is an old "file flag"
            # for development mode -- if we are not in a configured
            # development mode, enable it now
            if os.stat(opts.ff_devmode).st_size == 0:
                if not devmode_changed:
                    opts.devmode = True
            else:
                with opts.ff_devmode.open() as f:
                    try:
                        devmode_cfg = json.load(f)
                        if not devmode_changed:
                            opts.devmode = devmode_cfg['mode']
                    except Exception as e:
                        # inform user of error, unless we are overwriting
                        if not devmode_changed:
                            err_flag = True
                            err('''\
failed to parse development mode file

The file used to track `--development` options cannot be read. It is
recommended to remove the file manually and reconfigure the environment
for any desired development configuration.

     File: {}
    Error: {}''', opts.ff_devmode.as_posix(), e)

        if devmode_changed:
            # check if the user is unconfiguring this mode
            if opts.devmode in UNSET_VALUES:
                if self.opts.ff_devmode.exists():
                    path_remove(self.opts.ff_devmode)

                warn('development mode has been unconfigured')
                configured = True
            else:
                devmode_cfg['mode'] = opts.devmode

                try:
                    with opts.ff_devmode.open('w') as f:
                        json.dump(devmode_cfg, f, indent=4)

                        if opts.devmode is True:
                            dms = ''
                        else:
                            dms = f' ({opts.devmode})'

                        success('configured root for development mode' + dms)
                        configured = True
                except Exception as e:
                    err_flag = True
                    err('''\
failed to write development mode file

The file used to track `--development` options cannot be written to.

     File: {}
    Error: {}''', opts.ff_devmode.as_posix(), e)

        # parse and populate local sources configurations
        local_srcs_changed = bool(opts.local_srcs)

        if opts.ff_local_srcs.exists():
            # if we have an empty file, assume this is an old "file flag"
            # local sources configuration
            if os.stat(opts.ff_local_srcs).st_size == 0:
                if GBL_LSRCS not in opts.local_srcs:
                    opts.local_srcs[GBL_LSRCS] = None
            else:
                with opts.ff_local_srcs.open() as f:
                    try:
                        # cache any new local sources configurations, pull in
                        # the configure local sources content and apply any new
                        # configuration to the options
                        new_local_srcs = opts.local_srcs
                        opts.local_srcs = json.load(f)
                        opts.local_srcs.update(new_local_srcs)

                    # if we failed to load the file, assume this is an old
                    # "file flag" local sources configuration
                    except Exception as e:
                        # inform user of error, unless we are overwriting
                        if not local_srcs_changed:
                            err_flag = True
                            err('''\
failed to parse local sources file

The file used to track `--local-sources` options cannot be read. It is
recommended to remove the file manually and reconfigure the environment
for any desired locally sourced packages.

     File: {}
    Error: {}''', opts.ff_local_srcs.as_posix(), e)

        # check if the user is unconfiguring
        if local_srcs_changed:
            local_srcs_unconfigured = False

            # if an unset value is set to the "default" entry, we clear
            # all local-sources settings; as we want a `--local-sources unset`
            # set to be an easy unconfiguration event
            gbl_lsrcs = opts.local_srcs.get(GBL_LSRCS)
            if gbl_lsrcs in UNSET_VALUES:
                opts.local_srcs.clear()
                local_srcs_unconfigured = True
            else:
                for key in list(opts.local_srcs.keys()):
                    if opts.local_srcs[key] in UNSET_VALUES:
                        del opts.local_srcs[key]
                        local_srcs_unconfigured = True

            if local_srcs_unconfigured and not opts.local_srcs:
                if self.opts.ff_local_srcs.exists():
                    path_remove(self.opts.ff_local_srcs)

                warn('local-sources mode has been unconfigured')
                configured = True
                local_srcs_changed = False

        if local_srcs_changed:
            try:
                with opts.ff_local_srcs.open('w') as f:
                    json.dump(opts.local_srcs, f, indent=4)

                    log('[local sources configuration]')
                    for key, val in sorted(opts.local_srcs.items()):
                        if not val:
                            val = '<parent>' if key == GBL_LSRCS else '<unset>'
                        else:
                            val = Path(val).as_posix()

                        entry = val
                        if key != GBL_LSRCS and not os.path.exists(val):
                            entry += warn_wrap('  (path does not exist)')

                        log(' {}: {}', key, entry)

                    success('configured root for local-sources mode')
                    configured = True
            except Exception as e:
                err_flag = True
                err('''\
failed to write local sources file

The file used to track `--local-sources` options cannot be written to.

     File: {}
    Error: {}''', opts.ff_local_srcs.as_posix(), e)

        if err_flag:
            return False

        if configured:
            return True

        return None
