# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from tests.support.default_engine_test import TestDefaultEngineBase
from tests import redirect_stdout
from unittest.mock import patch


class TestLintRt100(TestDefaultEngineBase):
    def default_config(self):
        return {
            'action': 'lint',
        }

    def test_lint_rt100_suffix_match(self):
        def pkg_key_override(_name, _key):
            return 'MINIMALL_VERSION'

        with patch('tests.pkg_key', pkg_key_override):
            self.setpkgcfg('minimal', 'patched', '1.0')

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT100', output, output)
        self.assertIn('package/minimal/minimal.rt:2:0', output, output)

    def test_lint_rt100_unexpected_keypart(self):
        self.setpkgcfg('minimal', 'VERSIONN', '1.0')

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT100', output, output)
        self.assertIn('package/minimal/minimal.rt:2:0', output, output)
