# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from __future__ import annotations
from pathlib import Path
from releng_tool.api import RelengExtractOptions
from releng_tool.defs import VcsType
from releng_tool.extract.archive import extract as extract_archive
from releng_tool.extract.git import extract as extract_git
from releng_tool.extract.mercurial import extract as extract_mercurial
from releng_tool.packages.package import RelengPackage
from releng_tool.util.api import replicate_package_attribs
from releng_tool.util.hash import HashResult
from releng_tool.util.hash import verify as verify_hashes
from releng_tool.util.io_remove import path_remove
from releng_tool.util.io_temp_dir import temp_dir
from releng_tool.util.io_wd import wd
from releng_tool.util.log import debug
from releng_tool.util.log import err
from releng_tool.util.log import note
from releng_tool.util.log import verbose
from releng_tool.util.log import warn
from releng_tool.util.path import P
from typing import TYPE_CHECKING
import os
import shutil

if TYPE_CHECKING:
    from releng_tool.engine import RelengEngine


def stage(
    engine: RelengEngine,
    pkg: RelengPackage,
) -> bool:
    """
    handles the extraction stage for a package

    With a provided engine and package instance, the extraction stage will be
    processed.

    Args:
        engine: the engine
        pkg: the package being extracted

    Returns:
        ``True`` if the extraction stage is completed; ``False`` otherwise
    """

    # none/local-vcs-type packages do not need to extract
    if pkg.vcs_type in (VcsType.LOCAL, VcsType.NONE):
        return True

    # packages flagged for local sources do not have an extraction stage
    if pkg.local_srcs:
        return True

    # skip packages flagged not to extract
    if pkg.no_extraction:
        return True

    note('extracting {}...', pkg.name)

    if os.path.exists(pkg.build_dir):
        warn('build directory exists before extraction; removing')

        if not path_remove(pkg.build_dir):
            err('unable to cleanup build directory: ' + pkg.build_dir)
            return False

    # prepare and step into the a newly created working directory
    #
    # An extractor will take the contents of an archive, cache directory or
    # other fetched content and populate the "work" directory. On successful
    # extraction (or moving resources), the work directory will be moved to the
    # package's respective build directory.
    out_dir = engine.opts.out_dir
    with temp_dir(out_dir) as work_dir:
        with wd(work_dir):
            # prepare extract options
            extract_opts = RelengExtractOptions(
                cache_dir=P(pkg.cache_dir),
                cache_file=P(pkg.cache_file),
                def_dir=P(pkg.def_dir),
                ext=pkg.ext_modifiers,
                name=pkg.name,
                revision=pkg.revision,
                strip_count=pkg.strip_count,
                version=pkg.version,
                work_dir=P(work_dir),
            )
            replicate_package_attribs(extract_opts, pkg)
            extract_opts._extract_override = (  # type: ignore[attr-defined]
                engine.opts.extract_override
            )
            extract_opts._quirks = engine.opts.quirks  # type: ignore[attr-defined]

            extract_types = engine.registry.extract_types
            custom_extract_type = None
            if pkg.extract_type in extract_types:
                custom_extract_type = pkg.extract_type
            elif pkg.vcs_type in extract_types:
                custom_extract_type = pkg.vcs_type

            extracter = None
            hash_exclude = []
            if custom_extract_type:
                def _(
                    opts: RelengExtractOptions,
                ) -> bool:
                    return extract_types[custom_extract_type].extract(
                        custom_extract_type,
                        opts,
                    )
                extracter = _
            elif pkg.vcs_type == VcsType.GIT:
                extracter = extract_git
            elif pkg.vcs_type == VcsType.HG:
                extracter = extract_mercurial
            elif os.path.isfile(pkg.cache_file):
                cache_basename = os.path.basename(pkg.cache_file)
                hash_exclude.append(cache_basename)
                extracter = extract_archive

            if not extracter:
                err('extract type is not implemented: {}', pkg.vcs_type)
                return False

            # perform the extract request
            extracted = extracter(extract_opts)
            if not extracted:
                return False

            result = verify_hashes(pkg.hash_file, Path(work_dir),
                exclude=hash_exclude, relaxed=pkg.hash_relaxed)
            if result == HashResult.VERIFIED:
                pass
            elif result == HashResult.BAD_PATH:
                if not pkg.is_internal:
                    warn('missing hash file for package: ' + pkg.name)
            elif result == HashResult.EMPTY:
                if not pkg.is_internal:
                    verbose('hash file for package is empty: ' + pkg.name)
            elif result in (HashResult.MISMATCH, HashResult.MISSING_LISTED):
                if not pkg.hash_relaxed:
                    return False
            elif result in (HashResult.BAD_FORMAT, HashResult.UNSUPPORTED):
                return False
            else:
                err('invalid extract operation (internal error; '
                    'hash-check failure: {})', result)
                return False

        debug('extraction successful; moving sources into package output '
            'directory: ' + pkg.build_dir)
        shutil.move(work_dir, pkg.build_dir)

    return True
