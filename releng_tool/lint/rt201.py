# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from releng_tool.defs import DEFAULT_CMAKE_BUILD_TYPE
from releng_tool.defs import DEFAULT_MESON_BUILD_TYPE
from releng_tool.lint import LintState
from releng_tool.lint import lint_setup
from releng_tool.opts import RelengEngineOptions
import ast


@lint_setup(code=201, ver=[5, 0])
def rt201(
    state: LintState,
    opts: RelengEngineOptions,
    nodes: list[ast.AST],
) -> None:
    """
    linting project configuration for setting explicit options matching default

    Args:
        state: the linting state
        opts: the engine options
        nodes: nodes being processed
    """

    defaults: dict[str, object] = {
        'default_internal': False,
        'default_cmake_build_type': DEFAULT_CMAKE_BUILD_TYPE,
        'default_meson_build_type': DEFAULT_MESON_BUILD_TYPE,
        'network_isolation': False,
        'vsdevcmd': False,
    }

    releng_config_nodes = (
        node for node in nodes
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == 'releng_config'
    )

    for node in releng_config_nodes:
        for kw in node.keywords:
            if kw.arg not in defaults or not isinstance(kw.value, ast.Constant):
                continue

            default_value = defaults.get(kw.arg)
            if default_value == kw.value.value:
                state.report(
                    opts.conf_point, kw,
                    'redundant configuration in releng_config; '
                   f'`{kw.arg}` is already default `{default_value!r}`',
                )
