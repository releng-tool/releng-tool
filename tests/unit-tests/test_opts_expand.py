# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from pathlib import Path
from releng_tool.opts import RelengEngineOptions
from tests import RelengToolTestCase


class TestOptsExpand(RelengToolTestCase):
    @classmethod
    def setUpClass(cls):
        cls.expected_dir = Path.home() / 'releng-tool-test'
        cls.test_dir = '~/releng-tool-test'

    def test_opts_expand_assets_dir(self):
        args = MockArgs()
        args.assets_dir = self.test_dir

        opts = RelengEngineOptions.populate(args)
        self.assertEqual(Path(opts.cache_dir), self.expected_dir / 'cache')
        self.assertEqual(Path(opts.dl_dir), self.expected_dir / 'dl')

    def test_opts_expand_cache_dir(self):
        args = MockArgs()
        args.cache_dir = self.test_dir

        opts = RelengEngineOptions.populate(args)
        self.assertEqual(Path(opts.cache_dir), self.expected_dir)

    def test_opts_expand_dl_dir(self):
        args = MockArgs()
        args.dl_dir = self.test_dir

        opts = RelengEngineOptions.populate(args)
        self.assertEqual(Path(opts.dl_dir), self.expected_dir)

    def test_opts_expand_images_dir(self):
        args = MockArgs()
        args.images_dir = self.test_dir

        opts = RelengEngineOptions.populate(args)
        self.assertEqual(Path(opts.images_dir), self.expected_dir)

    def test_opts_expand_local_sources(self):
        args = MockArgs()
        args.local_sources = [
            f'ls-test:{self.test_dir}',
        ]

        opts = RelengEngineOptions.populate(args)
        self.assertEqual(Path(opts.local_srcs['ls-test']), self.expected_dir)

    def test_opts_expand_out_dir(self):
        args = MockArgs()
        args.out_dir = self.test_dir

        opts = RelengEngineOptions.populate(args)
        self.assertEqual(Path(opts.out_dir), self.expected_dir)

    def test_opts_expand_root_dir(self):
        args = MockArgs()
        args.root_dir = self.test_dir

        opts = RelengEngineOptions.populate(args)
        self.assertEqual(Path(opts.root_dir), self.expected_dir)


class MockArgs:
    def __getattr__(self, name):
        return self.name if name in self.__dict__ else None
