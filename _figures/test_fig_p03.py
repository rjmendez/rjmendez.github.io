"""python -m pytest _figures/test_fig_p03.py -q  (run from the repo root)"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fig_p03_card import gaps, read_mtd  # noqa: E402

MiB = 1 << 20


def test_measured_table_has_three_gaps_at_their_offsets():
    parts, sizes = read_mtd()
    assert gaps(parts, sizes["flashall"]) == [
        (0x030B0000, 0x005C0000),
        (0x03A70000, 0x00520000),
        (0x03FD0000, 0x00010000),
    ]
    assert parts[-1] == ("config", 0x03FE0000, 0x00020000)
    assert [n for n, _, _ in parts if n in ("flashall", "image", "safeall")] == []


def test_order_of_rows_does_not_matter():
    rows = [("b", 4, 2), ("c", 8, 2), ("a", 0, 2)]           # unsorted on purpose: gaps() sorts
    assert gaps(rows, 12) == [(2, 2), (6, 2), (10, 2)]


def test_leading_gap_and_packed_table():
    assert gaps([("a", 2, 2)], 4) == [(0, 2)]
    assert gaps([("a", 0, 2), ("b", 2, 2)], 4) == []          # adjacent: positive twin of the overlap case


def test_overlap_is_refused():
    with pytest.raises(ValueError, match=r"partitions overlap at 0x1"):
        gaps([("a", 0, 2), ("b", 1, 2)], 4)


def test_partition_past_the_flash_is_refused():
    with pytest.raises(ValueError, match=r"partition b ends at 0x5, past the 0x4 flash"):
        gaps([("a", 0, 2), ("b", 3, 2)], 4)
    assert gaps([("a", 0, 2), ("b", 2, 2)], 4) == []          # ends exactly at the flash end


def test_empty_partition_is_refused():
    with pytest.raises(ValueError, match=r"partition a has size 0"):
        gaps([("a", 0, 0)], 4)
    with pytest.raises(ValueError, match=r"partition a has size -1"):
        gaps([("a", 0, -1)], 4)
    assert gaps([("a", 0, 1)], 4) == [(1, 3)]                 # smallest valid size: positive twin
