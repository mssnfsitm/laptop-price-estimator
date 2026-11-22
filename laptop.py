from validation import LaptopValidationError

class Laptop:
    """A single laptop with validated data.

    The data is checked when the object is created, so every Laptop
    object always has valid values.

    Args:
        age_years: Age of the laptop in years.
        ram_gb: Amount of RAM in GB.
        storage_gb: Storage capacity in GB.
        brand: Brand of the laptop.

    Raises:
        LaptopValidationError: If the age is negative, RAM or storage
            is less than or equal to zero, or the brand is empty or
            contains only spaces.
    """

    def __init__(self, age_years: int, ram_gb: int, storage_gb: int, brand: str) -> None:
        
        if age_years < 0:
            raise LaptopValidationError("Age cannot be negative.")

        if ram_gb <= 0:
            raise LaptopValidationError("RAM has to be greater than zero.")

        if storage_gb <= 0:
            raise LaptopValidationError("Storage has to be greater than zero.")

        if brand.strip() == "":
            raise LaptopValidationError("Brand cannot be empty.")
        
        self.age_years = age_years
        self.ram_gb = ram_gb
        self.storage_gb = storage_gb
        self.brand = brand

    def __repr__(self) -> str:
        return f"Laptop(brand={self.brand!r}, age_years={self.age_years!r}, ram_gb={self.ram_gb!r}, storage_gb={self.storage_gb!r})"

    def __eq__(self, other) -> bool:
        return self.brand == other.brand and self.age_years == other.age_years and self.ram_gb == other.ram_gb and self.storage_gb == other.storage_gb

