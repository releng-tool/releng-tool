# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from collections.abc import Callable
from collections.abc import Iterable
from releng_tool.exceptions import RelengToolException
from typing import Generic
from typing import TypeVar


T = TypeVar('T')


class TopologicalSorter(Generic[T]):
    def __init__(
        self,
        sort_func: Callable[[T], Iterable[T]],
    ) -> None:
        """
        utility used to generate a topological sorted list

        The goal of this utility is to generate a topological sorted list
        (using depth-first search) based on one or more provided nodes in a
        prepared graph. When ``sort`` is invoked, the sorter will check the
        graph to leaf nodes and visit nodes until a sorted list can be
        returned. Leaf nodes are determined by the provided sorting function
        ``sort_func`` which will expect a returned collection of leaf nodes
        for an object in  a graph.

        This sorting method will return an order prioritizing leaf nodes
        instead of parent nodes. The sorter can handle being passed multiple
        nodes in a graph at any time; however, only if the graph's structure
        does not change (i.e. graph edges are not changed).

        Args:
            sort_func: a function to return leaf nodes for a node being
                visited during the sorting process

        Attributes:
            sorted: list of currently sorted objects
        """
        self.sorted: list[T] = []
        self._sort_chain: list[str] = []
        self._sort_func = sort_func
        self._state: dict[T, str] = {}

    def sort(
        self,
        obj: T,
    ) -> list[T]:
        """
        generate/update a topological sorted list from a object in a graph

        From a provided graph object ``obj``, a topological sorted (depth-first
        search) list will be updated and returned. This sort call can be invoked
        multiple times.

        Args:
            obj: vertex in a graph to sort from

        Returns:
            sorted list of objects

            The returned list of objects should not be directly modified until
            all sorting calls (if multiple sort operations a desired) are
            completed.

        Raises:
            CyclicTopologicalSortError: cyclic graph has been detected
        """

        self._sort_chain = []
        self._visit(obj)

        return self.sorted

    def reset(
        self,
    ) -> None:
        """
        reset the state of the sorter

        Resets tracked state information contained in the sorter and clears the
        known sorted list of vertices.
        """
        self.sorted = []
        self._state = {}

    def _visit(
        self,
        obj: T,
    ) -> None:
        """
        depth-first search topological sort visit call

        From a provided graph object ``obj``, a topological sorted (depth-first
        search) list will be updated and returned. This sort call can be invoked
        multiple times.

        Args:
            obj: vertex in a graph to sort from

        Raises:
            CyclicTopologicalSortError: cyclic graph has been detected
        """

        self._sort_chain.append(str(obj))

        if obj not in self._state:
            self._state[obj] = ''

        if self._state[obj] == 'P':
            return

        if self._state[obj] == 'T':
            raise CyclicTopologicalSortError(' -> '.join(self._sort_chain))

        self._state[obj] = 'T'

        for child in self._sort_func(obj):
            self._visit(child)

        self._state[obj] = 'P'
        self.sorted.append(obj)


class CyclicTopologicalSortError(RelengToolException):
    """
    raised when a cyclic sort event was detected
    """
    def __init__(
        self,
        path: str,
    ) -> None:
        super().__init__()
        self.path = path
