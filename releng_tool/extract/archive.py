# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from collections.abc import Iterable
from collections.abc import Iterator
from releng_tool.api import RelengExtractOptions
from releng_tool.exceptions import RelengToolException
from releng_tool.tool.tar import TAR
from releng_tool.util.io import interpret_stem_extension
from releng_tool.util.io_execute import execute
from releng_tool.util.io_mkdir import mkdir
from releng_tool.util.log import debug
from releng_tool.util.log import err
from releng_tool.util.log import log
from releng_tool.util.log import warn
from zipfile import ZipFile
import os
import shutil
import tarfile

#: list of (most-likely) supported tar extraction extensions
TAR_SUPPORTED = (
    'tar',
    'tb2',
    'tbz2',
    'tgz',
)


def extract(
    opts: RelengExtractOptions,
) -> bool:
    """
    support extraction of an archive into a build directory

    With provided extraction options, the extraction stage will be processed.
    The archive's extension will be used in attempt to finding a matching
    tool/implementation which can be used to extract the contents of the
    file. In the event that the method of extraction cannot be determined,
    it will be assumed that the file is in fact not extractable. Files which
    are not extracted are just copied into the build directly (e.g. single
    resource files).

    Args:
        opts: the extraction options

    Returns:
        ``True`` if the extraction stage is completed; ``False`` otherwise
    """

    cache_file = opts.cache_file
    strip_count = opts.strip_count
    work_dir = opts.work_dir

    __, cache_ext = interpret_stem_extension(cache_file.name)
    resolved_wd = work_dir.resolve()

    is_extractable = False
    if cache_ext:
        cache_ext = cache_ext.lower()

        # if the user defines a tool override for this extension type, use
        # whatever the user wants to use (passing the file and directory to
        # extract to)
        extract_override = getattr(opts, '_extract_override', None) or {}
        if cache_ext in extract_override:
            is_extractable = True

            tool_cmd = extract_override[cache_ext].format(
                file=cache_file, dir=work_dir)

            if not execute(tool_cmd.split(), cwd=work_dir, critical=False):
                err('unable to extract with tool override\n'
                    ' (command: {})', tool_cmd)
                return False

        # attempt to extract the (compressed) tar archive with the host's
        # tar tool; if it does not exist, we'll fallback to using python's
        # internal implementation (tarfile)
        elif cache_ext.startswith(TAR_SUPPORTED):
            is_extractable = True

            # before attempting to use an external tar command, only allow
            # using it if the `force-local` option is available whenever a
            # colon character is provided, to prevent tar from assuming the
            # path is a remote target
            needs_force_local = False
            if ':' in str(cache_file):
                needs_force_local = True

            has_extracted = False
            if TAR.exists() and (TAR.force_local or not needs_force_local):
                tar_args = [
                    '--extract',
                    f'--file={cache_file}',
                    f'--strip-components={strip_count}',
                    '--verbose',
                ]

                if needs_force_local:
                    tar_args.append('--force-local')

                if TAR.execute(tar_args, cwd=work_dir):
                    has_extracted = True
                else:
                    warn('unable to extract archive with host tar; '
                        'will use fallback')

            if not has_extracted:
                try:
                    def tar_extract(
                        members: Iterable[tarfile.TarInfo],
                        strip_count: int = 0,
                    ) -> Iterator[tarfile.TarInfo]:
                        for member in members:
                            # pre-path traversal check
                            target_path = (resolved_wd / member.name).resolve()
                            if not target_path.is_relative_to(resolved_wd):
                                raise RelengToolOutsidePathError

                            # strip members from package defined count
                            if strip_count > 0:
                                np = os.path.normpath(member.name)
                                parts = np.split(os.path.sep, strip_count)
                                if len(parts) <= strip_count:
                                    continue
                                member.name = parts[-1]

                            # post-path traversal check
                            target_path = (resolved_wd / member.name).resolve()
                            if not target_path.is_relative_to(resolved_wd):
                                raise RelengToolOutsidePathError

                            # notify the user of the target member to extract
                            log(member.name)
                            yield member

                    with tarfile.open(cache_file, 'r') as tar:
                        tar.extractall(path=work_dir,  # noqa: S202
                            members=tar_extract(tar, strip_count))
                except Exception as e:
                    err('unable to extract tar file\n'
                       f'    {e}\n'
                       f' (file: {cache_file.as_posix()})\n'
                       f' (target: {work_dir.as_posix()})')
                    return False

        # extract a zip-extension cache file using python's internal
        # implementation (zipfile)
        elif cache_ext == 'zip':
            is_extractable = True

            try:
                with ZipFile(cache_file, 'r') as zip_:
                    for member in zip_.namelist():
                        # pre-path traversal check
                        target_path = (resolved_wd / member).resolve()
                        if not target_path.is_relative_to(resolved_wd):
                            raise RelengToolOutsidePathError

                        # strip members from package defined count
                        member_s = member
                        if strip_count > 0:
                            np = os.path.normpath(member_s)
                            parts = np.split(os.path.sep, strip_count)
                            if len(parts) <= strip_count:
                                continue
                            member_s = parts[-1]
                        dest = os.path.join(work_dir, member_s)

                        # post-path traversal check
                        target_path = (resolved_wd / member_s).resolve()
                        if not target_path.is_relative_to(resolved_wd):
                            raise RelengToolOutsidePathError

                        # notify the user of the target member to extract
                        log(member_s)

                        # if this is a directory entry, ensure the directory
                        # exists for the destination
                        if not os.path.basename(member_s):
                            mkdir(dest)
                        else:
                            # always ensure the container directory for a file
                            # exists before attempting to extract a member into
                            # it, as not all processed zip files may process
                            # a directory entry (to be created) ahead of time
                            mkdir(os.path.dirname(dest))

                            with zip_.open(member) as s, open(dest, 'wb') as f:
                                shutil.copyfileobj(s, f)

            except Exception as e:
                err('unable to extract zip file\n'
                   f'    {e}\n'
                   f' (file: {cache_file.as_posix()})\n'
                   f' (target: {work_dir.as_posix()})')
                return False

    if not is_extractable:
        debug(f'file not considered extractable: {cache_file.as_posix()}')
        try:
            shutil.copy2(cache_file, work_dir)
        except OSError as e:
            err('unable to copy over cache file\n'
               f'    {e}\n'
               f' (file: {cache_file.as_posix()})\n'
               f' (target: {work_dir.as_posix()})')
            return False

    return True


class RelengToolOutsidePathError(RelengToolException):
    """
    exception thrown when path traversal detected when processing an archive
    """
    def __init__(
        self,
    ) -> None:
        super().__init__('path traversal detected')
