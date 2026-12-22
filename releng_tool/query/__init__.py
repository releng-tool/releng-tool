# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from collections.abc import Mapping
from collections.abc import Sequence
from releng_tool.apimode import API_STATE
from releng_tool.opts import RelengEngineOptions
from releng_tool.packages import pkg_key
from releng_tool.util.log import debug
from releng_tool.util.log import err
from releng_tool.util.log import log
from releng_tool.util.log import verbose
from releng_tool.util.path import P
from string import Formatter
from typing import Any
import traceback


# tuple of environment entry value types we support querying with
ENV_QUERY_TYPES = (
    P,
    bool,
    dict,
    float,
    int,
    list,
    set,
    str,
    tuple,
    type(None),
)


def query(
    opts: RelengEngineOptions,
    script_env: dict[str, Any],
) -> bool:
    """
    request to query information from a project/package

    Provides a means for a user to query some aspect of a releng-tool project
    or package setup. For example, querying what the output path of a given
    package will be.

    Args:
        opts: runtime options
        script_env: script environment information

    Returns:
        ``True`` if a valid query was provided; ``False`` otherwise
    """

    api_data = API_STATE['query'].fetch()
    api_data.setdefault('result', [])

    # ignore entries with variables that we do not query on
    data: dict[str, Any] = {
        k: v
        for k, v in script_env.items()
        if isinstance(v, ENV_QUERY_TYPES) and not k.islower()
    }

    # if a package-specific query, prepare a prefix for the package entry
    if opts.target_action:
        prefix = pkg_key(opts.target_action, '')
    else:
        prefix = ''

    # normalize query filter (if any)
    query_filter = opts.target_action_input or ''
    if isinstance(query_filter, list):
        query_filter = ' '.join(query_filter)

    # if this is a format template string, perform a format and return
    if '{' in query_filter:
        debug('processing query format request')

        fmt = TranslatorFormatter(prefix=prefix)
        try:
            query_value = fmt.vformat(query_filter, (), data)
        except (AttributeError, IndexError, KeyError, TypeError, ValueError):
            debug(f'''\
failed to bind to releng_setup hook

{traceback.format_exc()}''')
            err(f'unexpected format string: {query_filter}')
            return False
        else:
            log(query_value)
            api_data['result'].append(query_value)
            return True

    # will perform a raw query; first, if a package-specific query, filter out
    # any non-applicable entries
    if prefix:
        data = {k: v for k, v in data.items() if k.startswith(prefix)}

    # convert all data to a "final" state
    if query_filter:
        query_filter = query_filter.casefold()
        verbose(f'processing query: {query_filter}')
    else:
        query_filter = ''
        debug('no query filter provided')

    api_data['filter'] = query_filter

    # compile a list of entries
    entries: list[str] = []
    build_str_entries(entries, data, query_filter, '')

    # log the list of found query entries
    for entry in sorted(entries):
        log(entry)

    # success if we had any found entries
    return bool(entries)


def build_str_entries(
    entries: list[str],
    data: dict[str, Any],
    query: str,
    prefix: str,
) -> None:
    """
    compile a list of filtered string entries based off data set/query

    This call accepts data which typically origins from a dictionary holding
    various key-value entries. The resulting entries will be a series of
    "KEY=VALUE" items. When a value is detected to be another dictionary or
    list type, they will be processed in a way where the key value will be
    prefixed based on the parent key. For example, "KEY__SUBKEY=VALUE".

    Args:
        entries: the list to populate
        data: the data to processing
        query: the query to filter content with
        prefix: the prefix expected to add for key-value pairs
    """

    if isinstance(data, dict):
        for k, v in data.items():
            sub_prefix = f'{prefix}__' if prefix else ''
            build_str_entries(entries, v, query, f'{sub_prefix}{k}')
    elif isinstance(data, (list, set, tuple)):
        for v in data:
            build_str_entries(entries, v, query, f'{prefix}')
    else:
        entry = f'{prefix}={translate(data)}'

        if not query or query in entry.casefold():
            entries.append(entry)
            API_STATE['query']['result'].append(entry)


def translate(
    value: object,
) -> str:
    """
    translate a query value to an appropriate display value

    Args:
        value: the value to translate

    Returns:
        the translated value
    """

    match value:
        case P():
            return value.as_posix()

        case dict():
            return '\n'.join(f'{k}={translate(v)}' for k, v in value.items())

        case list() | set() | tuple():
            return '\n'.join(str(translate(v)) for v in value)

        case None:
            return ''

        case _:
            return str(value)


class TranslatorFormatter(Formatter):
    def __init__(
        self,
        prefix: str = '',
    ) -> None:
        """
        a translator formatter

        Provides a formatter class which can auto-translate field values. If
        a prefix is configured, the prefix value will be expected for all
        field entries provided by the format template. For example, if
        "{BUILD_DIR}" is provided, the formatted will look for a field named
        "{<PREFIX>BUILD_DIR}".

        Args:
            prefix (optional): the prefix to use for any fields
        """

        super().__init__()
        self.prefix = prefix

    def get_field(
        self,
        field_name: str,
        args: Sequence[Any],
        kwargs: Mapping[str, Any],
    ) -> tuple[object, str | int]:
        """
        override of a formatter's get_field

        Provides an override of `get_field` that supports prefix injection
        and value translation.

        Args:
            field_name: the field name being processed
            args: arguments to pass into the base get_field
            kwargs: key-value arguments to pass into the base get_field
        """

        field_name = f'{self.prefix}{field_name}'
        obj, used_key = super().get_field(field_name, args, kwargs)
        return translate(obj), used_key
