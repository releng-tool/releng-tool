# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from releng_tool.defs import Rpk
from tests import redirect_stdout
from tests.support.default_engine_test import TestDefaultEngineBase


class TestLintRt103(TestDefaultEngineBase):
    def default_config(self):
        return {
            'action': 'lint',
        }

    def test_lint_rt103(self):
        self.setpkgcfg('dummy', Rpk.VERSION, '1.0')
        self.setpkgcfg('minimal', Rpk.DEPS, [
            'dummy',
        ])

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT103', output, output)
        self.assertIn('package/minimal/minimal.rt:2:0', output, output)
