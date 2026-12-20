# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from releng_tool.defs import Rpk
from releng_tool.lint import LintState
from releng_tool.lint import lint_setup
from releng_tool.packages import pkg_key
from releng_tool.packages.package import RelengPackage
from releng_tool.defs import PackageType
import ast


@lint_setup(code=110, ver=[2, 9])
def rt110(
    state: LintState,
    pkg: RelengPackage,
    nodes: list[ast.AST],
) -> None:
    """
    linting python-only configurations

    Args:
        state: the linting state
        pkg: the active package
        node: node being processed
    """

    # before checking for conditional ways the type would be set, perform
    # the simple check with the package instance
    if pkg.type == PackageType.PYTHON:
        return

    type_key = pkg_key(pkg.name, Rpk.TYPE)

    # first, ensure we have no scenario where python is the target type
    for node in nodes:
        if not isinstance(node, ast.Assign):
            continue

        for target in node.targets:
            if isinstance(target, ast.Name) and target.id == type_key:
                if isinstance(node.value, ast.Constant):
                    if node.value.value == PackageType.PYTHON:
                        return

    # confirmed no python type -- check for any type-specific configs
    msg = 'unexpected key for non-python package'
    key_checks = [
        pkg_key(pkg.name, Rpk.PYTHON_DIST_PATH),
        pkg_key(pkg.name, Rpk.PYTHON_INSTALLER_INTERPRETER),
        pkg_key(pkg.name, Rpk.PYTHON_INSTALLER_LAUNCHER_KIND),
        pkg_key(pkg.name, Rpk.PYTHON_INSTALLER_SCHEME),
        pkg_key(pkg.name, Rpk.PYTHON_INTERPRETER),
        pkg_key(pkg.name, Rpk.PYTHON_SETUP_TYPE),
    ]

    for node in nodes:
        if not isinstance(node, ast.Assign):
            continue

        for target in node.targets:
            if isinstance(target, ast.Name):
                for key_check in key_checks:
                    if target.id == key_check:
                        state.report(
                            pkg.def_file, node,
                            f'{msg}: {key_check}',
                        )
                        break
