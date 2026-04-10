# py-rust-app/tests/test_rust.py

import pytest
from py_rust_app import sum_squares


class TestRustSumSquares:
    """Тесты для Rust функции sum_squares"""
    
    def test_sum_squares_basic(self):
        assert sum_squares([1, 2, 3]) == 14
    
    def test_sum_squares_empty(self):
        assert sum_squares([]) == 0
    
    def test_sum_squares_negative(self):
        assert sum_squares([-2, 3]) == 13
    
    def test_sum_squares_single(self):
        assert sum_squares([5]) == 25


@pytest.mark.parametrize("numbers,expected", [
    ([1, 2, 3], 14),
    ([], 0),
    ([-2, 3], 13),
    ([5], 25),
])
def test_sum_squares_parametrized(numbers, expected):
    assert sum_squares(numbers) == expected