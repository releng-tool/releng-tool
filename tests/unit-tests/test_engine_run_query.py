# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from pathlib import Path
from releng_tool import __version__ as releng_version
from releng_tool.apimode import API_STATE
from tests import RelengToolTestCase
from tests import prepare_testenv
from tests import redirect_stdout


class TestEngineQuery(RelengToolTestCase):
    def test_engine_run_query_filter_arg(self):
        config = {
            'action': 'query',
            'action_input': '{OUTPUT_DIR}',
        }

        with prepare_testenv(config=config, template='minimal') as engine:
            with redirect_stdout() as stream:
                rv = engine.run()
            self.assertTrue(rv)

            # verify the output directory was provided
            output = stream.getvalue().strip()
            self.assertEqual(Path(output), Path(engine.opts.out_dir))

    def test_engine_run_query_filter_forward_args(self):
        config = {
            'action': 'query',
        }

        args = [
            '{OUTPUT_DIR}',
        ]

        with prepare_testenv(
                config=config, template='minimal', args=args) as engine:
            with redirect_stdout() as stream:
                rv = engine.run()
            self.assertTrue(rv)

            # verify the output directory was provided
            output = stream.getvalue().strip()
            self.assertEqual(Path(output), Path(engine.opts.out_dir))

    def test_engine_run_query_filter_value(self):
        config = {
            'action': 'query',
            'action_input': f'{releng_version}',
        }

        with prepare_testenv(config=config, template='minimal') as engine:
            with redirect_stdout() as stream:
                rv = engine.run()
            self.assertTrue(rv)

            # verify the version entry was reported
            output = stream.getvalue().strip()
            self.assertEqual(output, f'RELENG_VERSION={releng_version}')

        # verify api state has the filter set
        self.assertIn('query', API_STATE)
        api_query = API_STATE['query']
        self.assertIn('filter', api_query)
        api_query_filter = api_query['filter']
        self.assertEqual(f'{releng_version}', api_query_filter)

    def test_engine_run_query_global_empty(self):
        config = {
            'action': 'query',
        }

        with prepare_testenv(config=config, template='minimal') as engine:
            with redirect_stdout() as stream:
                rv = engine.run()
            self.assertTrue(rv)

            # verify a series of entries are provided
            output = stream.getvalue().strip()
            self.assertIn('MINIMAL_NAME=', output)
            self.assertIn('MINIMAL_VERSION=', output)
            self.assertIn('NJOBS=', output)
            self.assertIn('ROOT_DIR=', output)

        # verify api state has some expected information
        self.assertIn('query', API_STATE)
        api_query = API_STATE['query']
        self.assertIn('result', api_query)
        api_query_results = api_query['result']
        self.assertIn('MINIMAL_VERSION=v1.0', api_query_results)
        self.assertIn('RELENG_QUERY=True', api_query_results)

    def test_engine_run_query_package_empty(self):
        config = {
            'action': 'minimal-query',
        }

        with prepare_testenv(config=config, template='minimal') as engine:
            with redirect_stdout() as stream:
                rv = engine.run()
            self.assertTrue(rv)

            # verify a series of package-specific entries are provided
            output = stream.getvalue().strip()
            self.assertIn('MINIMAL_NAME=', output)
            self.assertIn('MINIMAL_VERSION=', output)
            self.assertNotIn('NJOBS=', output)
            self.assertNotIn('ROOT_DIR=', output)

        # verify api state has some expected information
        self.assertIn('query', API_STATE)
        api_query = API_STATE['query']
        self.assertIn('result', api_query)
        api_query_results = api_query['result']
        self.assertIn('MINIMAL_VERSION=v1.0', api_query_results)
        self.assertNotIn('RELENG_QUERY=True', api_query_results)
