# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from releng_tool.defs import Rpk
from releng_tool.engine.cargo import CARGO_COMMON_TARGET
from releng_tool.tool.cargo import CARGO
from tests import RelengToolTestCase
from tests import prepare_testenv
from tests import setpkgcfg
from tests import setprjcfg
from unittest.mock import MagicMock
from unittest.mock import patch
import os


class TestEnginePkgCargo(RelengToolTestCase):
    @patch('releng_tool.engine.cargo.install.CARGO')
    @patch('releng_tool.engine.cargo.build.CARGO')
    @patch('releng_tool.packages.pipeline.fetch_post', new=lambda *_args: True)
    @patch.object(CARGO, 'exists', return_value=True)
    def test_engine_pkg_cargo_default(
        self,
        cargo_exists: MagicMock,
        cargo_build: MagicMock,
        cargo_install: MagicMock,
    ):
        with prepare_testenv(template='minimal') as engine:
            setpkgcfg(engine, 'minimal', Rpk.TYPE, 'cargo')

            rv = engine.run()
            self.assertTrue(rv)

            cargo_common_target = os.path.join(
                engine.opts.build_dir, CARGO_COMMON_TARGET)

            cargo_exists.assert_called_once()
            cargo_build.execute.assert_called_once()
            cargo_install.execute.assert_called_once()

            # verify explicit manifest file reference
            args = cargo_build.execute.call_args.args[0]
            self.assertIn('--manifest-path', args)

            manifest_path_arg_idx = args.index('--manifest-path')
            manifest_arg_idx = manifest_path_arg_idx + 1
            self.assertLessEqual(manifest_arg_idx, len(args))
            manifest_arg = args[manifest_arg_idx]
            self.assertTrue(manifest_arg, 'Cargo.toml')

            # verify we operate in an offline mode
            args = cargo_build.execute.call_args.args[0]
            self.assertIn('--offline', args)

            # verify we operate in a locked mode
            args = cargo_build.execute.call_args.args[0]
            self.assertIn('--locked', args)

            # default state should be in a release mode
            args = cargo_build.execute.call_args.args[0]
            self.assertIn('--release', args)

            # verify the build argument was provided
            args = cargo_build.execute.call_args.args[0]
            self.assertIn('build', args)

            # verify the build target directory points to the common path
            args = cargo_build.execute.call_args.args[0]
            self.assertIn('--target-dir', args)

            cache_arg_idx = args.index('--target-dir')
            cache_target_dir_idx = cache_arg_idx + 1
            self.assertLessEqual(cache_target_dir_idx, len(args))
            target_dir_arg = args[cache_target_dir_idx]
            self.assertEqual(target_dir_arg, cargo_common_target)

            # verify the install target directory points to the common path
            args = cargo_install.execute.call_args.args[0]
            self.assertIn('--target-dir', args)

            cache_arg_idx = args.index('--target-dir')
            cache_target_dir_idx = cache_arg_idx + 1
            self.assertLessEqual(cache_target_dir_idx, len(args))
            target_dir_arg = args[cache_target_dir_idx]
            self.assertEqual(target_dir_arg, cargo_common_target)

    @patch('releng_tool.engine.cargo.build.CARGO')
    @patch('releng_tool.packages.pipeline.fetch_post', new=lambda *_args: True)
    @patch.object(CARGO, 'exists', return_value=False)
    def test_engine_pkg_cargo_missing(
        self,
        cargo_exists: MagicMock,
        cargo_build: MagicMock,
    ):
        with prepare_testenv(template='minimal') as engine:
            setpkgcfg(engine, 'minimal', Rpk.TYPE, 'cargo')

            rv = engine.run()
            self.assertFalse(rv)

            cargo_exists.assert_called_once()
            cargo_build.execute.assert_not_called()

    @patch('releng_tool.engine.cargo.install.CARGO')
    @patch('releng_tool.engine.cargo.build.CARGO')
    @patch('releng_tool.packages.pipeline.fetch_post', new=lambda *_args: True)
    @patch.object(CARGO, 'exists', return_value=True)
    def test_engine_pkg_cargo_no_install(
        self,
        cargo_exists: MagicMock,
        cargo_build: MagicMock,
        cargo_install: MagicMock,
    ):
        with prepare_testenv(template='minimal') as engine:
            setpkgcfg(engine, 'minimal', Rpk.TYPE, 'cargo')
            setpkgcfg(engine, 'minimal', Rpk.CARGO_NOINSTALL, value=True)

            rv = engine.run()
            self.assertTrue(rv)

            cargo_exists.assert_called_once()
            cargo_build.execute.assert_called_once()
            cargo_install.execute.assert_not_called()

    @patch('releng_tool.engine.cargo.install.CARGO')
    @patch('releng_tool.engine.cargo.build.CARGO')
    @patch('releng_tool.packages.pipeline.fetch_post', new=lambda *_args: True)
    @patch.object(CARGO, 'exists', return_value=True)
    def test_engine_pkg_cargo_rust_toolchain_cfg(
        self,
        cargo_exists: MagicMock,
        cargo_build: MagicMock,
        cargo_install: MagicMock,
    ):
        with prepare_testenv(template='minimal') as engine:
            setprjcfg(engine, 'default_cargo_rust_toolchain', 'DummyTc')
            setpkgcfg(engine, 'minimal', Rpk.TYPE, 'cargo')

            rv = engine.run()
            self.assertTrue(rv)

            cargo_exists.assert_called_once()
            cargo_build.execute.assert_called_once()
            cargo_install.execute.assert_called_once()

            # ensure the rust toolchain was provided in the build arguments
            args = cargo_build.execute.call_args.args[0]
            toolchain_arg = args[0]  # always first
            self.assertEqual(toolchain_arg, '+DummyTc')

            # ensure the rust toolchain was provided in the install arguments
            args = cargo_install.execute.call_args.args[0]
            toolchain_arg = args[0]  # always first
            self.assertEqual(toolchain_arg, '+DummyTc')

    @patch('releng_tool.engine.cargo.install.CARGO')
    @patch('releng_tool.engine.cargo.build.CARGO')
    @patch('releng_tool.packages.pipeline.fetch_post', new=lambda *_args: True)
    @patch.object(CARGO, 'exists', return_value=True)
    def test_engine_pkg_cargo_rust_toolchain_default(
        self,
        cargo_exists: MagicMock,
        cargo_build: MagicMock,
        cargo_install: MagicMock,
    ):
        with prepare_testenv(template='minimal') as engine:
            setpkgcfg(engine, 'minimal', Rpk.TYPE, 'cargo')
            setpkgcfg(engine, 'minimal', Rpk.CARGO_RUST_TOOLCHAIN, 'DummyTc')

            rv = engine.run()
            self.assertTrue(rv)

            cargo_exists.assert_called_once()
            cargo_build.execute.assert_called_once()
            cargo_install.execute.assert_called_once()

            # ensure the rust toolchain was provided in the build arguments
            args = cargo_build.execute.call_args.args[0]
            toolchain_arg = args[0]  # always first
            self.assertEqual(toolchain_arg, '+DummyTc')

            # ensure the rust toolchain was provided in the install arguments
            args = cargo_install.execute.call_args.args[0]
            toolchain_arg = args[0]  # always first
            self.assertEqual(toolchain_arg, '+DummyTc')

    @patch('releng_tool.engine.cargo.install.CARGO')
    @patch('releng_tool.engine.cargo.build.CARGO')
    @patch('releng_tool.packages.pipeline.fetch_post', new=lambda *_args: True)
    @patch.object(CARGO, 'exists', return_value=True)
    def test_engine_pkg_cargo_target_cfg(
        self,
        cargo_exists: MagicMock,
        cargo_build: MagicMock,
        cargo_install: MagicMock,
    ):
        with prepare_testenv(template='minimal') as engine:
            setprjcfg(engine, 'default_cargo_target', 'DummyTarget')
            setpkgcfg(engine, 'minimal', Rpk.TYPE, 'cargo')

            rv = engine.run()
            self.assertTrue(rv)

            cargo_exists.assert_called_once()
            cargo_build.execute.assert_called_once()
            cargo_install.execute.assert_called_once()

            # ensure the target was provided in the build arguments
            args = cargo_build.execute.call_args.args[0]
            self.assertIn('--target', args)

            target_arg_idx = args.index('--target')
            target_idx = target_arg_idx + 1
            self.assertLessEqual(target_idx, len(args))
            target_arg = args[target_idx]
            self.assertEqual(target_arg, 'DummyTarget')

            # ensure the target was provided in the install arguments
            args = cargo_install.execute.call_args.args[0]
            self.assertIn('--target', args)

            target_arg_idx = args.index('--target')
            target_idx = target_arg_idx + 1
            self.assertLessEqual(target_idx, len(args))
            target_arg = args[target_idx]
            self.assertEqual(target_arg, 'DummyTarget')

    @patch('releng_tool.engine.cargo.install.CARGO')
    @patch('releng_tool.engine.cargo.build.CARGO')
    @patch('releng_tool.packages.pipeline.fetch_post', new=lambda *_args: True)
    @patch.object(CARGO, 'exists', return_value=True)
    def test_engine_pkg_cargo_target_default(
        self,
        cargo_exists: MagicMock,
        cargo_build: MagicMock,
        cargo_install: MagicMock,
    ):
        with prepare_testenv(template='minimal') as engine:
            setpkgcfg(engine, 'minimal', Rpk.TYPE, 'cargo')
            setpkgcfg(engine, 'minimal', Rpk.CARGO_TARGET, 'DummyTarget')

            rv = engine.run()
            self.assertTrue(rv)

            cargo_exists.assert_called_once()
            cargo_build.execute.assert_called_once()
            cargo_install.execute.assert_called_once()

            # ensure the target was provided in the build arguments
            args = cargo_build.execute.call_args.args[0]
            self.assertIn('--target', args)

            target_arg_idx = args.index('--target')
            target_idx = target_arg_idx + 1
            self.assertLessEqual(target_idx, len(args))
            target_arg = args[target_idx]
            self.assertEqual(target_arg, 'DummyTarget')

            # ensure the target was provided in the install arguments
            args = cargo_install.execute.call_args.args[0]
            self.assertIn('--target', args)

            target_arg_idx = args.index('--target')
            target_idx = target_arg_idx + 1
            self.assertLessEqual(target_idx, len(args))
            target_arg = args[target_idx]
            self.assertEqual(target_arg, 'DummyTarget')
