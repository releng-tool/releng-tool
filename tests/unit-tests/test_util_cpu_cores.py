# SPDX-License-Identifier: BSD-2-Clause
# Copyright releng-tool

from releng_tool.util.cpu import calculate_usable_cores
from tests import RelengToolTestCase
from unittest.mock import MagicMock
from unittest.mock import patch


class TestUtilCpuCores(RelengToolTestCase):
    @patch('sys.version_info', (3, 12))
    @patch('os.sched_getaffinity', return_value={0, 1, 2, 3}, create=True)
    @patch('os.cpu_count', return_value=2)
    def test_util_cpu_cores_classic_sched_getaffinity_default(
        self,
        mock_cpu_count: MagicMock,
        mock_affinity: MagicMock,
    ) -> None:
        self.assertEqual(calculate_usable_cores(), 4)
        mock_affinity.assert_called_once()
        mock_cpu_count.assert_not_called()

    @patch('sys.version_info', (3, 12))
    @patch('os.sched_getaffinity', side_effect=AttributeError, create=True)
    @patch('os.cpu_count', return_value=8)
    def test_util_cpu_cores_classic_sched_getaffinity_invalid1(
        self,
        mock_cpu_count: MagicMock,
        mock_affinity: MagicMock,
    ) -> None:
        self.assertEqual(calculate_usable_cores(), 8)
        mock_affinity.assert_called_once()
        mock_cpu_count.assert_called_once()

    @patch('sys.version_info', (3, 12))
    @patch('os.sched_getaffinity', side_effect=OSError, create=True)
    @patch('os.cpu_count', return_value=16)
    def test_util_cpu_cores_classic_sched_getaffinity_invalid2(
        self,
        mock_cpu_count: MagicMock,
        mock_affinity: MagicMock,
    ) -> None:
        self.assertEqual(calculate_usable_cores(), 16)
        mock_affinity.assert_called_once()
        mock_cpu_count.assert_called_once()

    @patch('sys.version_info', (3, 12))
    @patch('os.sched_getaffinity', side_effect=AttributeError, create=True)
    @patch('os.cpu_count', return_value=None)
    def test_util_cpu_cores_fallback(
        self,
        mock_cpu_count: MagicMock,
        mock_affinity: MagicMock,
    ) -> None:
        self.assertEqual(calculate_usable_cores(), 1)
        mock_affinity.assert_called_once()
        mock_cpu_count.assert_called_once()

    @patch('sys.version_info', (3, 13))
    @patch('os.process_cpu_count', return_value=42, create=True)
    def test_util_cpu_cores_modern_default(
        self,
        mock_proc_count: MagicMock,
    ) -> None:
        self.assertEqual(calculate_usable_cores(), 42)
        mock_proc_count.assert_called_once()

    @patch('sys.version_info', (3, 13))
    @patch('os.process_cpu_count', return_value=None, create=True)
    def test_util_cpu_cores_modern_fallback(
        self,
        mock_proc_count: MagicMock,
    ) -> None:
        self.assertEqual(calculate_usable_cores(), 1)
        mock_proc_count.assert_called_once()
