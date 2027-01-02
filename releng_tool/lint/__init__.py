# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from __future__ import annotations
from collections.abc import Callable
from collections.abc import Iterator
from io import StringIO
from pathlib import Path
from releng_tool.defs import Rpk
from releng_tool.opts import RelengEngineOptions
from releng_tool.packages import pkg_key
from releng_tool.packages.package import RelengPackage
from releng_tool.util.log import debug
from releng_tool.util.log import is_colorized
from releng_tool.util.log import log
from releng_tool.util.log import success
from typing import Concatenate
from typing import ParamSpec
from typing import TypeVar
import ast
import tokenize


P = ParamSpec('P')
R = TypeVar('R')


class LintState:
    def __init__(
        self,
        lint_max_version: list[int] | None,
    ) -> None:
        """
        track the state of a lint event

        Args:
            lint_max_version: limited lint entries introduced at a version

        Attributes:
            active_identifier: active lint identifier being processed
            pkgkey_suffixes: populated list of all package key suffixes
            pkgkey_opts: cached possible package keys
            issue_count: total number of issues detected
        """

        self.active_identifier = 0
        self.lint_max_version = lint_max_version

        # populate package key suffixes
        self.pkgkey_suffixes = tuple(
            f'_{v}' for k, v in Rpk.__dict__.items() if not k.startswith('_')
        )

        # cache of package keys
        self.pkgkey_opts: dict[RelengPackage, set[str]] = {}

        # track total issues detected
        self.issue_count = 0

    def report(
        self,
        path: str | Path,
        node: ast.expr | ast.keyword | ast.stmt,
        msg: str,
        *,
        code: int = 0,
        extra: str = '',
    ) -> None:
        """
        report a linter issue

        Helps format and print a linter message to a user.

        Args:
            code: the specific lint code
            path: the path of the error
            node: the node related to this report
            msg: the message to print
            extra (optional): extra text to append
        """

        code_prefix = '\033[1;31m' if is_colorized() else ''
        code_suffix = '\033[0m' if is_colorized() else ''
        reported_path = Path(path).as_posix()

        if not code:
            code = self.active_identifier

        log(f'''\
{code_prefix}RT{code:03d}{code_suffix} {msg}
  --> {reported_path}:{node.lineno}:{node.col_offset}
{extra}''')

        # increment the detected issue event
        self.issue_count += 1

    def finalize(
        self,
    ) -> bool:
        """
        finalize the linting event

        This call finalizes the linting event by reporting to a user the
        success/fail state.

        Returns:
            whether any issues were detected
        """

        # if we have no issues, report a success state
        if self.issue_count == 0:
            success('no detected issues')
            debug('... but who knows what was missed')
        elif self.issue_count == 1:
            log('Found 1 error.')
        else:
            log(f'Found {self.issue_count} errors.')

        return self.issue_count == 0


