import pandas as pd
import pytest

from validation import validate_laptops


def test_saves_and_read_csv(tmp_path):
    laptops = pd.DataFrame({"brand": ["Lenovo", "Dell"], "ram_gb": [16, 8]})

    csv_path = tmp_path / "laptops.csv"

    laptops.to_csv(csv_path, index=False)
    loaded = pd.read_csv(csv_path)

    pd.testing.assert_frame_equal(loaded, laptops)


def test_reads_csv_with_headers_only(tmp_path):
    laptops = pd.DataFrame(columns=["brand", "ram_gb"])

    csv_path = tmp_path / "empty_laptops.csv"
    laptops.to_csv(csv_path, index=False)
    loaded = pd.read_csv(csv_path)

    assert loaded.empty
    assert loaded.columns.to_list() == ["brand", "ram_gb"]


def test_rejects_csv_without_brand(tmp_path):
    laptops = pd.DataFrame(
        {"age_years": [3], "ram_gb": [16], "storage_gb": [512], "condition": ["good"]}
    )

    csv_path = tmp_path / "missing_brand.csv"
    laptops.to_csv(csv_path, index=False)
    loaded = pd.read_csv(csv_path)

    with pytest.raises(ValueError):
        validate_laptops(loaded)


def test_accepts_csv_with_missing_ram(tmp_path):
    laptops = pd.DataFrame(
        {
            "age_years": [3],
            "ram_gb": [None],
            "storage_gb": [512],
            "condition": ["good"],
            "brand": ["Lenovo"],
        }
    )

    csv_path = tmp_path / "none_ram.csv"
    laptops.to_csv(csv_path, index=False)
    loaded = pd.read_csv(csv_path)

    validate_laptops(loaded)


def test_rejects_csv_with_zero_ram(tmp_path):
    laptops = pd.DataFrame(
        {
            "age_years": [3],
            "ram_gb": [0],
            "storage_gb": [512],
            "condition": ["good"],
            "brand": ["Lenovo"],
        }
    )

    csv_path = tmp_path / "zero_ram.csv"
    laptops.to_csv(csv_path, index=False)
    loaded = pd.read_csv(csv_path)

    with pytest.raises(ValueError):
        validate_laptops(loaded)
