# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from releng_tool.defs import Rpk
from tests import redirect_stdout
from tests.support.default_engine_test import TestDefaultEngineBase


class TestLintRt104(TestDefaultEngineBase):
    def default_config(self):
        return {
            'action': 'lint',
        }

    def test_lint_rt104_default_install_type(self):
        self.setpkgcfg('minimal', Rpk.HOST_PROVIDES, [
            'dummy',
        ])

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT104', output, output)
        self.assertIn('package/minimal/minimal.rt:2:0', output, output)

    def test_lint_rt104_explicit_install_type(self):
        self.setpkgcfg('minimal', Rpk.INSTALL_TYPE, 'target')
        self.setpkgcfg('minimal', Rpk.HOST_PROVIDES, [
            'dummy',
        ])

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT104', output, output)
        self.assertIn('package/minimal/minimal.rt:3:0', output, output)

    def test_lint_rt104_not_applicable_01(self):
        self.setpkgcfg('minimal', Rpk.HOST_PROVIDES, [
            'dummy',
        ])
        self.setpkgcfg('minimal', Rpk.INSTALL_TYPE, 'host')

        rv = self.engine.run()
        self.assertTrue(rv)

    def test_lint_rt104_not_applicable_02(self):
        self.setpkgcfg('minimal', Rpk.INSTALL_TYPE, 'host')
        self.setpkgcfg('minimal', Rpk.HOST_PROVIDES, [
            'dummy',
        ])

        rv = self.engine.run()
        self.assertTrue(rv)

    def test_lint_rt104_not_applicable_03(self):
        self.setpkgcfg('minimal', Rpk.INSTALL_TYPE, 'target')
        self.setpkgcfg('minimal', Rpk.REVISION, '1.0')  # +1 trailing option

        rv = self.engine.run()
        self.assertTrue(rv)
