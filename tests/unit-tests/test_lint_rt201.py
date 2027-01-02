# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from tests.support.default_engine_test import TestDefaultEngineBase
from tests import redirect_stdout


class TestLintRt201(TestDefaultEngineBase):
    def default_config(self):
        return {
            'action': 'lint',
        }

    def test_lint_rt201_default_internal(self):
        self.newprjcfg('''\
releng_config(
    default_internal=False,
    packages=[
        'minimal',
    ],
)
''')

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT201', output, output)
        self.assertIn('releng-tool.rt:2:4', output, output)

    def test_lint_rt201_default_cmake_build_type(self):
        self.newprjcfg('''\
releng_config(
    default_cmake_build_type='RelWithDebInfo',
    packages=[
        'minimal',
    ],
)
''')

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT201', output, output)
        self.assertIn('releng-tool.rt:2:4', output, output)

    def test_lint_rt201_default_meson_build_type(self):
        self.newprjcfg('''\
releng_config(
    default_meson_build_type='debugoptimized',
    packages=[
        'minimal',
    ],
)
''')

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT201', output, output)
        self.assertIn('releng-tool.rt:2:4', output, output)

    def test_lint_rt201_network_isolation(self):
        self.newprjcfg('''\
releng_config(
    network_isolation=False,
    packages=[
        'minimal',
    ],
)
''')

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT201', output, output)
        self.assertIn('releng-tool.rt:2:4', output, output)

    def test_lint_rt201_vsdevcmd(self):
        self.newprjcfg('''\
releng_config(
    packages=[
        'minimal',
    ],
    vsdevcmd=False,
)
''')

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT201', output, output)
        self.assertIn('releng-tool.rt:5:4', output, output)
