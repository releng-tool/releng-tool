# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from __future__ import annotations
from releng_tool.util.log import verbose
from typing import Any
from typing import TYPE_CHECKING
import json
import os

if TYPE_CHECKING:
    from releng_tool.sbom import SbomManager


def generate_json(
    sbom: SbomManager,
    cache: dict[str, Any],
) -> None:
    """
    generate a JSON format sbom file

    Compiles a JSON-formatted software build-of-materials document based
    on the cache information populated from a releng-tool project.

    Args:
        sbom: sbom manager instance
        cache: the sbom cache
    """

    verbose('writing sbom (json)')
    sbom_file = os.path.join(sbom.opts.out_dir, 'sbom.json')
    with open(sbom_file, 'w') as f:
        json.dump(cache, f, indent=4)

    sbom.generated.append(sbom_file)
