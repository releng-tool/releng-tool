# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from releng_tool.exceptions import RelengToolInvalidConfigurationSettings
from tests.support.default_engine_test import TestDefaultEngineBase


class TestPrjConfigsDefaultCargoTarget(TestDefaultEngineBase):
    def test_prjconfig_default_cargo_target_cfgcall_invalid(self):
        self.newprjcfg('''\
releng_config(
    packages = [
        'minimal',
    ],
    default_cargo_target=1,
)
''')

        with self.assertRaises(RelengToolInvalidConfigurationSettings):
            self.engine.run()

    def test_prjconfig_default_cargo_target_cfgcall_valid(self):
        self.newprjcfg('''\
releng_config(
    packages = [
        'minimal',
    ],
    default_cargo_target='aarch64-linux-gnu-gcc',
)
''')

        self.engine.run()

        opts = self.engine.opts
        self.assertEqual(opts.default_cargo_target, 'aarch64-linux-gnu-gcc')

    def test_prjconfig_default_cargo_target_global_invalid(self):
        self.setprjcfg('default_cargo_target', 1)

        with self.assertRaises(RelengToolInvalidConfigurationSettings):
            self.engine.run()

    def test_prjconfig_default_cargo_target_global_valid(self):
        self.setprjcfg('default_cargo_target', value='aarch64-linux-gnu-gcc')
        self.engine.run()

        opts = self.engine.opts
        self.assertEqual(opts.default_cargo_target, 'aarch64-linux-gnu-gcc')
