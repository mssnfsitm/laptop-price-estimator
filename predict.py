import joblib
import pandas as pd
import argparse
from validation import validate_laptops, LaptopValidationError
from filters import filter_laptops
import sys
import logging
from pathlib import Path
from timing import timer


@timer
def price_laptops(
    input_path: str | Path,
    output_path: str | Path,
    model_path: str | Path
    ) -> pd.DataFrame:

    """The function predicts laptop prices.

    Args:
        input_path: Input file path
        output_path: Output file path
        model_path: Model path.

    Returns:
        Price predictions.
    
    Raises: 
        FileNotFoundError: If the input file or the model file does not exist.
        ValueError: If the laptop data does not pass validation.
    """

    logging.info("Wczytuje dane laptopów.")
    laptops_to_price = pd.read_csv(input_path)
    logging.debug("Loaded %d laptops", len(laptops_to_price))
    validate_laptops(laptops_to_price)
    logging.info("Dane przeszły sprawdzenie.")
        
    model = joblib.load(model_path)

    predictions = model.predict(laptops_to_price)
    laptops_to_price["predicted_price_pln"] = predictions

    laptops_to_price.to_csv(output_path, index=False)
    logging.info("Zapisano wycenione laptopy.")

    return laptops_to_price
        
def main() -> int:
    """Run the laptop pricing program from the command line.

    Returns:
        Exit code: 0 on success, 1 when the data or a file is invalid.
        (Code 2 is returned by argparse when argparse is incorrect.)
    """

    parser = argparse.ArgumentParser(description="Wycena laptopów z pliku CSV")
    parser.add_argument("--version", action="version", version="%(prog)s 0.1")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--min-price", type=float, default=2000)
    parser.add_argument("--max-price", type=float, default=None)
    parser.add_argument("--verbose", action="store_true")

    args = parser.parse_args()

    level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(level=level)
            
    try:
        laptops = price_laptops(
            args.input,
            args.output,
            args.model
        )
        print(laptops)
        print()

        filtered_laptops = filter_laptops(
            laptops, args.min_price, args.max_price
        )

        if filtered_laptops.empty:
            print("Żaden laptop nie mieści się w podanym zakresie cen.")
        else:
            print("Liczba znalezionych laptopów:", len(filtered_laptops))
            print(filtered_laptops)

        return 0 

    except LaptopValidationError as error:
        logging.error("Błędne dane laptopów: %s", error)
        return 1

    except ValueError as error:
        logging.error("Nie udało się wykonać wyceny: %s", error)
        return 1

    except FileNotFoundError as error:
        logging.error("Nie znaleziono pliku: %s", error)
        return 1

if __name__ == "__main__":
    sys.exit(main())