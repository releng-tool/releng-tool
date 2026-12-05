# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from releng_tool.exceptions import RelengToolCriticalException
from releng_tool.util.critical import critical_handler
from releng_tool.util.critical import raise_for_critical
from tests import RelengToolTestCase


class TestUtilCritical(RelengToolTestCase):
    def test_util_critical_handler_noraise_fail_default_false_explicit(self):
        @critical_handler()
        def fn(*, critical=False):  # noqa: ARG001
            return False
        self.assertFalse(fn(critical=False))

    def test_util_critical_handler_noraise_fail_default_false_implicit(self):
        @critical_handler()
        def fn(*, critical=False):  # noqa: ARG001
            return False
        self.assertFalse(fn())

    def test_util_critical_handler_noraise_fail_default_true_explicit(self):
        @critical_handler()
        def fn(*, critical=True):  # noqa: ARG001
            return False
        self.assertFalse(fn(critical=False))

    def test_util_critical_handler_noraise_fail_default_unset_explicit(self):
        @critical_handler()
        def fn(*, critical=None):  # noqa: ARG001
            return False
        self.assertFalse(fn(critical=False))

    def test_util_critical_handler_noraise_fail_default_unset_implicit(self):
        @critical_handler()
        def fn(*, critical=None):  # noqa: ARG001
            return False
        self.assertFalse(fn())

    def test_util_critical_handler_noraise_success_default_set_explicit(self):
        @critical_handler()
        def fn(*, critical=True):  # noqa: ARG001
            return True
        self.assertTrue(fn(critical=False))

    def test_util_critical_handler_noraise_success_default_set_implicit(self):
        @critical_handler()
        def fn(*, critical=True):  # noqa: ARG001
            return True
        self.assertTrue(fn())

    def test_util_critical_handler_noraise_success_default_false_explicit(self):
        @critical_handler()
        def fn(*, critical=False):  # noqa: ARG001
            return True
        self.assertTrue(fn(critical=False))

    def test_util_critical_handler_noraise_success_default_false_implicit(self):
        @critical_handler()
        def fn(*, critical=False):  # noqa: ARG001
            return True
        self.assertTrue(fn())

    def test_util_critical_handler_noraise_success_default_unset(self):
        @critical_handler()
        def fn(*, critical=None):  # noqa: ARG001
            return True
        self.assertTrue(fn())

    def test_util_critical_handler_raise_default_critical_explicit(self):
        with self.assertRaises(RelengToolCriticalException):
            @critical_handler()
            def fn(*, critical=True):  # noqa: ARG001
                return False
            fn(critical=True)

    def test_util_critical_handler_raise_default_critical_implicit(self):
        with self.assertRaises(RelengToolCriticalException):
            @critical_handler()
            def fn(*, critical=True):  # noqa: ARG001
                return False
            fn()

    def test_util_critical_handler_raise_default_false_explicit_set(self):
        with self.assertRaises(RelengToolCriticalException):
            @critical_handler()
            def fn(*, critical=False):  # noqa: ARG001
                return False
            fn(critical=True)

    def test_util_critical_handler_raise_default_unset_explicit_set(self):
        with self.assertRaises(RelengToolCriticalException):
            @critical_handler()
            def fn(*, critical=None):  # noqa: ARG001
                return False
            fn(critical=True)

    def test_util_critical_no_raise_no_flag(self):
        raise_for_critical(flag=False)

    def test_util_critical_no_raise_on_none(self):
        raise_for_critical(None)

    def test_util_critical_raise_no_arg(self):
        with self.assertRaises(RelengToolCriticalException):
            raise_for_critical()

    def test_util_critical_raise_on_flag(self):
        with self.assertRaises(RelengToolCriticalException):
            raise_for_critical(flag=True)

    def test_util_critical_raise_on_result(self):
        with self.assertRaises(RelengToolCriticalException):
            raise_for_critical('error-state')
