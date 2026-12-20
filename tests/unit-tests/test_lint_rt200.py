# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from tests.support.default_engine_test import TestDefaultEngineBase
from tests import redirect_stdout


class TestLintRt200(TestDefaultEngineBase):
    def default_config(self):
        return {
            'action': 'lint',
        }

    def test_lint_rt200(self):
        self.newprjcfg('''\
releng_config(
    packages=[
        'minimal',
    ],
)

packages = [
    'minimal',
]

if True:
    default_internal=True
''')

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT200', output, output)
        self.assertIn('releng-tool.rt:7:0', output, output)
        self.assertIn('releng-tool.rt:12:4', output, output)
