# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from pathlib import Path
from releng_tool.engine.bootstrap import BOOTSTRAP_SCRIPT
from releng_tool.engine.post import POST_SCRIPT
from releng_tool.engine.script.build import BUILD_SCRIPT
from releng_tool.engine.script.configure import CONFIGURE_SCRIPT
from releng_tool.engine.script.install import INSTALL_SCRIPT
from releng_tool.util.io_opt_file import opt_file


def is_defless_package(
    pkg_def_dir: Path,
    name: str,
) -> bool:
    """
    determine if the provided package is considered a package

    The existence of a package's definition script is the main indication
    that a package exists. However, there is support for considering a
    folder as a package without a package definition script if other
    package scripts exist (e.g. a bootstrap, configuration, etc. script).
    This method will check for various package stage scripts based on
    the path of an expected package definition script. If any stage
    script exists, this call will return ``True``.

    Args:
        pkg_def_dir: the package definition directory
        name: the name of the package

    Returns:
        returns whether the script reference is considered a package
    """

    package_hints = [
        BOOTSTRAP_SCRIPT,
        BUILD_SCRIPT,
        CONFIGURE_SCRIPT,
        INSTALL_SCRIPT,
        POST_SCRIPT,
    ]

    hint_script_exists = False
    for package_hint in package_hints:
        hint_script = pkg_def_dir / f'{name}-{package_hint}'
        _, hint_script_exists = opt_file(str(hint_script), warn_deprecated=False)
        if hint_script_exists:
            break

    return hint_script_exists
