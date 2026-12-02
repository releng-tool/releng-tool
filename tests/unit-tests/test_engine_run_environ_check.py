# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from releng_tool.util.ci_build_id import BUILD_ID_MAP
from tests import RelengToolTestCase
from tests import run_testenv
import os


class TestEngineRunEnvironCheck(RelengToolTestCase):
    def test_engine_run_environ_check_defaults(self):
        # clear environment to avoid any implicit build-id detection in ci
        for key in BUILD_ID_MAP:
            os.environ.pop(key, None)

        rv = run_testenv(template='env-defaults')
        self.assertTrue(rv)

        optional_env_vars = [
            'RELENG_BUILD_ID',
            'RELENG_BUILD_VARIANT',
            'RELENG_CLEAN',
            'RELENG_DEBUG',
            'RELENG_DEVMODE',
            'RELENG_DISTCLEAN',
            'RELENG_EXEC',
            'RELENG_FORCE',
            'RELENG_INPUT_ACTION',
            'RELENG_LOCALSRCS',
            'RELENG_MRPROPER',
            'RELENG_PROFILES',
            'RELENG_QUERY',
            'RELENG_REBUILD',
            'RELENG_RECONFIGURE',
            'RELENG_REINSTALL',
            'RELENG_RELEASE',
            'RELENG_TARGET_PKG',
            'RELENG_VERBOSE',
        ]

        for var in optional_env_vars:
            self.assertFalse(var in os.environ, var)

    def test_engine_run_environ_check_target_pkg(self):
        config = {
            'action': 'minimal-fetch',
        }

        rv = run_testenv(config=config, template='minimal')
        self.assertTrue(rv)

        self.assertTrue('RELENG_TARGET_PKG' in os.environ)
        target_pkg = os.environ['RELENG_TARGET_PKG']
        self.assertEqual(target_pkg, 'minimal')
