from pathlib import Path

import joblib
import pandas as pd

from validation import validate_laptops


class LaptopPricer:
    """Price laptops with a trained model loaded only once."""

    def __init__(self, model) -> None:
        self.model = model

    @classmethod
    def from_path(cls, model_path: str | Path) -> "LaptopPricer":
        """Create a pricer by loading a trained model from a file."""
        model = joblib.load(model_path)
        return cls(model)

    def price(self, laptops: pd.DataFrame) -> pd.DataFrame:
        """Return a copy of the table with a predicted_price_pln column."""
        validate_laptops(laptops)
        result = laptops.copy()
        result["predicted_price_pln"] = self.model.predict(laptops)
        return result
