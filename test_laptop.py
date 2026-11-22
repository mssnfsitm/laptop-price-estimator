from laptop import Laptop
import pytest
from validation import LaptopValidationError

def test_laptop_keeps_given_values():
    laptop = Laptop(age_years=2, ram_gb=16, storage_gb=512, brand="Dell")
    assert laptop.ram_gb == 16
    assert laptop.brand == "Dell"

@pytest.mark.parametrize("age_years, ram_gb, storage_gb, brand", [
    (-3, 16, 512, "Dell"),
    (2, 0, 512, "Dell"),
    (3, 16, 0, "Dell"),
    (3, 16, 256, ""),
    (4, 32, 512, "   ")
])
def test_laptop_rejects_invalid_values(age_years, ram_gb, storage_gb, brand):
    with pytest.raises(LaptopValidationError):
        Laptop(age_years, ram_gb, storage_gb, brand)

def test_laptops_with_same_data_are_equal():
    laptop_1 = Laptop(age_years=2, ram_gb=16, storage_gb=512, brand="Dell")
    laptop_2 = Laptop(age_years=2, ram_gb=16, storage_gb=512, brand="Dell")
    laptop_3 = Laptop(age_years=2, ram_gb=8, storage_gb=512, brand="Dell")

    assert laptop_1 == laptop_2
    assert laptop_1 != laptop_3


def test_laptop_repr_shows_brand():
    laptop = Laptop(age_years=2, ram_gb=16, storage_gb=512, brand="Dell")

    assert "Dell" in repr(laptop)