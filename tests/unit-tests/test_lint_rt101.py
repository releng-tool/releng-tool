# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from releng_tool.defs import Rpk
from tests import redirect_stdout
from tests.support.default_engine_test import TestDefaultEngineBase


class TestLintRt101(TestDefaultEngineBase):
    def default_config(self):
        return {
            'action': 'lint',
        }

    def test_lint_rt101_broken_spdx_license_value01(self):
        _, output = self._process_license('MIT AND')
        self.assertIn('unexpected spdx license format detected', output)

    def test_lint_rt101_broken_spdx_license_value02(self):
        _, output = self._process_license('BSD AND OR MIT')
        self.assertIn('unexpected spdx license format detected', output)

    def test_lint_rt101_deprecated_spdx_exception(self):
        _, output = self._process_license(
            'LGPL-2.0-only WITH Nokia-Qt-exception-1.1')
        self.assertIn('deprecated spdx license exception detected', output)

    def test_lint_rt101_deprecated_spdx_license(self):
        _, output = self._process_license('LGPL-3.0')
        self.assertIn('deprecated spdx license detected', output)

    def test_lint_rt101_exception_license_exception_extra(self):
        _, output = self._process_license('PERMIT_LICENSE')
        self.assertNotIn('unknown spdx license detected', output)

    def test_lint_rt101_exception_license_extra(self):
        _, output = self._process_license('MIT WITH PERMIT_EXCEPTION')
        self.assertNotIn('unknown spdx license detected', output)

    def test_lint_rt101_unknown_spdx_exception(self):
        _, output = self._process_license('BSD WITH DUMMY')
        self.assertIn('unknown spdx license exception detected', output)

    def test_lint_rt101_unknown_spdx_license(self):
        _, output = self._process_license('DUMMY')
        self.assertIn('unknown spdx license detected', output)

    def test_lint_rt101_valid_spdx_license_common(self):
        rv, output = self._process_license('BSD-2-Clause')
        self.assertTrue(rv, output)

    def test_lint_rt101_valid_spdx_license_custom_alphabet(self):
        rv, output = self._process_license('LicenseRef-MyCompanyLicense')
        self.assertTrue(rv, output)

    def test_lint_rt101_valid_spdx_license_custom_alphanumeric(self):
        rv, output = self._process_license('LicenseRef-Group-Code-12345')
        self.assertTrue(rv, output)

    def test_lint_rt101_valid_spdx_license_custom_unicode(self):
        rv, output = self._process_license('LicenseRef-Prüfen')
        self.assertTrue(rv, output)

    def _process_license(self, license_id: object):
        self.setprjcfg('extra_licenses', {
            'PERMIT_LICENSE': 'Permitted license',
        })

        self.setprjcfg('extra_license_exceptions', {
            'PERMIT_EXCEPTION': 'Permitted exception',
        })

        self.setpkgcfg('minimal', Rpk.LICENSE, license_id)

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        if not rv:
            self.assertIn('RT101', output, output)
            self.assertIn('package/minimal/minimal.rt:2:0', output, output)

        return rv, output
