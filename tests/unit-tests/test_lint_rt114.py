# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from releng_tool.defs import Rpk
from tests import redirect_stdout
from tests.support.default_engine_test import TestDefaultEngineBase


class TestLintRt114(TestDefaultEngineBase):
    def default_config(self):
        return {
            'action': 'lint',
        }

    def test_lint_rt114_devmode_ignore_cache(self):
        self.setpkgcfg('minimal', Rpk.DEVMODE_IGNORE_CACHE, value=False)

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT114', output, output)
        self.assertIn('package/minimal/minimal.rt:2:0', output, output)

    def test_lint_rt114_devmode_patches(self):
        self.setpkgcfg('minimal', Rpk.DEVMODE_PATCHES, value=True)

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT114', output, output)
        self.assertIn('package/minimal/minimal.rt:2:0', output, output)

    def test_lint_rt114_devmode_skip_integrity_check(self):
        self.setpkgcfg('minimal', Rpk.DEVMODE_SKIP_INTEGRITY_CHECK, value=True)

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT114', output, output)
        self.assertIn('package/minimal/minimal.rt:2:0', output, output)

    def test_lint_rt114_not_applicable(self):
        self.setpkgcfg('minimal', Rpk.DEVMODE_REVISION, 'test')
        self.setpkgcfg('minimal', Rpk.ONLY_DEVMODE, value=True)

        rv = self.engine.run()
        self.assertTrue(rv)

    def test_lint_rt114_only_devmode(self):
        self.setpkgcfg('minimal', Rpk.ONLY_DEVMODE, value=True)

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT114', output, output)
        self.assertIn('package/minimal/minimal.rt:2:0', output, output)
