# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from releng_tool.defs import PackageType
from releng_tool.defs import Rpk
from tests import redirect_stdout
from tests.support.default_engine_test import TestDefaultEngineBase


class TestLintRt110(TestDefaultEngineBase):
    def default_config(self):
        return {
            'action': 'lint',
        }

    def test_lint_rt110_python_dist_path(self):
        self.setpkgcfg('minimal', Rpk.PYTHON_DIST_PATH, 'build/dist')

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT110', output, output)
        self.assertIn('package/minimal/minimal.rt:2:0', output, output)

    def test_lint_rt110_python_installer_interpreter(self):
        self.setpkgcfg('minimal', Rpk.PYTHON_INSTALLER_INTERPRETER, 'dummy')

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT110', output, output)
        self.assertIn('package/minimal/minimal.rt:2:0', output, output)

    def test_lint_rt110_python_installer_launcher_kind(self):
        self.setpkgcfg('minimal', Rpk.PYTHON_INSTALLER_LAUNCHER_KIND, 'posix')

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT110', output, output)
        self.assertIn('package/minimal/minimal.rt:2:0', output, output)

    def test_lint_rt110_python_installer_scheme(self):
        self.setpkgcfg('minimal', Rpk.PYTHON_INSTALLER_SCHEME, 'native')

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT110', output, output)
        self.assertIn('package/minimal/minimal.rt:2:0', output, output)

    def test_lint_rt110_python_interpreter(self):
        self.setpkgcfg('minimal', Rpk.PYTHON_INTERPRETER, 'dummy')

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT110', output, output)
        self.assertIn('package/minimal/minimal.rt:2:0', output, output)

    def test_lint_rt110_python_setup_type(self):
        self.setpkgcfg('minimal', Rpk.PYTHON_SETUP_TYPE, 'setuptools')

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT110', output, output)
        self.assertIn('package/minimal/minimal.rt:2:0', output, output)

    def test_lint_rt110_not_applicable_01(self):
        self.setpkgcfg('minimal', Rpk.PYTHON_SETUP_TYPE, 'setuptools')
        self.setpkgcfg('minimal', Rpk.TYPE, f'{PackageType.PYTHON}')

        rv = self.engine.run()
        self.assertTrue(rv)

    def test_lint_rt110_not_applicable_02(self):
        self.setpkgcfg('minimal', Rpk.PYTHON_SETUP_TYPE, 'setuptools')
        self.writepkgcfg('minimal', '''\
if True:
    MINIMAL_TYPE = 'cargo'
else:
    MINIMAL_TYPE = 'python'
''')

        rv = self.engine.run()
        self.assertTrue(rv)
