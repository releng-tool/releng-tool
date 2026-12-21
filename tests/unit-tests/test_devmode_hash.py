# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from releng_tool.util.io_touch import touch
from tests import RelengToolTestCase
from tests import prepare_testenv


class TestDevModeHash(RelengToolTestCase):
    def test_devmode_hash_bad_hash(self):
        with prepare_testenv(template='devmode-hash') as engine:
            rv = engine.run()
            self.assertFalse(rv)

    def test_devmode_hash_valid_hash(self):
        with prepare_testenv(template='devmode-hash') as engine:
            # enable development mode
            touch(engine.opts.ff_devmode)

            rv = engine.run()
            self.assertTrue(rv)
