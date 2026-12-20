"""Offline tests for the safe tools (no API key or internet needed).

Run from the project root:  pytest
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tools.calculator import CalculatorError, safe_calculate  # noqa: E402
from tools.file_reader import FileAccessError, read_file_safely  # noqa: E402


def test_basic_math():
    assert safe_calculate("2 + 3 * 4") == 14
    assert safe_calculate("2 ^ 10") == 1024
    assert safe_calculate("(750 - 500) / 500 * 100") == 50


def test_percent_helpers():
    assert safe_calculate("percent_change(500, 750)") == 50
    assert safe_calculate("percent_of(15, 200)") == 30


@pytest.mark.parametrize("bad", [
    "1 / 0", "", "2 +", "__import__('os').system('ls')", "open('x')", "'a' * 5", "9 ** 9 ** 9",
])
def test_calculator_rejects_bad_input(bad):
    with pytest.raises(CalculatorError):
        safe_calculate(bad)


def test_read_sample_file():
    name, text = read_file_safely("research.txt")
    assert name == "research.txt" and "GENERATIVE AI" in text


@pytest.mark.parametrize("bad", ["../.env", "/etc/passwd", "..\\config.py", "missing.txt", "app.py"])
def test_file_reader_blocks_bad_paths(bad):
    with pytest.raises(FileAccessError):
        read_file_safely(bad)
