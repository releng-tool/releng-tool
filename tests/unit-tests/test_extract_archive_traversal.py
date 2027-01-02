# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from pathlib import Path
from releng_tool.api import RelengExtractOptions
from releng_tool.extract.archive import extract
from tests import RelengToolTestCase
from tests import prepare_workdir
from unittest.mock import patch
from zipfile import ZipFile
import io
import tarfile


class TestExtractArchiveTraversal(RelengToolTestCase):
    def run(self, result=None):
        with prepare_workdir() as work_dir:
            self.work_dir = Path(work_dir)
            super().run(result)

    def setUp(self):
        self.dummy_file_data = io.BytesIO(b'test')
        self.dummy_file_sz = len(self.dummy_file_data.getvalue())

    @patch('releng_tool.tool.tar.TAR.exists', new=lambda: False)
    def test_extract_archive_traversal_tar_pre_strip(self):
        cache_file = self.work_dir / 'bad-tar-pre-strip.tar'
        opts = self._build_extract_opts(cache_file)

        with tarfile.open(cache_file, mode='w') as tar:
            test = tarfile.TarInfo('../test')
            test.size = self.dummy_file_sz
            tar.addfile(test, self.dummy_file_data)

        extracted = extract(opts)
        self.assertFalse(extracted)

    @patch('releng_tool.tool.tar.TAR.exists', new=lambda: False)
    def test_extract_archive_traversal_tar_post_strip(self):
        cache_file = self.work_dir / 'bad-tar-post-strip.tar'
        opts = self._build_extract_opts(cache_file)

        with tarfile.open(cache_file, mode='w') as tar:
            test = tarfile.TarInfo('subdir/../../test')
            test.size = self.dummy_file_sz
            tar.addfile(test, self.dummy_file_data)

        extracted = extract(opts)
        self.assertFalse(extracted)

    def test_extract_archive_traversal_zip_pre_strip(self):
        cache_file = self.work_dir / 'bad-zip-pre-strip.zip'
        opts = self._build_extract_opts(cache_file)

        with ZipFile(cache_file, 'w') as zip_:
            zip_.writestr('../test', b'test')

        extracted = extract(opts)
        self.assertFalse(extracted)

    def test_extract_archive_traversal_zip_post_strip(self):
        cache_file = self.work_dir / 'bad-zip-post-strip.zip'
        opts = self._build_extract_opts(cache_file)

        with ZipFile(cache_file, 'w') as zip_:
            zip_.writestr('subdir/../../test', b'test')

        extracted = extract(opts)
        self.assertFalse(extracted)

    def _build_extract_opts(self, cache_file):
        playground = self.work_dir / 'playground'
        playground.mkdir()

        return RelengExtractOptions(
            cache_dir=self.work_dir / 'mock-cache-dir',
            cache_file=cache_file,
            def_dir=self.work_dir / 'mock-def-dir',
            ext={},
            name='unit-test',
            revision=None,
            strip_count=1,
            version='',
            work_dir=playground,
        )
