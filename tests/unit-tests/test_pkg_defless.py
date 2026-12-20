# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from pathlib import Path
from releng_tool.packages.exceptions import RelengToolMissingPackageScript
from tests.support.default_engine_test import TestDefaultEngineBase


class TestPkgDefless(TestDefaultEngineBase):
    def default_template(self) -> str:
        return None

    def setUp(self):
        self.defless_pkgdef = Path(self.engine.opts.default_pkg_dir) / 'defless'
        self.writeprjcfg('''\
packages = [
    'defless',
]
''')

    def test_pkg_defless_bootstrap(self):
        script = self.defless_pkgdef / 'defless-bootstrap.rt'
        script.parent.mkdir(parents=True, exist_ok=True)
        script.touch()

        rv = self.engine.run()
        self.assertTrue(rv)

    def test_pkg_defless_build(self):
        script = self.defless_pkgdef / 'defless-build.rt'
        script.parent.mkdir(parents=True, exist_ok=True)
        script.touch()

        rv = self.engine.run()
        self.assertTrue(rv)

    def test_pkg_defless_configure(self):
        script = self.defless_pkgdef / 'defless-configure.rt'
        script.parent.mkdir(parents=True, exist_ok=True)
        script.touch()

        rv = self.engine.run()
        self.assertTrue(rv)

    def test_pkg_defless_install(self):
        script = self.defless_pkgdef / 'defless-install.rt'
        script.parent.mkdir(parents=True, exist_ok=True)
        script.touch()

        rv = self.engine.run()
        self.assertTrue(rv)

    def test_pkg_defless_post(self):
        script = self.defless_pkgdef / 'defless-post.rt'
        script.parent.mkdir(parents=True, exist_ok=True)
        script.touch()

        rv = self.engine.run()
        self.assertTrue(rv)

    def test_pkg_defless_non_qualifying(self):
        with self.assertRaises(RelengToolMissingPackageScript):
            self.engine.run()
