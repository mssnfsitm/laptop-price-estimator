import pandas as pd
import numpy as np

class LaptopValidationError(ValueError):
    """Raised when laptop data is invalid."""

def validate_laptops(laptops: pd.DataFrame) -> None:
    """Check that the laptop table is complete and has valid values.

    Args:
        laptops: Table with laptops to check.

    Raises:
        LaptopValidationError: If the table is empty, a required column
            is missing, RAM, age or storage is not a number or is infinite,
            the age is negative, or RAM or storage is less than or equal to zero.
    """
    if laptops.empty:
        raise LaptopValidationError("Plik nie zawiera laptopów.")
    
    columns = ["age_years", "ram_gb", "storage_gb", "brand", "condition"]
        
    for column in columns:
        if column not in laptops.columns:
            raise LaptopValidationError(f"Brakuje wymaganej kolumny: {column}")

    try:
        ram = pd.to_numeric(laptops["ram_gb"])
    except ValueError as err:
        raise LaptopValidationError("RAM musi być liczbą.") from err

    if np.isinf(ram).any():
        raise LaptopValidationError("RAM musi być skończoną liczbą.")

    if(ram <= 0).any():
        raise LaptopValidationError("RAM musi być większy od zera.")

    try:
        age = pd.to_numeric(laptops["age_years"])
    except ValueError as err:
        raise LaptopValidationError("Wiek musi być liczbą.") from err

    if np.isinf(age).any():
        raise LaptopValidationError("Wiek musi być skończoną liczbą.")

    if(age < 0).any():
        raise LaptopValidationError("Wiek laptopa nie może być ujemny.")

    try:
        storage = pd.to_numeric(laptops["storage_gb"])
    except ValueError as err:
        raise LaptopValidationError("Pojemność dysku musi być liczbą.") from err

    if np.isinf(storage).any():
        raise LaptopValidationError("Pojemność dysku musi być skończoną liczbą.")

    if(storage <= 0).any():
        raise LaptopValidationError("Dysk musi być większy od zera.")