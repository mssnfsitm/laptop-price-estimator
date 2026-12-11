import pandas as pd
import pytest

from pricer import LaptopPricer
from validation import LaptopValidationError


class FakeModel:
    def predict(self, laptops: pd.DataFrame) -> list[float]:
        return [1000.0] * len(laptops)


@pytest.fixture
def laptops() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "age_years": [2, 5],
            "ram_gb": [16, 8],
            "storage_gb": [512, 256],
            "brand": ["Dell", "HP"],
            "condition": ["Good", "Good"],
        }
    )


def test_price_adds_predicted_price_column(laptops):
    pricer = LaptopPricer(FakeModel())
    result = pricer.price(laptops)

    assert result["predicted_price_pln"].to_list() == [1000.0, 1000.0]


def test_price_does_not_change_input(laptops):
    pricer = LaptopPricer(FakeModel())
    pricer.price(laptops)

    assert "predicted_price_pln" not in laptops.columns


def test_price_rejects_missing_column(laptops):
    pricer = LaptopPricer(FakeModel())

    with pytest.raises(LaptopValidationError):
        pricer.price(laptops.drop(columns=["condition"]))


def test_from_path_loads_model(project_dir):
    model_path = project_dir / "laptop_model.joblib"

    pricer = LaptopPricer.from_path(model_path)

    assert hasattr(pricer.model, "predict")
