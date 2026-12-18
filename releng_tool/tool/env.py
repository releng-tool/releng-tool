# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from releng_tool.tool.cargo import CARGO_PRE_SANITIZE_ENV_KEYS
from releng_tool.tool.cmake import CMAKE_PRE_SANITIZE_ENV_KEYS
from releng_tool.tool.xmake import XMAKE_PRE_SANITIZE_ENV_KEYS
import re


#: list of environment key patterns to filter at the start to releng-tool
RELENG_TOOL_SANITIZE_ENV_KEYS = re.compile(
    '|'.join(
        f'(?:{pattern})'
        for pattern in (
            *CARGO_PRE_SANITIZE_ENV_KEYS,
            *CMAKE_PRE_SANITIZE_ENV_KEYS,
            *XMAKE_PRE_SANITIZE_ENV_KEYS,
        )
    ),
)
