# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from tests import redirect_stdout
from tests.support.default_engine_test import TestDefaultEngineBase


class TestLintRt115(TestDefaultEngineBase):
    def default_config(self):
        return {
            'action': 'lint',
        }

    def test_lint_rt115(self):
        self.setpkgcfg('minimal', 'REMOTE_CONFIG', value=True)
        self.setpkgcfg('minimal', 'REMOTE_SCRIPTS', value=True)

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT115', output, output)
        self.assertIn('package/minimal/minimal.rt:2:0', output, output)
        self.assertIn('package/minimal/minimal.rt:3:0', output, output)
