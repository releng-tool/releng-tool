# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from pathlib import Path
from releng_tool.opts import RelengEngineOptions
from releng_tool.util.io_mkdir import mkdir
from releng_tool.util.log import err
from releng_tool.util.log import log
from releng_tool.util.log import verbose
from releng_tool.util.log import warn


def initialize_sample(
    opts: RelengEngineOptions,
) -> bool:
    """
    initialize a sample project

    Generates a sample provided in the root directory to help new users or new
    project get started.

    Args:
        opts: options for this run

    Returns:
        ``True`` if the sample project could be initialized; ``False`` if an
        issue has occurred generating the sample project
    """

    root_dir = Path(opts.root_dir)

    if not mkdir(root_dir):
        return False

    if any(root_dir.iterdir()):
        err('unable to initialize sample project in non-empty directory')
        return False

    sample_dir = root_dir / 'package' / 'sample'

    success = True
    if mkdir(sample_dir):
        # sample package
        sample_defs = sample_dir / 'sample.rt'
        try:
            with sample_defs.open('w') as f:
                f.write('''\
# SPDX-License-Identifier: YOUR_LICENSE
# Copyright YOUR_COPYRIGHT

#SAMPLE_LICENSE = '<license name>'
#SAMPLE_LICENSE_FILES = '<license file>'
#SAMPLE_NEEDS = []
#SAMPLE_SITE = '<location for sources>'
#SAMPLE_TYPE = '<package-type>'
#SAMPLE_VERSION = '<package-version>'
''')

            verbose('written sample package definition')
        except OSError as e:
            err('unable to generate a sample.rt file')
            verbose(str(e))
            success = False
    else:
        success = False

    # .gitignore  (assumption)
    try:
        project_gitignore = root_dir / '.gitignore'
        with project_gitignore.open('w') as f:
            f.write('''\
# releng-tool
/cache/
/dl/
/output/
.releng-flag-*
''')

        verbose('written .gitignore file')
    except OSError as e:
        err('unable to generate a .gitignore file')
        verbose(str(e))
        success = False

    # releng-tool project configuration
    try:
        project_defs = root_dir / 'releng-tool.rt'
        with project_defs.open('w') as f:
            f.write('''\
# SPDX-License-Identifier: YOUR_LICENSE
# Copyright YOUR_COPYRIGHT

releng_config(
    packages=[
        'sample',
    ],
)
''')

        verbose('written releng-tool.rt file')
    except OSError as e:
        err('unable to generate a releng-tool.rt file')
        verbose(str(e))
        success = False

    if success:
        log('initialized empty releng-tool project')
    else:
        warn('partially initialized a releng-tool project')

    return success
