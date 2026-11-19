import pandas as pd

def filter_laptops(
    laptops: pd.DataFrame,
    min_price: float,
    max_price: float | None = None
    ) -> pd.DataFrame:
    """Return the table with laptops that meet the requirements.

    Args:
        laptops: Table with laptops.
        min_price: Minimal possible price, exclusive value.
        max_price: Maximal possible price, (None no-limit), inclusive value.

    Returns:
        Laptops that fit.

    Raises:
        ValueError: If maximal price is lower than minimal price.
    """

    if max_price is not None and max_price < min_price:
        raise ValueError("Górna granica nie może być mniejsza od dolnej.")

    filtered_laptops = laptops[
        laptops["predicted_price_pln"] > min_price
    ]

    if max_price is not None:
        filtered_laptops = filtered_laptops[
            filtered_laptops["predicted_price_pln"] <= max_price
        ]

    return filtered_laptops