# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from collections.abc import Iterable
from collections.abc import Mapping
from collections.abc import Sequence
from pathlib import Path
from releng_tool.util.io_execute import _execute
from releng_tool.util.io_execute import execute
from releng_tool.util.log import debug
from releng_tool.util.log import err
from releng_tool.util.log import verbose
from releng_tool.util.string import expand
from releng_tool.util.string import is_sequence_not_string
from typing import ClassVar
import os
import re


class RelengTool:
    """
    a host tool

    Provides a series of host tools methods to assist in validating the
    existence of a host tool as well as the execution of a host tool.

    Attributes:
        detected: tracking whether or not a tool is available on the host system

    Args:
        tool: the file name of the tool
        env_include: environment variables to always include
        env_sanitize: environment variables to sanitize
        exists_args: argument value to check for existence (no-op)
    """
    detected: ClassVar[dict[Path, bool]] = {}

    def __init__(
        self,
        tool: str,
        *,
        env_include: Mapping[str, str] | None = None,
        env_sanitize: list[str] | None = None,
        exists_args: list[str] | None = None,
    ) -> None:
        self.include = env_include
        self.sanitize = env_sanitize

        # allow a system to override a host tool path
        override_tool_key = 'RELENG_' + re.sub(r'[^A-Z0-9]', '', tool.upper())
        self.tool = Path(os.environ.get(override_tool_key, tool))

        if exists_args is not None:
            self.exists_args = exists_args
        else:
            self.exists_args = ['--version']

    def execute(
        self,
        args: str | os.PathLike[str] | Sequence[str | os.PathLike[str]],
        *,
        capture: list[str] | None = None,
        cwd: str | bytes | os.PathLike | None = None,
        env: Mapping[str, str | os.PathLike[str]] | None = None,
        quiet: bool | None = None,
    ) -> bool:
        """
        execute the host tool with the provided arguments (if any)

        Runs the host tool described by ``args`` until completion.

        Args:
            args: the list of arguments for the tool
            capture: list to capture output into
            cwd: working directory to use
            env: environment variables to include
            quiet: whether or not to suppress output

        Returns:
            ``True`` if the execution has completed with no error; ``False`` if
            the execution has failed
        """

        rv = self._execute(
            args=args,
            cwd=cwd,
            quiet=quiet,
            env=env,
            capture=capture,
        )
        return (rv == 0)

    def execute_rv(
        self,
        *args: str | os.PathLike[str],
        cwd: str | bytes | os.PathLike | None = None,
        env: Mapping[str, str | os.PathLike[str]] | None = None,
    ) -> tuple[int, str]:
        """
        execute the host tool with the provided arguments (if any)

        Runs the host tool described by ``args`` until completion.

        Args:
            args: arguments to add to the command
            cwd: working directory to use
            env: environment variables to include

        Returns:
            the return code of the execution request
        """

        out: list[str] = []
        rv = self._execute(
            list(args),
            cwd=cwd,
            env=env,
            capture=out,
            quiet=True,
        )
        return rv, '\n'.join(out)

    def _execute(
        self,
        args: str | os.PathLike[str] | Sequence[str | os.PathLike[str]],
        *,
        capture: list[str] | None = None,
        cwd: str | bytes | os.PathLike | None = None,
        env: Mapping[str, str | os.PathLike[str]] | None = None,
        quiet: bool | None = None,
    ) -> int:
        """
        execute the host tool with the provided arguments (if any)

        Runs the host tool described by ``args`` until completion.

        Args:
            args: the list of arguments for the tool
            capture: list to capture output into
            cwd: working directory to use
            env: environment variables to include
            quiet: whether or not to suppress output

        Returns:
            the return code of the execution request
        """
        if not self.exists():
            return 1

        if args and not is_sequence_not_string(args):
            err('invalid argument type provided into execute (should be list): '
                + str(args))
            return 1

        final_env: dict[str, str | os.PathLike[str]] | None = None
        if self.include or self.sanitize or env:
            final_env = dict(os.environ)
            if self.sanitize:
                for key in self.sanitize:
                    final_env.pop(key, None)
            if self.include:
                final_env.update(self.include)
            if env:
                final_env.update(env)

        final_env = expand(final_env)

        final_args: list[str | os.PathLike[str]] = list(self._invoked_tool())
        if args:
            if isinstance(args, Iterable) and not isinstance(args, (str, bytes)):
                final_args.extend(args)
            else:
                final_args.append(args)

        return _execute(
            final_args,
            cwd=cwd,
            env=final_env,
            quiet=quiet,
            critical=False,
            capture=capture,
        )

    def _invoked_tool(
        self,
    ) -> list[str]:
        """
        returns the tool arguments to be invoked

        Provides the arguments used to invoke the tool for an execution
        request. This is typically the executable's name/path; however,
        in some scenarios, a tool may override how a tool is invoked.

        Returns:
            tool arguments to invoke
        """
        return [str(self.tool)]

    def exists(
        self,
    ) -> bool:
        """
        return whether or not the host tool exists

        Returns whether or not the tool is available on the host for use.

        Returns:
            ``True``, if the tool exists; ``False`` otherwise
        """
        if self.tool in RelengTool.detected:
            return RelengTool.detected[self.tool]

        exist_args = [str(self.tool), *self.exists_args]
        output: list[str] = []
        found = execute(
            exist_args,
            capture=output,
            critical=False,
            env_update=self.include,
        )
        output_str = ' '.join(x for x in output if x.strip())
        if output_str:
            debug(output_str)

        if found:
            RelengTool.detected[self.tool] = True
            verbose(f'{self.tool} tool is detected on this system')
        else:
            verbose(f'{self.tool} tool is not detected on this system')
            RelengTool.detected[self.tool] = False

        return RelengTool.detected[self.tool]
