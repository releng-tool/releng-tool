# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from releng_tool.defs import Rpk
from tests import redirect_stdout
from tests.support.default_engine_test import TestDefaultEngineBase


class TestLintRt113(TestDefaultEngineBase):
    def default_config(self):
        return {
            'action': 'lint',
        }

    def test_lint_rt113_git_config(self):
        self.setpkgcfg('minimal', Rpk.GIT_CONFIG, {
            'core.example': 'value',
        })

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT113', output, output)
        self.assertIn('package/minimal/minimal.rt:2:0', output, output)

    def test_lint_rt113_git_depth(self):
        self.setpkgcfg('minimal', Rpk.GIT_DEPTH, 0)

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT113', output, output)
        self.assertIn('package/minimal/minimal.rt:2:0', output, output)

    def test_lint_rt113_git_refspecs(self):
        self.setpkgcfg('minimal', Rpk.GIT_REFSPECS, [
            'pull/*',
        ])

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT113', output, output)
        self.assertIn('package/minimal/minimal.rt:2:0', output, output)

    def test_lint_rt113_git_submodules(self):
        self.setpkgcfg('minimal', Rpk.GIT_SUBMODULES, value=True)

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT113', output, output)
        self.assertIn('package/minimal/minimal.rt:2:0', output, output)

    def test_lint_rt113_git_verify_revision(self):
        self.setpkgcfg('minimal', Rpk.GIT_VERIFY_REVISION, value=True)

        with redirect_stdout() as stream:
            rv = self.engine.run()

        output = stream.getvalue()

        self.assertFalse(rv, output)
        self.assertIn('RT113', output, output)
        self.assertIn('package/minimal/minimal.rt:2:0', output, output)

    def test_lint_rt113_not_applicable_01(self):
        self.setpkgcfg('minimal', Rpk.GIT_VERIFY_REVISION, value=True)
        self.setpkgcfg('minimal', Rpk.SITE, 'https://example.com/libfoo.git')

        rv = self.engine.run()
        self.assertTrue(rv)

    def test_lint_rt113_not_applicable_02(self):
        self.setpkgcfg('minimal', Rpk.GIT_VERIFY_REVISION, value=True)
        self.writepkgcfg('minimal', '''\
if True:
    MINIMAL_SITE = 'https://www.example.com/files/libfoo.tar.gz'
else:
    MINIMAL_SITE = 'https://example.com/libfoo.git'
''')

        rv = self.engine.run()
        self.assertTrue(rv)

    def test_lint_rt113_not_applicable_03(self):
        self.setpkgcfg('minimal', Rpk.GIT_VERIFY_REVISION, value=True)
        self.setpkgcfg('minimal', Rpk.SITE, 'https://example.org/libfoo')
        self.setpkgcfg('minimal', Rpk.VCS_TYPE, 'git')

        rv = self.engine.run()
        self.assertTrue(rv)

    def test_lint_rt113_not_applicable_04(self):
        self.setpkgcfg('minimal', Rpk.GIT_VERIFY_REVISION, value=True)
        self.writepkgcfg('minimal', '''\
if True:
    MINIMAL_SITE = 'https://example.com/libfoo'
    MINIMAL_VCS_TYPE = 'url'
else:
    MINIMAL_SITE = 'https://example.org/libfoo'
    MINIMAL_VCS_TYPE = 'git'
''')

        rv = self.engine.run()
        self.assertTrue(rv)