def lint(
    opts: RelengEngineOptions,
    pkgs: list[RelengPackage],
) -> bool:
    """
    request to lint project/package and output information to the output stream

    Provides a development helper to attempt to lint the project's or an
    individual package's configuration for quality issues. For any issues
    detected, this information will be provided to the output stream.

    Args:
        opts: runtime options
        pkgs: the package names to print

    Returns:
        ``True`` if no linting issues; ``False`` otherwise
    """

    # ruff: noqa: PLC0415
    from releng_tool.lint.rt100 import rt100
    from releng_tool.lint.rt101 import rt101
    from releng_tool.lint.rt102 import rt102
    from releng_tool.lint.rt103 import rt103
    from releng_tool.lint.rt104 import rt104
    from releng_tool.lint.rt105 import rt105
    from releng_tool.lint.rt106 import rt106
    from releng_tool.lint.rt107 import rt107
    from releng_tool.lint.rt108 import rt108
    from releng_tool.lint.rt109 import rt109
    from releng_tool.lint.rt110 import rt110
    from releng_tool.lint.rt111 import rt111
    from releng_tool.lint.rt112 import rt112
    from releng_tool.lint.rt113 import rt113
    from releng_tool.lint.rt114 import rt114
    from releng_tool.lint.rt115 import rt115
    from releng_tool.lint.rt116 import rt116
    from releng_tool.lint.rt200 import rt200
    from releng_tool.lint.rt201 import rt201
    from releng_tool.lint.rt300 import rt300

    state = LintState(opts.lint_max_version)

    conf_point = Path(opts.conf_point)
    conf_nodes = list(process_nodes(conf_point))
    rt200(state, opts, conf_nodes)
    rt201(state, opts, conf_nodes)
    rt300(state, conf_point, conf_nodes)

    for pkg in pkgs:
        # ignore defless packages
        if not pkg.def_file.is_file():
            continue

        debug(f'linting file: {pkg.def_file}')

        # compile a list of supported package options
        state.pkgkey_opts[pkg] = set()
        for k, v in sorted(Rpk.__dict__.items()):
            if k.startswith('_'):
                continue
            state.pkgkey_opts[pkg].add(pkg_key(pkg.name, v))

        nodes = list(process_nodes(pkg.def_file))
        for node in nodes:
            rt100(state, pkg, node)
            rt101(state, opts, pkg, node)

        rt102(state, pkg, nodes)
        rt103(state, pkg, nodes)
        rt104(state, pkg, nodes)
        rt105(state, pkg, nodes)
        rt106(state, pkg, nodes)
        rt107(state, pkg, nodes)
        rt108(state, pkg, nodes)
        rt109(state, pkg, nodes)
        rt110(state, pkg, nodes)
        rt111(state, pkg, nodes)
        rt112(state, pkg, nodes)
        rt113(state, pkg, nodes)
        rt114(state, pkg, nodes)
        rt115(state, pkg, nodes)
        rt116(state, pkg, nodes)
        rt300(state, pkg.def_file, nodes)

    return state.finalize()


def process_nodes(
    path: Path,
) -> Iterator[ast.AST]:
    """
    process nodes from a file

    Process and return detected nodes found in the file. Nodes detected to
    be flagged for noqa are ignored and skipped over.

    Args:
        path: the file to process

    Returns:
        a detected nodes
    """

    lines_to_ignore = compile_lines_to_ignore(path)

    with path.open() as f:
        contents = f.read()

        tree = ast.parse(contents)
        for node in ast.walk(tree):
            if isinstance(node, (ast.expr, ast.stmt)):
                # ignore line if noqa is set
                if node.lineno in lines_to_ignore:
                    continue

            yield node


def compile_lines_to_ignore(
    path: Path,
) -> set[int]:
    """
    compile lines of a file to ignore

    Process a file for known lines that should be ignored from linting checks.
    This call scans for comments that include a ``noqa`` hint and return all
    known lines in a set.

    Args:
        path: the file to process

    Returns:
        set of lines to ignore
    """

    lines_to_ignore: set[int] = set()

    with path.open() as f:
        def_contents = f.read()

        # populate any noqa line entries if a user wants to ignore a
        # linting rule
        readline_call = StringIO(def_contents).readline
        try:
            for tkn in tokenize.generate_tokens(readline_call):
                if tkn.type == tokenize.COMMENT and 'noqa' in tkn.string:
                    lines_to_ignore.add(tkn.start[0])
        except tokenize.TokenError:
            pass

    return lines_to_ignore


def lint_setup(
    code: int,
    ver: list[int],
) -> Callable[
    [Callable[Concatenate[LintState, P], R]],
    Callable[Concatenate[LintState, P], R | None],
]:
    """
    setup a lint check

    A decorator used to prepare a lint check. Helps register the version the
    lint check should be enabled in as well as the lint code the check maps
    to.

    Args:
        code: the lint code
        ver: the version to enable this check

    Returns:
        the wrapped lint function
    """

    def decorator(
        func: Callable[Concatenate[LintState, P], R],
    ) -> Callable[Concatenate[LintState, P], R | None]:
        def wrapper(
            state: LintState,
            *args: P.args,
            **kwargs: P.kwargs,
        ) -> R | None:
            if state.lint_max_version and state.lint_max_version < ver:
                return None

            state.active_identifier = code
            try:
                return func(state, *args, **kwargs)
            finally:
                state.active_identifier = 0
        return wrapper
    return decorator
