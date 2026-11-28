from dataclasses import dataclass

from validation import LaptopValidationError


@dataclass(frozen=True)
class Laptop:
    """A single laptop with validated data.

    The data is checked when the object is created, so every Laptop
    object always has valid values. The object is frozen: its fields
    cannot be changed after creation (use dataclasses.replace instead).
    Use Laptop.from_dict() to create a laptop from a dictionary,
    for example a row from a CSV file.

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

    age_years: int
    ram_gb: int
    storage_gb: int
    brand: str

    def __post_init__(self) -> None:

        if self.age_years < 0:
            raise LaptopValidationError(
                f"Age cannot be negative, got {self.age_years}."
            )

        if self.ram_gb <= 0:
            raise LaptopValidationError(
                f"RAM has to be greater than zero, got {self.ram_gb}."
            )

        if self.storage_gb <= 0:
            raise LaptopValidationError(
                f"Storage has to be greater than zero, got {self.storage_gb}."
            )

        if self.brand.strip() == "":
            raise LaptopValidationError("Brand cannot be empty.")

    @classmethod
    def from_dict(cls, data: dict) -> "Laptop":
        """Create a laptop from a dictionary with laptop data.

        Args:
            data: Dictionary with the keys age_years, ram_gb,
                storage_gb and brand.

        Returns:
            A new, validated Laptop object.

        Raises:
            LaptopValidationError: If a key is missing or a value
                is invalid.
        """
        try:
            return cls(
                data["age_years"], data["ram_gb"], data["storage_gb"], data["brand"]
            )
        except KeyError as err:
            raise LaptopValidationError(f"Missing field: {err}.") from err

    @property
    def is_new(self) -> bool:
        """Return True if the laptop is at most 1 year old."""
        return self.age_years <= 1
