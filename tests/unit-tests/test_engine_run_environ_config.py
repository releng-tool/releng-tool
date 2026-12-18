# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from contextlib import redirect_stdout
from io import StringIO
from releng_tool.util.ci_build_id import BUILD_ID_MAP
from tests import RelengToolTestCase
from tests import prepare_testenv
from tests import prepare_workdir
from unittest.mock import patch
import os


class TestEngineRunEnvironConfig(RelengToolTestCase):
    def setUp(self):
        # clear environment to avoid any implicit build-id detection in ci
        for key in BUILD_ID_MAP:
            os.environ.pop(key, None)

    def test_engine_run_environ_cfg_assets_container_default(self):
        with prepare_workdir() as out_dir:
            os.environ['RELENG_GLOBAL_ASSETS_CONTAINER_DIR'] = out_dir

            with prepare_testenv() as engine:
                mocked_project_name = os.path.basename(engine.opts.root_dir)
                expected_assets_dir = os.path.join(out_dir, mocked_project_name)
                expected_cache_dir = os.path.join(expected_assets_dir, 'cache')
                expected_dl_dir = os.path.join(expected_assets_dir, 'dl')

                self.assertEqual(engine.opts.cache_dir, expected_cache_dir)
                self.assertEqual(engine.opts.dl_dir, expected_dl_dir)

    def test_engine_run_environ_cfg_assets_container_ignore(self):
        with prepare_workdir() as assets_dir, prepare_workdir() as out_dir:
            os.environ['RELENG_GLOBAL_ASSETS_CONTAINER_DIR'] = out_dir
            os.environ['RELENG_ASSETS_DIR'] = assets_dir

            with prepare_testenv() as engine:
                expected_cache_dir = os.path.join(assets_dir, 'cache')
                expected_dl_dir = os.path.join(assets_dir, 'dl')
                self.assertEqual(engine.opts.cache_dir, expected_cache_dir)
                self.assertEqual(engine.opts.dl_dir, expected_dl_dir)

    def test_engine_run_environ_cfg_assets_dir(self):
        with prepare_workdir() as assets_dir:
            os.environ['RELENG_ASSETS_DIR'] = assets_dir

            with prepare_testenv() as engine:
                expected_cache_dir = os.path.join(assets_dir, 'cache')
                expected_dl_dir = os.path.join(assets_dir, 'dl')
                self.assertEqual(engine.opts.cache_dir, expected_cache_dir)
                self.assertEqual(engine.opts.dl_dir, expected_dl_dir)

    def test_engine_run_environ_cfg_build_id_standard_invalid_type(self):
        os.environ['RELENG_BUILD_ID'] = 'some-value'

        with prepare_testenv() as engine:
            self.assertIsNone(engine.opts.build_id)

    def test_engine_run_environ_cfg_build_id_standard_invalid_value(self):
        os.environ['RELENG_BUILD_ID'] = '-1'

        with prepare_testenv() as engine:
            self.assertIsNone(engine.opts.build_id)

    def test_engine_run_environ_cfg_build_id_standard_set(self):
        os.environ['RELENG_BUILD_ID'] = '42'

        with prepare_testenv() as engine:
            self.assertEqual(engine.opts.build_id, 42)

    def test_engine_run_environ_cfg_build_id_vendor_ignored(self):
        os.environ['RELENG_BUILD_ID_NO_IMPLICIT'] = '1'
        os.environ['JENKINS_URL'] = '1'
        os.environ['BUILD_NUMBER'] = '4'

        with prepare_testenv() as engine:
            self.assertIsNone(engine.opts.build_id)

    def test_engine_run_environ_cfg_build_id_vendor_invalid_type(self):
        os.environ['JENKINS_URL'] = '1'
        os.environ['BUILD_NUMBER'] = 'some-value'

        with prepare_testenv() as engine:
            self.assertIsNone(engine.opts.build_id)

    def test_engine_run_environ_cfg_build_id_vendor_invalid_value(self):
        os.environ['JENKINS_URL'] = '1'
        os.environ['BUILD_NUMBER'] = '-1'

        with prepare_testenv() as engine:
            self.assertIsNone(engine.opts.build_id)

    def test_engine_run_environ_cfg_build_id_vendor_set(self):
        os.environ['JENKINS_URL'] = '1'
        os.environ['BUILD_NUMBER'] = '4'

        with prepare_testenv() as engine:
            self.assertEqual(engine.opts.build_id, 4)

    def test_engine_run_environ_cfg_build_variant(self):
        os.environ['RELENG_BUILD_VARIANT'] = 'some.variant-value'

        with prepare_testenv() as engine:
            self.assertEqual(engine.opts.build_variant, 'some.variant-value')

    def test_engine_run_environ_cfg_cache_dir(self):
        with prepare_workdir() as cache_dir:
            os.environ['RELENG_CACHE_DIR'] = cache_dir

            with prepare_testenv() as engine:
                self.assertEqual(engine.opts.cache_dir, cache_dir)

    def test_engine_run_environ_cfg_dl_dir(self):
        with prepare_workdir() as dl_dir:
            os.environ['RELENG_DL_DIR'] = dl_dir

            with prepare_testenv() as engine:
                self.assertEqual(engine.opts.dl_dir, dl_dir)

    def test_engine_run_environ_cfg_images_dir(self):
        with prepare_workdir() as images_dir:
            os.environ['RELENG_IMAGES_DIR'] = images_dir

            with prepare_testenv() as engine:
                self.assertEqual(engine.opts.images_dir, images_dir)

    def test_engine_run_environ_cfg_lint_max_version_invalid(self):
        os.environ['RELENG_LINT_MAX_VERSION'] = 'some-value'
        stdout = StringIO()

        with redirect_stdout(stdout), prepare_testenv() as engine:
            self.assertIsNone(engine.opts.lint_max_version)

        self.assertIn('RELENG_LINT_MAX_VERSION', stdout.getvalue())

    def test_engine_run_environ_cfg_lint_max_version_valid(self):
        os.environ['RELENG_LINT_MAX_VERSION'] = '1.2.3'

        with prepare_testenv() as engine:
            self.assertEqual(engine.opts.lint_max_version, [1, 2, 3])

    def test_engine_run_environ_cfg_out_container_dir(self):
        with prepare_workdir() as out_dir:
            os.environ['RELENG_GLOBAL_OUTPUT_CONTAINER_DIR'] = out_dir

            with prepare_testenv() as engine:
                mocked_project_name = os.path.basename(engine.opts.root_dir)
                expected_outdir = os.path.join(out_dir, mocked_project_name)
                self.assertEqual(engine.opts.out_dir, expected_outdir)

                expected_images_dir = os.path.join(expected_outdir, 'images')
                self.assertEqual(engine.opts.images_dir, expected_images_dir)

    def test_engine_run_environ_cfg_out_container_images_flag_default(self):
        with prepare_workdir() as out_dir:
            os.environ['RELENG_GLOBAL_OUTPUT_CONTAINER_DIR'] = out_dir
            os.environ['RELENG_GLOBAL_OUTPUT_CONTAINER_NO_IMAGES'] = '1'

            with prepare_testenv() as engine:
                mocked_project_name = os.path.basename(engine.opts.root_dir)
                expected_outdir = os.path.join(out_dir, mocked_project_name)
                self.assertEqual(engine.opts.out_dir, expected_outdir)

                output_dir = os.path.join(engine.opts.root_dir, 'output')
                expected_images_dir = os.path.join(output_dir, 'images')
                self.assertEqual(engine.opts.images_dir, expected_images_dir)

    def test_engine_run_environ_cfg_out_container_images_flag_ignore(self):
        with prepare_workdir() as images_dir, prepare_workdir() as out_dir:
            os.environ['RELENG_GLOBAL_OUTPUT_CONTAINER_DIR'] = out_dir
            os.environ['RELENG_GLOBAL_OUTPUT_CONTAINER_NO_IMAGES'] = '1'
            os.environ['RELENG_IMAGES_DIR'] = images_dir

            with prepare_testenv() as engine:
                mocked_project_name = os.path.basename(engine.opts.root_dir)
                expected_outdir = os.path.join(out_dir, mocked_project_name)
                self.assertEqual(engine.opts.out_dir, expected_outdir)

                self.assertEqual(engine.opts.images_dir, images_dir)

    def test_engine_run_environ_cfg_out_dir(self):
        with prepare_workdir() as out_dir:
            os.environ['RELENG_OUTPUT_DIR'] = out_dir

            with prepare_testenv() as engine:
                self.assertEqual(engine.opts.out_dir, out_dir)

    def test_engine_run_environ_cfg_parallel_level_ignored(self):
        os.environ['RELENG_PARALLEL_LEVEL'] = 'invalid'

        with prepare_testenv() as engine:
            self.assertGreater(engine.opts.jobs, 0)

    def test_engine_run_environ_cfg_parallel_level_set_negative1(self):
        os.environ['RELENG_PARALLEL_LEVEL'] = '-75'

        opts_cls = 'releng_tool.opts.RelengEngineOptions'
        with patch(f'{opts_cls}._calculate_physical_cores', return_value=100):
            with prepare_testenv() as engine:
                self.assertEqual(engine.opts.jobs, 25)
                self.assertEqual(engine.opts.jobsconf, -75)

    def test_engine_run_environ_cfg_parallel_level_set_negative2(self):
        os.environ['RELENG_PARALLEL_LEVEL'] = '-10'

        opts_cls = 'releng_tool.opts.RelengEngineOptions'
        with patch(f'{opts_cls}._calculate_physical_cores', return_value=5):
            with prepare_testenv() as engine:
                self.assertEqual(engine.opts.jobs, 1)
                self.assertEqual(engine.opts.jobsconf, -10)

    def test_engine_run_environ_cfg_parallel_level_set_positive(self):
        os.environ['RELENG_PARALLEL_LEVEL'] = '42'

        with prepare_testenv() as engine:
            self.assertEqual(engine.opts.jobs, 42)
            self.assertEqual(engine.opts.jobsconf, 42)
