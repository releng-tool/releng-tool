# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from pathlib import Path
from releng_tool import __version__ as releng_version
from releng_tool.apimode import API_STATE
from releng_tool.defs import GBL_LSRCS
from releng_tool.opts import RelengEngineOptions
from releng_tool.util.log import log
from releng_tool.util.log import warn_wrap
import sys


def output_state(
    opts: RelengEngineOptions,
) -> None:
    """
    output the state of an active releng-tool configuration

    Provides information about the current state of a running releng-tool
    context, giving users information of what modes are active and more.

    Args:
        opts: runtime options
    """

    base_dir = Path(__file__).parent.as_posix()
    root_dir = Path(opts.root_dir).as_posix()

    log('releng-tool {}', releng_version)
    log('Python {}', sys.version)
    log('Tool: {}', base_dir)
    log('Root: {}', root_dir)

    api_data = API_STATE['state'].fetch()
    api_data['python'] = sys.version
    api_data['root'] = root_dir
    api_data['tool'] = base_dir

    if opts.devmode:
        if opts.devmode is True:
            postfix = ''
        else:
            postfix = f' ({opts.devmode})'
        log('Development mode: Enabled' + postfix)
        log(' (invoke `releng-tool --development unset` to unconfigure)')
        api_data['devmode'] = opts.devmode
    else:
        log('Development mode: Disabled')
        api_data['devmode'] = False

    if opts.local_srcs:
        log('Local-sources mode: Enabled')
        api_localsrcs = api_data['localsrcs'].fetch()

        for key, val in sorted(opts.local_srcs.items()):
            if not val:
                val = '<parent>' if key == GBL_LSRCS else '<unset>'
            else:
                val = Path(val).as_posix()

            entry = val
            if key != GBL_LSRCS and not Path(val).exists():
                entry += warn_wrap('  (path does not exist)')

            log(' {}: {}', key, entry)
            api_localsrcs[key] = val

        log(' (invoke `releng-tool --local-sources unset` to unconfigure)')
    else:
        log('Local-sources mode: Disabled')
        api_data['localsrcs'] = False
