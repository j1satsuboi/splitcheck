
import pytest

from app.services.calculation import (
    split_equally,
    calculate_transfers,
)


def test_split_equally():
    result = split_equally(90000, [1, 2])

    assert result == {
        1: 45000,
        2: 45000,
    }


def test_split_equally_with_remainder():
    result = split_equally(1000, [1, 2, 3])

    assert result == {
        1: 334,
        2: 333,
        3: 333,
    }

    assert sum(result.values()) == 1000


def test_split_equally_rejects_empty_participants():
    with pytest.raises(ValueError):
        split_equally(1000, [])


def test_split_equally_rejects_duplicate_participants():
    with pytest.raises(ValueError):
        split_equally(1000, [1, 1])


def test_split_equally_rejects_zero_amount():
    with pytest.raises(ValueError):
        split_equally(0, [1, 2])


def test_calculate_transfers():
    balances = {
        1: -50000,
        2: -30000,
        3: 80000,
    }

    transfers = calculate_transfers(balances)

    assert len(transfers) == 2

    assert sum(
        transfer["amount_kopecks"]
        for transfer in transfers
    ) == 80000


def test_calculate_transfers_with_zero_balance():
    balances = {
        1: -50000,
        2: 50000,
        3: 0,
    }

    transfers = calculate_transfers(balances)

    assert len(transfers) == 1
    assert transfers[0]["amount_kopecks"] == 50000


def test_calculate_transfers_without_debts():
    balances = {
        1: 0,
        2: 0,
    }

    assert calculate_transfers(balances) == []
