import pandas as pd
import pytest

from predict import validate_laptops
from validation import LaptopValidationError


def test_rejects_empty_table():
    laptops = pd.DataFrame()

    with pytest.raises(ValueError):
        validate_laptops(laptops)


def test_rejects_missing_brand():
    laptops = pd.DataFrame(
        {"age_years": [3], "ram_gb": [16], "storage_gb": [512], "condition": ["good"]}
    )

    with pytest.raises(ValueError):
        validate_laptops(laptops)


def test_accepts_valid_table():
    laptops = pd.DataFrame(
        {
            "age_years": [3],
            "ram_gb": [16],
            "storage_gb": [512],
            "brand": ["Lenovo"],
            "condition": ["good"],
        }
    )

    validate_laptops(laptops)


def test_accepts_missing_ram_value():
    laptops = pd.DataFrame(
        {
            "age_years": [3],
            "ram_gb": [None],
            "storage_gb": [512],
            "brand": ["Lenovo"],
            "condition": ["good"],
        }
    )

    validate_laptops(laptops)


def test_rejects_missing_ram_column():
    laptops = pd.DataFrame(
        {
            "age_years": [3],
            "storage_gb": [512],
            "brand": ["Lenovo"],
            "condition": ["good"],
        }
    )

    with pytest.raises(ValueError):
        validate_laptops(laptops)


def test_accepts_missing_brand_value():
    laptops = pd.DataFrame(
        {
            "age_years": [3],
            "ram_gb": [16],
            "storage_gb": [512],
            "brand": [None],
            "condition": ["good"],
        }
    )

    validate_laptops(laptops)


def test_rejects_negative_age():
    laptops = pd.DataFrame(
        {
            "age_years": [-3],
            "ram_gb": [16],
            "storage_gb": [512],
            "brand": ["Lenovo"],
            "condition": ["good"],
        }
    )

    with pytest.raises(ValueError):
        validate_laptops(laptops)


def test_accepts_zero_age():
    laptops = pd.DataFrame(
        {
            "age_years": [0],
            "ram_gb": [16],
            "storage_gb": [512],
            "brand": ["Lenovo"],
            "condition": ["good"],
        }
    )
    validate_laptops(laptops)


def test_rejects_negative_age_in_second_row():
    laptops = pd.DataFrame(
        {
            "age_years": [3, -1],
            "ram_gb": [16, 8],
            "storage_gb": [512, 256],
            "brand": ["Lenovo", "Dell"],
            "condition": ["good", "worn"],
        }
    )

    with pytest.raises(ValueError):
        validate_laptops(laptops)


@pytest.mark.parametrize("ram", [0, -8])
def test_rejects_invalid_ram(ram):
    laptops = pd.DataFrame(
        {
            "age_years": [3],
            "ram_gb": [ram],
            "storage_gb": [512],
            "brand": ["Lenovo"],
            "condition": ["good"],
        }
    )

    with pytest.raises(ValueError):
        validate_laptops(laptops)


@pytest.mark.parametrize("ram", [4, 8, 16, None])
def test_ram(ram):
    laptops = pd.DataFrame(
        {
            "age_years": [3],
            "ram_gb": [ram],
            "storage_gb": [512],
            "brand": ["Lenovo"],
            "condition": ["good"],
        }
    )

    validate_laptops(laptops)


@pytest.mark.parametrize("storage", [0, -256])
def test_storage_error(storage):
    laptops = pd.DataFrame(
        {
            "age_years": [3],
            "ram_gb": [16],
            "storage_gb": [storage],
            "brand": ["Lenovo"],
            "condition": ["good"],
        }
    )

    with pytest.raises(ValueError):
        validate_laptops(laptops)


@pytest.mark.parametrize("storage", [256, 512, None])
def test_storage(storage):
    laptops = pd.DataFrame(
        {
            "age_years": [3],
            "ram_gb": [16],
            "storage_gb": [storage],
            "brand": ["Lenovo"],
            "condition": ["good"],
        }
    )

    validate_laptops(laptops)


def test_ram_1():
    laptops = pd.DataFrame(
        {
            "age_years": [3, 3, 3],
            "ram_gb": [16, None, 0],
            "storage_gb": [512, 512, 512],
            "brand": ["Lenovo", "Lenovo", "Lenovo"],
            "condition": ["good", "good", "good"],
        }
    )

    with pytest.raises(ValueError):
        validate_laptops(laptops)


def test_ram_2():
    laptops = pd.DataFrame(
        {
            "age_years": [3, 3, 3],
            "ram_gb": [16, None, 8],
            "storage_gb": [512, 512, 512],
            "brand": ["Lenovo", "Lenovo", "Lenovo"],
            "condition": ["good", "good", "good"],
        }
    )

    validate_laptops(laptops)


@pytest.mark.parametrize("ram", ["16GB", "abc", float("inf")])
def test_rejects_bad_ram_value(ram):
    laptops = pd.DataFrame(
        {
            "age_years": [3],
            "ram_gb": [ram],
            "storage_gb": [512],
            "brand": ["Lenovo"],
            "condition": ["good"],
        }
    )
    with pytest.raises(ValueError):
        validate_laptops(laptops)


@pytest.mark.parametrize(
    "column, value",
    [
        ("age_years", "abc"),
        ("age_years", float("inf")),
        ("storage_gb", "abc"),
        ("storage_gb", float("inf")),
    ],
)
def test_rejects_bad_age_and_storage(column, value):
    laptops = pd.DataFrame(
        {
            "age_years": [3],
            "ram_gb": [16],
            "storage_gb": [512],
            "brand": ["Lenovo"],
            "condition": ["good"],
        }
    )
    laptops[column] = [value]

    with pytest.raises(LaptopValidationError):
        validate_laptops(laptops)
