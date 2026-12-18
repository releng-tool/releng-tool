# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from tests import RelengToolTestCase
from tests import prepare_testenv
import os


class TestEngineEnvSanitize(RelengToolTestCase):
    def test_engine_env_sanitize(self):
        os.environ['CARGO_CUSTOM_OPTION'] = '42'
        os.environ['CMAKE_SOME_OPTION'] = '42'
        os.environ['PROFIL'] = '42'
        os.environ['PROFILE'] = '42'
        os.environ['PROFILES'] = '42'
        os.environ['SOME_ENV'] = '42'
        os.environ['XMAKE_ANOTHER_OPTION'] = '42'

        with prepare_testenv():
            # ensure desired environment variables are auto-cleared
            self.assertNotIn('CARGO_CUSTOM_OPTION', os.environ)
            self.assertNotIn('CMAKE_SOME_OPTION', os.environ)
            self.assertNotIn('PROFILE', os.environ)
            self.assertNotIn('XMAKE_ANOTHER_OPTION', os.environ)

            # ensure "other" environment variables remain as is
            self.assertIn('PROFIL', os.environ)
            self.assertEqual(os.environ['PROFIL'], '42')

            self.assertIn('PROFILES', os.environ)
            self.assertEqual(os.environ['PROFILES'], '42')

            self.assertIn('SOME_ENV', os.environ)
            self.assertEqual(os.environ['SOME_ENV'], '42')
