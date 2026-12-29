# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool
#
# Note: if looking for API extension support, see the `api/` folder instead.

from releng_tool import __version__ as releng_version
from typing import Any
from typing import Self
import json


class ApiState(dict[str, Any]):
    def __init__(
        self,
    ) -> None:
        """
        an api state tracker

        Class which holds API state information through the lifecycle of a
        releng-tool execution.

        Attributes:
            state: the api state
        """
        self.reset()

    def __missing__(
        self,
        key: str,
    ) -> "ApiSubState":
        """
        create and store an api sub-state for a missing key

        Args:
            key: the key that is missing

        Returns:
            the new sub-state for this key
        """
        value = self[key] = ApiSubState()
        return value

    def reset(
        self,
    ) -> None:
        """
        reset the state of the api
        """
        self.clear()

        # always have a code response (assume success)
        self['code'] = 0

        # always track the active version in the state
        self['releng-tool'] = releng_version

    def __str__(
        self,
    ) -> str:
        """
        return a json string representing the active api state

        Returns:
            a json string
        """
        return json.dumps(self, indent=4, cls=ApiStateEncoder)


class ApiSubState(dict[str, Any]):
    def fetch(
        self,
    ) -> Self:
        """
        return this sub-state instance

        Returns:
            the instance
        """
        return self

    def __missing__(
        self,
        key: str,
    ) -> "ApiSubState":
        """
        create and store an api sub-state for a missing key

        Args:
            key: the key that is missing

        Returns:
            the new sub-state for this key
        """
        value = self[key] = type(self)()
        return value


class ApiStateEncoder(json.JSONEncoder):
    def default(
        self,
        obj: Any,  # noqa: ANN401
    ) -> Any:  # noqa: ANN401
        """
        converts unsupported objects into json-serializable values

        An API output is a JSON-compatible string. releng-tool may populate
        its internal state class with objects which are not serializable into
        a JSON string. This encoders handles any required encoding.

        Args:
            obj: object to ensure is serializable

        Returns:
            json-serializable values of the provided object
        """

        # all sets are converted into sorted lists
        if isinstance(obj, set):
            return sorted(obj)

        return super().default(obj)


# global api state various components can populate into
API_STATE = ApiState()
