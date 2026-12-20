# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from tests.support.default_engine_test import TestDefaultEngineBase
from tests import redirect_stdout


class TestLintRt300(TestDefaultEngineBase):
    def default_config(self):
        return {
            'action': 'lint',
        }

    def test_lint_rt300(self):
        self.newprjcfg('''\
releng_config(
    packages=[
        'minimal',
    ],
)

releng_register_path(ROOT_DIR)
''')

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT300', output, output)
        self.assertIn('releng-tool.rt:7:0', output, output)
