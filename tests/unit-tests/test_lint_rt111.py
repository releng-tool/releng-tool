# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from releng_tool.defs import PackageType
from releng_tool.defs import Rpk
from tests import redirect_stdout
from tests.support.default_engine_test import TestDefaultEngineBase


class TestLintRt111(TestDefaultEngineBase):
    def default_config(self):
        return {
            'action': 'lint',
        }

    def test_lint_rt111_scons_noinstall(self):
        self.setpkgcfg('minimal', Rpk.SCONS_NOINSTALL, value=True)

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT111', output, output)
        self.assertIn('package/minimal/minimal.rt:2:0', output, output)

    def test_lint_rt111_not_applicable_01(self):
        self.setpkgcfg('minimal', Rpk.SCONS_NOINSTALL, value=True)
        self.setpkgcfg('minimal', Rpk.TYPE, f'{PackageType.SCONS}')

        rv = self.engine.run()
        self.assertTrue(rv)

    def test_lint_rt111_not_applicable_02(self):
        self.setpkgcfg('minimal', Rpk.SCONS_NOINSTALL, value=True)
        self.writepkgcfg('minimal', '''\
if True:
    MINIMAL_TYPE = 'cmake'
else:
    MINIMAL_TYPE = 'scons'
''')

        rv = self.engine.run()
        self.assertTrue(rv)
