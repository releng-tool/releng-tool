# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from pathlib import Path
from releng_tool.packages.exceptions import RelengToolInvalidPackageKeyValue
from tests.support.pkg_config_test import TestPkgConfigsBase


class TestPkgConfigsHostProvides(TestPkgConfigsBase):
    def test_pkgconfig_host_provides_ignored(self):
        pkg = self.LOAD('host-provides-ignored').package
        self.assertFalse(pkg.host_provides)

    def test_pkgconfig_host_provides_invalid(self):
        with self.assertRaises(RelengToolInvalidPackageKeyValue):
            self.LOAD('host-provides-invalid-type')

        with self.assertRaises(RelengToolInvalidPackageKeyValue):
            self.LOAD('host-provides-invalid-value')

    def test_pkgconfig_host_provides_missing(self):
        pkg = self.LOAD('missing').package
        self.assertFalse(pkg.host_provides)

    def test_pkgconfig_host_provides_valid_empty_list(self):
        pkg = self.LOAD('host-provides-valid-empty-list').package
        self.assertFalse(pkg.host_provides)

    def test_pkgconfig_host_provides_valid_empty_single(self):
        pkg = self.LOAD('host-provides-valid-empty-single').package
        self.assertFalse(pkg.host_provides)

    def test_pkgconfig_host_provides_valid_multiple(self):
        pkg = self.LOAD('host-provides-valid-single').package
        self.assertEqual(pkg.host_provides, {
            Path('test-tool'),
        })

    def test_pkgconfig_host_provides_valid_single(self):
        pkg = self.LOAD('host-provides-valid-multiple').package
        self.assertEqual(pkg.host_provides, {
            Path('tool-a'),
            Path('tool-b'),
        })
