import pandas as pd
import pytest
from predict import price_laptops


def test_rejects_csv_without_brand(tmp_path, project_dir):
    laptops = pd.DataFrame({
        "age_years": [3],
        "ram_gb": [16],
        "storage_gb": [512],
        "condition": ["good"]
    })

    input_path = tmp_path / "input.csv"
    output_path = tmp_path / "output.csv"
    laptops.to_csv(input_path, index=False)

    with pytest.raises(ValueError):
        price_laptops(
            input_path,
            output_path,
            str(project_dir / "laptop_model.joblib")
        )

    assert not output_path.exists()

def test_rejects_csv_without_rows(tmp_path, project_dir):
    laptops = pd.DataFrame(columns=[
        "age_years", "ram_gb", "storage_gb", "brand", "condition"
    ])

    input_path = tmp_path / "input.csv"
    output_path = tmp_path / "output.csv"
    laptops.to_csv(input_path, index=False)

    with pytest.raises(ValueError):
        price_laptops(
            input_path,
            output_path,
            str(project_dir / "laptop_model.joblib")
        )

    assert not output_path.exists()
    