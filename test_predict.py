import pandas as pd

from predict import price_laptops


def test_creates_priced_csv(tmp_path, project_dir):
    laptops = pd.DataFrame(
        {
            "age_years": [3, 5],
            "ram_gb": [16, 8],
            "storage_gb": [512, 256],
            "brand": ["Lenovo", "Dell"],
            "condition": ["good", "worn"],
        }
    )

    input_path = tmp_path / "input.csv"
    output_path = tmp_path / "output.csv"
    laptops.to_csv(input_path, index=False)

    result = price_laptops(
        input_path, output_path, str(project_dir / "laptop_model.joblib")
    )
    assert output_path.exists()
    assert result.shape[0] == 2
    assert "predicted_price_pln" in result.columns

    loaded = pd.read_csv(output_path)
    pd.testing.assert_frame_equal(loaded, result)
