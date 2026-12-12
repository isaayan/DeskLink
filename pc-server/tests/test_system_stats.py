import sys
import unittest
from collections import namedtuple
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import system_stats  # noqa: E402

Reading = namedtuple("Reading", "label current high critical")


class SystemStatsTests(unittest.TestCase):
    def test_reads_nvidia_cards_and_skips_broken_lines(self):
        cards = system_stats.parse_nvidia(
            "NVIDIA GeForce RTX 4060 Laptop GPU, 12, 44, 1478, 8188\nnot, a, card\nX, n/a, 1, 2, 3\n"
        )
        self.assertEqual(len(cards), 1)
        self.assertEqual(cards[0]["name"], "NVIDIA GeForce RTX 4060 Laptop GPU")
        self.assertEqual((cards[0]["load"], cards[0]["temp"]), (12.0, 44.0))
        self.assertEqual(cards[0]["mem_total"], 8188 * 1024 * 1024)

    def test_picks_the_hottest_processor_sensor(self):
        readings = {"acpitz": [Reading("", 40, 0, 0)], "coretemp": [Reading("", 51, 0, 0), Reading("", 63.4, 0, 0)]}
        self.assertEqual(system_stats.pick_cpu_temp(readings), 63.4)
        self.assertIsNone(system_stats.pick_cpu_temp({"coretemp": [Reading("", 0, 0, 0)]}))

    def test_snapshot_has_numbers_only(self):
        stats = system_stats.SystemStats()
        with patch.object(stats, "_nvidia", None):
            snap = stats.snapshot()
        self.assertEqual(snap["type"], "stats")
        for key in ("cpu", "ram", "disk", "net", "uptime"):
            self.assertIn(key, snap)
        self.assertTrue(0 <= snap["cpu"] <= 100)

    def test_many_phones_asking_at_once_share_one_reading(self):
        stats = system_stats.SystemStats()
        with patch.object(stats, "_read", wraps=stats._read) as read:
            stats.snapshot()
            stats.snapshot()
            stats.snapshot()
        self.assertEqual(read.call_count, 1)

    def test_missing_nvidia_tool_means_no_cards(self):
        stats = system_stats.SystemStats()
        stats._nvidia = "nvidia-smi-that-does-not-exist"
        stats._gpu_at = -100
        self.assertEqual(stats._gpus(0), [])


if __name__ == "__main__":
    unittest.main()
