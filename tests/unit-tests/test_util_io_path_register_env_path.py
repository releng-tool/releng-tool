# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from pathlib import Path
from releng_tool.exceptions import RelengToolCriticalException
from releng_tool.util.io_path import register_env_path
from releng_tool.util.io_temp_dir import temp_dir
from tests import RelengToolTestCase
import os


class TestUtilIoPathRegisterEnvPath(RelengToolTestCase):
    def test_utilio_path_register_env_path_custom_append(self):
        with temp_dir() as tmp_dir1, temp_dir() as tmp_dir2:
            os.environ['MY_PATHS'] = tmp_dir1
            rv = register_env_path(tmp_dir2, key='MY_PATHS')
            self.assertTrue(rv)
            self.assertIn(tmp_dir1, os.environ['MY_PATHS'])
            self.assertIn(tmp_dir2, os.environ['MY_PATHS'])

    def test_utilio_path_register_env_path_custom_new(self):
        with temp_dir() as tmp_dir:
            rv = register_env_path(tmp_dir, key='MY_PATHS')
            self.assertTrue(rv)
            self.assertIn(tmp_dir, os.environ['MY_PATHS'])

    def test_utilio_path_register_env_path_forced(self):
        with temp_dir() as tmp_dir:
            pending_subdir = str(Path(tmp_dir) / 'not-yet-created')
            rv = register_env_path(pending_subdir, force=True)
            self.assertTrue(rv)
            self.assertIn(pending_subdir, os.environ['PATH'])

    def test_utilio_path_register_env_path_invalid_critical(self):
        with self.assertRaises(RelengToolCriticalException):
            register_env_path('RELENG_TOOL_TEST_BADPATH')

    def test_utilio_path_register_env_path_invalid_noncritical(self):
        rv = register_env_path(
            'RELENG_TOOL_TEST_BADPATH', critical=False)
        self.assertFalse(rv)

    def test_utilio_path_register_env_path_prepend(self):
        with temp_dir() as tmp_dir:
            rv = register_env_path(tmp_dir, prepend=True)
            self.assertTrue(rv)

            # path is first
            paths = os.environ['PATH'].split(os.pathsep)
            self.assertEqual(tmp_dir, paths[0])

    def test_utilio_path_register_env_path_single(self):
        with temp_dir() as tmp_dir:
            rv = register_env_path(tmp_dir)
            self.assertTrue(rv)

            # register a second time
            rv = register_env_path(tmp_dir)
            self.assertTrue(rv)

            # should still only have one
            paths = os.environ['PATH'].split(os.pathsep)
            self.assertEqual(paths.count(tmp_dir), 1)

    def test_utilio_path_register_env_path_valid(self):
        with temp_dir() as tmp_dir:
            rv = register_env_path(tmp_dir)
            self.assertTrue(rv)
            self.assertIn(tmp_dir, os.environ['PATH'])
