# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from pathlib import Path
from releng_tool.exceptions import RelengToolSilentException
from releng_tool.tool import RelengTool
import configparser


#: executable used to run git commands
GIT_COMMAND = 'git'

#: list of environment keys to filter from a environment dictionary
GIT_SANITIZE_ENV_KEYS = [
    # disable repository location overrides
    'GIT_ALTERNATE_OBJECT_DIRECTORIES',
    'GIT_DIR',
    'GIT_INDEX_FILE',
    'GIT_OBJECT_DIRECTORY',
    'GIT_WORK_TREE',
    # remove the possibility for authenticated prompts
    'GIT_ASKPASS',
    'SSH_ASKPASS',
    # misc
    'GIT_FLUSH',
    'GIT_TEMPLATE_DIR',
    # perforce-related options
    'P4AUDIT',
    'P4CLIENT',
    'P4CLIENTPATH',
    'P4CONFIG',
    'P4PORT',
    'P4PASSWD',
]

#: dictionary of environment entries append to the environment dictionary
GIT_EXTEND_ENV = {
    # disable all advice messages
    'GIT_ADVICE': '0',
    # prevent the terminal prompt for ssh clones from being shown
    'GIT_SSH_COMMAND': 'ssh -oBatchMode=yes -oLogLevel=error',
    # prevent the terminal prompt from being shown
    'GIT_TERMINAL_PROMPT': '0',
}


class GitTool(RelengTool):
    """
    git host tool

    Provides addition helper methods for git-based tool interaction.
    """

    def is_valid_submodule_path(
        self,
        base_dir: Path,
        submodule_path: str,
    ) -> bool:
        """
        validate a submodule path

        Returns whether a submodule path is sane. Checks for traversal and
        other issues.

        Args:
            base_dir: the base folder to hold the submodule content
            submodule_path: the target submodule path

        Returns:
            whether the submodule path is valid
        """

        try:
            resolved_base_dir = base_dir.resolve()
            submodule_dir = (base_dir / submodule_path).resolve()
        except (OSError, ValueError):
            return False

        # ensure submodule path does not traverse outside of the base directory
        if not submodule_dir.is_relative_to(resolved_base_dir):
            return False

        # restrict if the submodule resolves to a path that matches the base
        # directory (inside the main paCkage)
        if submodule_dir == resolved_base_dir:
            return False

        # never permit a submodule path that may attempt to manipulate a
        # .git repository configuration; this is non-trivial to help deal
        # with Windows NTFS streams and Windows 8.1 short names
        return not any(
            (cleaned := part.split(':', 1)[0].rstrip('. ').lower()) == '.git'
            or cleaned.startswith('git~')
            for part in submodule_dir.relative_to(resolved_base_dir).parts
        )

    def parse_cfg_file(
        self,
        target: Path,
    ) -> configparser.ConfigParser | None:
        """
        parse the raw configuration of a git configuration

        Returns a prepared configuration parser based of a Git configuration
        file provided. In the event that the file cannot be parsed, this call
        will return a ``None`` value.

        Args:
            target: the file to parse

        Returns:
            the parser; ``None`` when a parsing error is detected
        """

        data = target.read_text(encoding='utf_8')

        return self.parse_cfg_str(data)

    def parse_cfg_str(
        self,
        value: str,
    ) -> configparser.ConfigParser | None:
        """
        return a configuration parser for a provided git configuration string

        Returns a prepared configuration parser based of a Git configuration
        value provided. In the event that the value cannot be parsed, this call
        will return a ``None`` value.

        Args:
            value: the value to parse

        Returns:
            the parser; ``None`` when a parsing error is detected
        """

        cfg = configparser.ConfigParser(allow_no_value=True)
        try:
            cfg.read_string(value)
        except configparser.Error:
            return None

        return cfg

#: git host tool helper
GIT = GitTool(GIT_COMMAND,
    env_sanitize=GIT_SANITIZE_ENV_KEYS, env_include=GIT_EXTEND_ENV)


class RelengToolUnexpectedGitSubmoduleError(RelengToolSilentException):
    """
    exception when detecting an unexpected issue when processing a submodule
    """
