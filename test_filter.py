import pandas as pd
import pytest

from predict import filter_laptops


def test_rejects_reversed_range():
    laptops = pd.DataFrame(
        {
            "brand": ["Lenovo", "Dell", "HP", "Asus"],
            "predicted_price_pln": [1000, 2000, 2500, 3000],
        }
    )

    with pytest.raises(ValueError):
        filter_laptops(laptops, 3000, 1000)


def test_checks_price_boundaries():
    laptops = pd.DataFrame(
        {
            "brand": ["Lenovo", "Dell", "HP", "Asus"],
            "predicted_price_pln": [1000, 2000, 2500, 3000],
        }
    )

    selected = filter_laptops(laptops, 2500, 3000)
    assert selected["brand"].to_list() == ["Asus"]


def test_equal_limits_return_empty():
    laptops = pd.DataFrame(
        {
            "brand": ["Lenovo", "Dell", "HP", "Asus"],
            "predicted_price_pln": [1000, 2000, 2500, 3000],
        }
    )

    selected = filter_laptops(laptops, 2000, 2000)
    assert selected.empty
