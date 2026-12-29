# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from collections.abc import Sequence
from releng_tool.defs import VOID
from types import UnionType
from typing import Never
from typing import TypeVar
from typing import cast


T = TypeVar('T')
ClassInfo = type[T] | tuple[type[T], ...] | UnionType


def interpret_dict(
    obj: object,
    classinfo: ClassInfo[T],
) -> dict[str, T | None] | None:
    """
    interpret a dictionary for a class hint, if any, from the provided object

    This call will return a dictionary based on the provided object. If a
    dictionary is provided, typically the same dictionary is returned. All
    keys in the resulting dictionary will be of a str class type. All values
    in the resulting dictionary will be of a class type based on the provided
    class hint. If any object is of a non-matching class type, this call
    will always return ``None``. Providing an empty dictionary will return
    the same dictionary.

    Args:
        obj: the object to interpret
        classinfo: the class hint

    Returns:
        dictionary of zero or more entries; otherwise ``None``
    """

    if not isinstance(obj, dict):
        return None

    for key, value in obj.items():
        if not isinstance(key, str):
            return None

        if value is not None and not isinstance(value, classinfo):
            return None

    return obj


def interpret_opts(
    obj: object,
    classinfo: ClassInfo[T],
) -> dict[object, T | frozenset[Never] | None] | None:
    """
    interpret a dictionary of option values with a class hint

    This call will return a dictionary based on the provided object. If a
    dictionary is provided, typically the same dictionary is returned. All
    keys in the resulting dictionary will be of a str class type. All values
    in the resulting dictionary will be of a class type based on the provided
    class hint or a ``VOID`` value. If any object is of a non-matching
    class type, this call will always return ``None``. Providing an empty
    dictionary will return the same dictionary.

    An option value is a string-based key which may or may not have
    an associated value assigned to it. The value will either be set to an
    expected type, hold a ``VOID`` value indicating the option does not
    associate with a given value or holds a ``None`` value typically
    indicating the option does not apply (e.g. "subject to removal").

    For example, the option ``--opt`` has a value of ``val``:

        {
            '--opt': 'val',
        }

    Where the option ``--flag`` has no value associated to it:

        {
            '--flag': VOID,
        }

    And the option ``--flag`` indicates the flag should not be used:

        {
            '--flag': None,
        }

    Args:
        obj: the object to interpret
        classinfo: the class hint

    Returns:
        dictionary of options; otherwise ``None``
    """

    if isinstance(obj, dict):
        rv = interpret_dict(obj, classinfo)
        return cast(dict[object, T | frozenset[Never] | None] | None, rv)

    if isinstance(obj, classinfo):
        return {
            obj: VOID,
        }

    if isinstance(obj, Sequence):
        seq = cast(Sequence[object], obj)
        if all(isinstance(child, classinfo) for child in seq):
            return dict.fromkeys(seq, VOID)

    return None


def interpret_seq(
    obj: object,
    classinfo: ClassInfo[T],
) -> Sequence[T] | None:
    """
    interpret a sequence for a class hint, if any, from the provided object

    This call will return a sequence based on the provided object(s). If a
    sequence is provided, typically the same sequence is returned. If a single
    object is provided, it will be returned as an entry of a new sequence.
    All objects in the resulting sequence will be of a class type based on the
    provided class hint. If any object is of a non-matching class type, this
    call will always return ``None``. Providing an empty sequence will return
    the same sequence.

    Args:
        obj: the object to interpret
        classinfo: the class hint

    Returns:
        sequence of zero or more objects; otherwise ``None``
    """

    if isinstance(obj, classinfo):
        return [obj]

    if isinstance(obj, Sequence):
        seq = cast(Sequence[object], obj)
        if all(isinstance(child, classinfo) for child in seq):
            return cast(Sequence[T], seq)

    return None
