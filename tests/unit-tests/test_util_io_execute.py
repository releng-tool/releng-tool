# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from releng_tool.exceptions import RelengToolCriticalException
from releng_tool.tool.python import PYTHON
from releng_tool.util.io_execute import execute
from releng_tool.util.io_execute import execute_rv
from releng_tool.util.log import is_verbose
from tests import RelengToolTestCase
from tests import redirect_stdout
import os
import sys
import unittest


class TestUtilIoExecute(RelengToolTestCase):
    @unittest.skipIf(is_verbose(), 'ignore exec check in verbose mode')
    def test_utilio_exec_capture_mode_silent(self):
        out = []
        with redirect_stdout() as stream:
            test_cmd = [sys.executable, '-c', 'print("Hello")']
            result = execute(test_cmd, critical=False, capture=out)
            self.assertTrue(result)
        self.assertEqual(''.join(out), 'Hello')
        self.assertEqual(stream.getvalue().strip(), '')

    @unittest.skipIf(is_verbose(), 'ignore exec check in verbose mode')
    def test_utilio_exec_capture_mode_verbose(self):
        out = []
        with redirect_stdout() as stream:
            test_cmd = [sys.executable, '-c', 'print("Hello")']
            result = execute(test_cmd, quiet=False, critical=False, capture=out)
            self.assertTrue(result)
        self.assertEqual(''.join(out), 'Hello')
        self.assertEqual(stream.getvalue().strip(), 'Hello')

    def test_utilio_exec_empty(self):
        result = execute([], quiet=True, critical=False)
        self.assertFalse(result)

        with self.assertRaises(RelengToolCriticalException):
            execute([])

    def test_utilio_exec_example_python(self):
        test_cmd = [PYTHON.tool, '-c', 'print("Hello")']
        result = execute(test_cmd, quiet=True, critical=False)
        self.assertTrue(result)

        rv, out = execute_rv(PYTHON.tool, '-c', 'print("Hello")')
        self.assertEqual(rv, 0)
        self.assertEqual(out, 'Hello')

    @unittest.skipIf(
        os.getenv('RELENG_SKIP_TEST_EXEC_WHOAMI'),
        'ignore execution check using whoami',
    )
    def test_utilio_exec_example_whoami(self):
        result = execute('whoami', quiet=True, critical=False)
        self.assertTrue(result)

    def test_utilio_exec_none(self):
        result = execute(None, quiet=True, critical=False)
        self.assertFalse(result)

        with self.assertRaises(RelengToolCriticalException):
            execute(None)

        rv, out = execute_rv(None)
        self.assertEqual(rv, 1)
        self.assertFalse(out)

    @unittest.skipIf(is_verbose(), 'ignore exec check in verbose mode')
    def test_utilio_exec_output_capture_default(self):
        with redirect_stdout() as stream:
            test_cmd = [
                sys.executable,
                '-c',
                'import sys; print("Hello", file=sys.stderr); print("World")',
            ]
            result = execute(test_cmd, critical=False)
            self.assertTrue(result)
        self.assertEqual(stream.getvalue().strip(), f'Hello{os.linesep}World')

        rv, out = execute_rv(
            sys.executable,
            '-c',
            'import sys; print("Hello", file=sys.stderr); print("World")',
        )
        self.assertEqual(rv, 0)
        self.assertEqual(out.strip(), 'Hello\nWorld')

        rv, out = execute_rv(
            sys.executable,
            '-c',
            'import sys; print("Hello", file=sys.stderr); print("World")',
            newline=os.linesep,
        )
        self.assertEqual(rv, 0)
        self.assertEqual(out.strip(), f'Hello{os.linesep}World')

    @unittest.skipIf(is_verbose(), 'ignore exec check in verbose mode')
    def test_utilio_exec_output_capture_disable_stderr(self):
        with redirect_stdout() as stream:
            test_cmd = [
                sys.executable,
                '-c',
                'import sys; print("Hello", file=sys.stderr); print("World")',
            ]
            result = execute(test_cmd, critical=False, ignore_stderr=True)
            self.assertTrue(result)
        self.assertEqual(stream.getvalue().strip(), 'World')

        rv, out = execute_rv(
            sys.executable,
            '-c',
            'import sys; print("Hello", file=sys.stderr); print("World")',
            ignore_stderr=True,
        )
        self.assertEqual(rv, 0)
        self.assertEqual(out.strip(), 'World')

    @unittest.skipIf(is_verbose(), 'ignore exec check in verbose mode')
    def test_utilio_exec_output_capture_partial(self):
        with redirect_stdout() as stream:
            test_cmd = [
                sys.executable,
                '-c',
                'print("Partial", end="")',
            ]
            result = execute(test_cmd, critical=False)
            self.assertTrue(result)
        self.assertEqual(stream.getvalue().strip(), 'Partial')

        rv, out = execute_rv(
            sys.executable,
            '-c',
            'print("Partial", end="")',
        )
        self.assertEqual(rv, 0)
        self.assertEqual(out.strip(), 'Partial')

    @unittest.skipIf(is_verbose(), 'ignore exec check in verbose mode')
    def test_utilio_exec_output_quiet(self):
        with redirect_stdout() as stream:
            test_cmd = [sys.executable, '-c', 'print("Hello")']
            result = execute(test_cmd, quiet=True, critical=False)
            self.assertTrue(result)
        self.assertEqual(stream.getvalue().strip(), '')

    @unittest.skipIf(is_verbose(), 'ignore exec check in verbose mode')
    def test_utilio_exec_output_variable_expansion_default(self):
        os.environ['VERIFY_EXPANSION'] = 'abc123'
        with redirect_stdout() as stream:
            test_cmd = [sys.executable, '-c', 'print("$VERIFY_EXPANSION")']
            result = execute(test_cmd, critical=False)
            self.assertTrue(result)
        self.assertEqual(stream.getvalue().strip(), 'abc123')

        rv, out = execute_rv(
            sys.executable,
            '-c',
            'print("$VERIFY_EXPANSION")',
        )
        self.assertEqual(rv, 0)
        self.assertEqual(out.strip(), 'abc123')

    @unittest.skipIf(is_verbose(), 'ignore exec check in verbose mode')
    def test_utilio_exec_output_variable_expansion_disabled(self):
        os.environ['VERIFY_EXPANSION'] = 'abc123'
        with redirect_stdout() as stream:
            test_cmd = [sys.executable, '-c', 'print("$VERIFY_EXPANSION")']
            result = execute(test_cmd, critical=False, expand=False)
            self.assertTrue(result)
        self.assertEqual(stream.getvalue().strip(), '$VERIFY_EXPANSION')

        rv, out = execute_rv(
            sys.executable,
            '-c',
            'print("$VERIFY_EXPANSION")',
            expand=False,
        )
        self.assertEqual(rv, 0)
        self.assertEqual(out.strip(), '$VERIFY_EXPANSION')

    def test_utilio_exec_partial_output(self):
        test_cmd = [PYTHON.tool, '-c', 'print("Partial", end="")']
        result = execute(test_cmd, quiet=True, critical=False)
        self.assertTrue(result)

        rv, out = execute_rv(PYTHON.tool, '-c', 'print("Partial", end="")')
        self.assertEqual(rv, 0)
        self.assertEqual(out, 'Partial')

    def test_utilio_exec_unknown_command(self):
        result = execute(['an_unknown_command'], quiet=True, critical=False)
        self.assertFalse(result)

        with self.assertRaises(RelengToolCriticalException):
            execute(['an_unknown_command'], quiet=True)

        rv, out = execute_rv('an_unknown_command')
        self.assertEqual(rv, 1)
        self.assertFalse(out)
