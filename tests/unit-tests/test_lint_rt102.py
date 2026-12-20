# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from releng_tool.defs import Rpk
from tests import redirect_stdout
from tests.support.default_engine_test import TestDefaultEngineBase


class TestLintRt102(TestDefaultEngineBase):
    def default_config(self):
        return {
            'action': 'lint',
        }

    def test_lint_rt102_default(self):
        self.setpkgcfg('minimal', Rpk.SITE, 'file://some-file')
        self.setpkgcfg('minimal', Rpk.VCS_TYPE, 'url')

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT102', output, output)
        self.assertIn('package/minimal/minimal.rt:3:0', output, output)

    def test_lint_rt102_not_applicable(self):
        self.setpkgcfg('minimal', Rpk.SITE, 'https://example.com/libfoo.gi')
        self.setpkgcfg('minimal', Rpk.VCS_TYPE, 'git')

        rv = self.engine.run()
        self.assertTrue(rv)
