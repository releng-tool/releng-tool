# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from __future__ import annotations
from pathlib import Path
from releng_tool.defs import PackageType
from releng_tool.engine.cargo import CARGO_MANIFEST
from releng_tool.packages.package import RelengPackage
from releng_tool.tool.cargo import CARGO
from releng_tool.util.io_execute import TextOrPath
from releng_tool.util.log import debug
from releng_tool.util.log import err
from releng_tool.util.log import note
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from releng_tool.engine import RelengEngine


def stage(
    _engine: RelengEngine,
    pkg: RelengPackage,
) -> bool:
    """
    handles the fetching (post) stage for a package

    With a provided engine and package instance, the fetching (post) stage
    will be processed.

    Args:
        engine: the engine
        pkg: the package being fetched

    Returns:
        ``True`` if the fetching stage is completed; ``False`` otherwise
    """
    assert pkg.type
    name = pkg.name
    debug('process fetch (post) stage: ' + name)

    if pkg.build_subdir:
        build_dir = pkg.build_subdir
    else:
        build_dir = pkg.build_dir

    # for cargo projects, vendor fetch any dependencies
    if pkg.type == PackageType.CARGO:
        note('fetching (post; cargo) {}...', name)

        if not CARGO.exists():
            err('unable to post-fetch package; cargo is not installed')
            return False

        cmf = Path(build_dir) / CARGO_MANIFEST

        cargo_args: list[TextOrPath] = [
            'vendor',
            '$CACHE_DIR/.cargo-vendor',
            # provide an explicit cargo path (to prevent cargo from searching)
            '--manifest-path', cmf,
            # this is a shared cargo vendor path
            '--no-delete',
            # version cached dependencies (to prevent conflicts)
            '--versioned-dirs',
        ]
        cargo_args.extend(pkg.cargo_depargs)

        if not CARGO.execute(cargo_args, cwd=build_dir):
            err('failed to vendor-fetch cargo project: {}', name)
            return False

    return True
