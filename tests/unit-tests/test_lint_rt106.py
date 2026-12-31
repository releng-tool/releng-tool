# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from releng_tool.defs import PackageType
from releng_tool.defs import Rpk
from tests import redirect_stdout
from tests.support.default_engine_test import TestDefaultEngineBase


class TestLintRt106(TestDefaultEngineBase):
    def default_config(self):
        return {
            'action': 'lint',
        }

    def test_lint_rt106_cargo_name(self):
        self.setpkgcfg('minimal', Rpk.CARGO_NAME, 'dummy')

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT106', output, output)
        self.assertIn('package/minimal/minimal.rt:2:0', output, output)

    def test_lint_rt106_cargo_noinstall(self):
        self.setpkgcfg('minimal', Rpk.CARGO_NOINSTALL, value=True)

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT106', output, output)
        self.assertIn('package/minimal/minimal.rt:2:0', output, output)

    def test_lint_rt106_cargo_rust_toolchain(self):
        self.setpkgcfg('minimal', Rpk.CARGO_RUST_TOOLCHAIN, 'dummy')

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT106', output, output)
        self.assertIn('package/minimal/minimal.rt:2:0', output, output)

    def test_lint_rt106_cargo_target(self):
        self.setpkgcfg('minimal', Rpk.CARGO_TARGET, 'dummy')

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT106', output, output)
        self.assertIn('package/minimal/minimal.rt:2:0', output, output)

    def test_lint_rt106_not_applicable_01(self):
        self.setpkgcfg('minimal', Rpk.CARGO_NOINSTALL, value=True)
        self.setpkgcfg('minimal', Rpk.TYPE, f'{PackageType.CARGO}')

        rv = self.engine.run()
        self.assertTrue(rv)

    def test_lint_rt106_not_applicable_02(self):
        self.setpkgcfg('minimal', Rpk.CARGO_NOINSTALL, value=True)
        self.writepkgcfg('minimal', '''\
if True:
    MINIMAL_TYPE = 'cmake'
else:
    MINIMAL_TYPE = 'cargo'
''')

        rv = self.engine.run()
        self.assertTrue(rv)
