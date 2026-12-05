# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from releng_tool.exceptions import RelengToolCriticalException
from releng_tool.util.critical import critical_handler
from releng_tool.util.critical import raise_for_critical
from tests import RelengToolTestCase


class TestUtilCritical(RelengToolTestCase):
    def test_util_critical_handler_good_default_fail_false_explicit(self):
        @critical_handler()
        def fn(*, critical=False):  # noqa: ARG001
            return False
        self.assertFalse(fn(critical=False))

    def test_util_critical_handler_good_default_fail_false_implicit(self):
        @critical_handler()
        def fn(*, critical=False):  # noqa: ARG001
            return False
        self.assertFalse(fn())

    def test_util_critical_handler_good_default_fail_true_explicit(self):
        @critical_handler()
        def fn(*, critical=True):  # noqa: ARG001
            return False
        self.assertFalse(fn(critical=False))

    def test_util_critical_handler_good_default_fail_unset_explicit(self):
        @critical_handler()
        def fn(*, critical=None):  # noqa: ARG001
            return False
        self.assertFalse(fn(critical=False))

    def test_util_critical_handler_good_default_fail_unset_implicit(self):
        @critical_handler()
        def fn(*, critical=None):  # noqa: ARG001
            return False
        self.assertFalse(fn())

    def test_util_critical_handler_good_default_success_false_explicit(self):
        @critical_handler()
        def fn(*, critical=False):  # noqa: ARG001
            return True
        self.assertTrue(fn(critical=False))

    def test_util_critical_handler_good_default_success_false_implicit(self):
        @critical_handler()
        def fn(*, critical=False):  # noqa: ARG001
            return True
        self.assertTrue(fn())

    def test_util_critical_handler_good_default_success_true_explicit(self):
        @critical_handler()
        def fn(*, critical=True):  # noqa: ARG001
            return True
        self.assertTrue(fn(critical=False))

    def test_util_critical_handler_good_default_success_true_implicit(self):
        @critical_handler()
        def fn(*, critical=True):  # noqa: ARG001
            return True
        self.assertTrue(fn())

    def test_util_critical_handler_good_default_success_unset(self):
        @critical_handler()
        def fn(*, critical=None):  # noqa: ARG001
            return True
        self.assertTrue(fn())

    def test_util_critical_handler_good_invert_fail_false_explicit(self):
        @critical_handler(invert=True)
        def fn(*, critical=False):  # noqa: ARG001
            return False
        self.assertFalse(fn(critical=False))

    def test_util_critical_handler_good_invert_fail_false_implicit(self):
        @critical_handler(invert=True)
        def fn(*, critical=False):  # noqa: ARG001
            return False
        self.assertFalse(fn())

    def test_util_critical_handler_good_invert_fail_true_explicit(self):
        @critical_handler(invert=True)
        def fn(*, critical=True):  # noqa: ARG001
            return False
        self.assertFalse(fn(critical=False))

    def test_util_critical_handler_good_invert_fail_unset_explicit(self):
        @critical_handler(invert=True)
        def fn(*, critical=None):  # noqa: ARG001
            return False
        self.assertFalse(fn(critical=False))

    def test_util_critical_handler_good_invert_fail_unset_implicit(self):
        @critical_handler(invert=True)
        def fn(*, critical=None):  # noqa: ARG001
            return False
        self.assertFalse(fn())

    def test_util_critical_handler_good_invert_success_false_explicit(self):
        @critical_handler(invert=True)
        def fn(*, critical=False):  # noqa: ARG001
            return True
        self.assertTrue(fn(critical=False))

    def test_util_critical_handler_good_invert_success_false_implicit(self):
        @critical_handler(invert=True)
        def fn(*, critical=False):  # noqa: ARG001
            return True
        self.assertTrue(fn())

    def test_util_critical_handler_good_invert_success_true_explicit(self):
        @critical_handler(invert=True)
        def fn(*, critical=True):  # noqa: ARG001
            return True
        self.assertTrue(fn(critical=False))

    def test_util_critical_handler_good_invert_success_unset(self):
        @critical_handler(invert=True)
        def fn(*, critical=None):  # noqa: ARG001
            return True
        self.assertTrue(fn())

    def test_util_critical_handler_raise_default_true_explicit(self):
        with self.assertRaises(RelengToolCriticalException):
            @critical_handler()
            def fn(*, critical=True):  # noqa: ARG001
                return False
            fn(critical=True)

    def test_util_critical_handler_raise_default_true_implicit(self):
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

    def test_util_critical_handler_raise_invert_true_explicit(self):
        with self.assertRaises(RelengToolCriticalException):
            @critical_handler(invert=True)
            def fn(*, critical=True):  # noqa: ARG001
                return True
            fn(critical=True)

    def test_util_critical_handler_raise_invert_true_implicit(self):
        with self.assertRaises(RelengToolCriticalException):
            @critical_handler(invert=True)
            def fn(*, critical=True):  # noqa: ARG001
                return 1
            fn()

    def test_util_critical_handler_raise_invert_false_explicit_set(self):
        with self.assertRaises(RelengToolCriticalException):
            @critical_handler(invert=True)
            def fn(*, critical=False):  # noqa: ARG001
                return 'value'
            fn(critical=True)

    def test_util_critical_handler_raise_invert_unset_explicit_set(self):
        with self.assertRaises(RelengToolCriticalException):
            @critical_handler(invert=True)
            def fn(*, critical=None):  # noqa: ARG001
                return True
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
