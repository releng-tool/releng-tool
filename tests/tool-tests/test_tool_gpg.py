# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from pathlib import Path
from releng_tool.tool.gpg import GPG
from releng_tool.util.io_remove import path_remove
from tests.support import fetch_unittest_assets_dir
from tests.support.site_tool_test import TestSiteToolBase
import os
import subprocess
import sys
import tempfile
import warnings


class TestToolGpg(TestSiteToolBase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        sample_files = fetch_unittest_assets_dir('sample-files')
        cls.archive = os.path.join(sample_files, 'sample-files.tar')

    def prepare_defconfig(self):
        self.defconfig_add('SITE', f'file://{self.archive}')
        self.asc_file = Path(self.def_dir) / f'{self.pkg_name}.asc'

    def test_tool_gpg_invalid(self):
        with self.asc_file.open('w') as f:
            f.write('dummy data\n')

        rv = self.engine.run()
        self.assertFalse(rv)

    def test_tool_gpg_missing_ignore(self):
        self.assertFalse(self.asc_file.exists())
        rv = self.engine.run()
        self.assertTrue(rv)

    def test_tool_gpg_valid(self):
        # export GNUPGHOME=$(pwd)/home
        # gpg --batch --passphrase '' --quick-gen-key \
        #  gpg-key-test@releng.io default default
        # gpg --armor --detach-sign test.txt
        # gpg --verify test.txt.asc test.txt

        # NOTE: there is some trickery here to have this unit test be flexible
        # for Windows -- while we want to set `GNUPGHOME` to a random
        # temporary directory to hold dummy test keys (to verify
        # against), gpg-agent (which is required) does not support colon
        # characters, causing a failure when launching on Windows:
        #
        #    ':' are not allowed in the socket name
        #
        # This is not observed in MinGW/cygwin because of its alternative root
        # paths (e.g. `/c/` over `C:\`). However, we can configure `GNUPGHOME`
        # to a relative path which allows the agent to start (to allow key
        # generation and verification). The trick here lies with a combination
        # of using the engine's `out_dir` as the base of a temporary GPG
        # playground -- specifically, since all fetch operations are performed
        # in temporary folders based off the configured output directory. By
        # specifying `GNUPGHOME` as a parent directory, both the GPG key
        # generation and signature generation from the unit test, and the GPG
        # verification request (inside the releng-tool engine) will share the
        # same home directory.
        #
        # Long path names will have complications as well. We never want to
        # exceed 104 characters [1] on BSD-platforms (other platforms appear
        # to have larger limits).
        #
        # [1]: https://man.openbsd.org/unix.4
        tmp_dir = tempfile.mkdtemp()
        gpg_tmp = tmp_dir.replace(os.sep, '/')
        try:
            if sys.platform == 'win32':
                default_home = subprocess.check_output(
                    ['gpgconf', '--list-dirs', 'homedir'],  # noqa: S607
                ).strip()
                if default_home.startswith(b'/'):
                    drive, tail = os.path.splitdrive(gpg_tmp)
                    gpg_tmp = f'/{drive[0].lower()}{tail}'

            # https://man.openbsd.org/unix.4
            MAX_UNIX_SOCKET_LEN = 104
            if len(gpg_tmp) > MAX_UNIX_SOCKET_LEN:
                warnings.warn(
                    f'GNUPGHOME exceeds 104 chars ({len(gpg_tmp)}): {gpg_tmp}',
                    stacklevel=2,
                )

            os.environ['GNUPGHOME'] = gpg_tmp
            self._test_tool_gpg_valid()
        finally:
            # stop any active gpg-agent before cleanup
            subprocess.run(
                ['gpgconf', '--kill', 'gpg-agent'],  # noqa: S607
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )

            path_remove(tmp_dir)

    def _test_tool_gpg_valid(self):
        rv, out = GPG.execute_rv(
            '--verbose',
            '--batch',
            '--passphrase', '',
            '--quick-gen-key', 'gpg-key-test@releng.io',
            'default',
            'default',
        )
        self.assertEqual(rv, 0, out)

        rv, out = GPG.execute_rv(
            '--armor',
            '--detach-sign',
            '--batch',
            '--output', self.asc_file,
            self.archive,
        )
        self.assertEqual(rv, 0, out)

        rv = self.engine.run()
        self.assertTrue(rv)
