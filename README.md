# Laptop Price Estimator

This program loads laptop data from a CSV file, predicts prices using a saved model, and writes the results to a new file. It also allows you to display laptops that fall within a specified price range.

## Input Data

The CSV file must contain the following columns:

- `age_years` — age of the laptop,
- `ram_gb` — amount of RAM,
- `storage_gb` — storage capacity,
- `brand` — brand,
- `condition` — condition of the laptop.

Individual values may be left empty; the saved pipeline will fill them in. Values provided for age, RAM, and storage capacity must be finite numbers (text, such as `16GB`, or `inf`, will be rejected). Age cannot be negative, and both RAM and storage capacity must be greater than zero. The `brand` and `condition` fields may also be left empty.

## Usage

### Setting Up the Environment

Python 3.14 is required. Run the following commands from the project folder (using PowerShell).

1. Create a virtual environment:

```powershell
python -m venv .venv
```

2. Activate the virtual environment (`(.venv)` will appear at the beginning of the command line):

```powershell
.venv\Scripts\Activate.ps1
```

If Windows reports that "running scripts is disabled," enable scripts for the current terminal session only and try again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Alternatively, you can invoke the Python interpreter from the virtual environment by using its full path: `.venv\Scripts\python.exe`. 

3. Install the libraries with pinned versions:

```powershell
python -m pip install -r requirements.txt
```

### Pricing

Example of pricing:

```powershell
python predict.py --input laptops_to_price.csv --output priced_cli.csv --model laptop_model.joblib --min-price 1000 --max-price 2500
```

An input file and a saved model file, `laptop_model.joblib`, are required.

The output file contains all the laptops that have been priced. Additionally, laptops with a price greater than 1000 PLN and up to 2500 PLN are displayed in the terminal. Omitting the `--max-price` argument means there is no upper limit.

Description of available arguments:

```powershell
python predict.py --help
```

## API (work in progress)

The model can also be used through a REST API built with FastAPI. The model is loaded once, when the server starts.

Start the server:

```powershell
uvicorn api:app --reload
```

Then open http://127.0.0.1:8000/docs and try `POST /predict` with a request body like this:

```json
{"age_years": 2, "ram_gb": 16, "storage_gb": 512, "brand": "Dell", "condition": "good"}
```

Example response:

```json
{"price_pln": 2939.33}
```

Invalid data (for example an unknown brand or RAM below 4 GB) returns status `422` with a description of the error.

## Web page

A simple Streamlit page lets you enter the laptop details and see the estimated price. The page does not calculate anything itself, it asks the API.

You need two terminals. In the first one, start the API:

```powershell
uvicorn api:app
```

In the second one, start the page:

```powershell
streamlit run streamlit_app.py
```

If the API runs at a different address, set `API_URL` in the `.env` file.

## Running Tests

Running all tests:

```powershell
python -m pytest -q
```

The tests cover, among other things, price filtering, the rejection of invalid data, and the handling of missing values.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.