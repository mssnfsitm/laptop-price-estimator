import subprocess
import sys

import pandas as pd
import pytest


def test_cli_shows_help(tmp_path, project_dir):

    result = subprocess.run(
        [sys.executable, str(project_dir / "predict.py"), "--help"],
        cwd=tmp_path,
        capture_output=True,
        check=False,
        text=True,
    )

    assert result.returncode == 0
    assert "--input" in result.stdout


def test_cli_requires_output(tmp_path, project_dir):

    result = subprocess.run(
        [
            sys.executable,
            str(project_dir / "predict.py"),
            "--input",
            str(project_dir / "laptops_to_price.csv"),
            "--model",
            str(project_dir / "laptop_model.joblib"),
        ],
        cwd=tmp_path,
        capture_output=True,
        check=False,
        text=True,
    )

    assert result.returncode == 2
    assert "required: --output" in result.stderr


def test_cli_requires_model(tmp_path, project_dir):
    output_path = tmp_path / "wynik_testu.csv"

    result = subprocess.run(
        [
            sys.executable,
            str(project_dir / "predict.py"),
            "--input",
            str(project_dir / "laptops_to_price.csv"),
            "--output",
            str(output_path),
        ],
        cwd=tmp_path,
        capture_output=True,
        check=False,
        text=True,
    )

    assert result.returncode == 2
    assert "required: --model" in result.stderr


def test_cli_requires_input(tmp_path, project_dir):
    output_path = tmp_path / "wynik_testu.csv"

    result = subprocess.run(
        [
            sys.executable,
            str(project_dir / "predict.py"),
            "--output",
            str(output_path),
            "--model",
            str(project_dir / "laptop_model.joblib"),
        ],
        cwd=tmp_path,
        capture_output=True,
        check=False,
        text=True,
    )

    assert result.returncode == 2
    assert "required: --input" in result.stderr


def test_cli_creates_output(tmp_path, project_dir):
    output_path = tmp_path / "priced.csv"

    result = subprocess.run(
        [
            sys.executable,
            str(project_dir / "predict.py"),
            "--input",
            str(project_dir / "laptops_to_price.csv"),
            "--output",
            str(output_path),
            "--model",
            str(project_dir / "laptop_model.joblib"),
        ],
        cwd=tmp_path,
        capture_output=True,
        check=False,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    assert output_path.exists()

    loaded = pd.read_csv(output_path)
    assert "predicted_price_pln" in loaded.columns
    assert len(loaded) == 3


@pytest.mark.parametrize("bad_price", ["abc", "duzo"])
def test_cli_rejects_invalid_min_price(tmp_path, bad_price, project_dir):
    output_path = tmp_path / "wynik_testu.csv"

    result = subprocess.run(
        [
            sys.executable,
            str(project_dir / "predict.py"),
            "--input",
            str(project_dir / "laptops_to_price.csv"),
            "--output",
            str(output_path),
            "--model",
            str(project_dir / "laptop_model.joblib"),
            "--min-price",
            bad_price,
        ],
        cwd=tmp_path,
        capture_output=True,
        check=False,
        text=True,
    )

    assert result.returncode == 2
    assert "invalid float value" in result.stderr
    assert not output_path.exists()


@pytest.mark.parametrize("bad_price", ["abc", "duzo"])
def test_cli_rejects_invalid_max_price(tmp_path, bad_price, project_dir):

    output_path = tmp_path / "wynik_testu.csv"

    result = subprocess.run(
        [
            sys.executable,
            str(project_dir / "predict.py"),
            "--input",
            str(project_dir / "laptops_to_price.csv"),
            "--output",
            str(output_path),
            "--model",
            str(project_dir / "laptop_model.joblib"),
            "--max-price",
            bad_price,
        ],
        cwd=tmp_path,
        capture_output=True,
        check=False,
        text=True,
    )

    assert result.returncode == 2
    assert "invalid float value" in result.stderr
    assert not output_path.exists()


def test_cli_rejects_missing_file(tmp_path, project_dir):
    output_path = tmp_path / "wynik_testu.csv"

    result = subprocess.run(
        [
            sys.executable,
            str(project_dir / "predict.py"),
            "--input",
            str(tmp_path / "nie_istnieje.csv"),
            "--output",
            str(output_path),
            "--model",
            str(project_dir / "laptop_model.joblib"),
        ],
        cwd=tmp_path,
        capture_output=True,
        check=False,
        text=True,
    )

    assert result.returncode == 1
    assert "Nie znaleziono pliku" in result.stderr
    assert not output_path.exists()


def test_cli_rejects_missing_brand(tmp_path, project_dir):
    output_path = tmp_path / "wynik_testu.csv"
    input_path = project_dir / "laptops_to_price_missing.csv"

    result = subprocess.run(
        [
            sys.executable,
            str(project_dir / "predict.py"),
            "--input",
            str(input_path),
            "--output",
            str(output_path),
            "--model",
            str(project_dir / "laptop_model.joblib"),
        ],
        cwd=tmp_path,
        capture_output=True,
        check=False,
        text=True,
    )

    assert result.returncode == 1
    assert "Brakuje wymaganej kolumny: brand" in result.stderr
    assert "Dane przeszły sprawdzenie." not in result.stderr
    assert not output_path.exists()


def test_cli_rejects_missing_model(tmp_path, project_dir):
    output_path = tmp_path / "output.csv"
    model_path = tmp_path / "missing_model.joblib"

    result = subprocess.run(
        [
            sys.executable,
            str(project_dir / "predict.py"),
            "--input",
            str(project_dir / "laptops_to_price.csv"),
            "--output",
            str(output_path),
            "--model",
            str(model_path),
        ],
        cwd=tmp_path,
        capture_output=True,
        check=False,
        text=True,
    )

    assert result.returncode == 1
    assert "Dane przeszły sprawdzenie." in result.stderr
    assert "Nie znaleziono pliku" in result.stderr
    assert not output_path.exists()


def test_cli_rejects_zero_ram(tmp_path, project_dir):
    output_path = tmp_path / "output.csv"
    laptops = pd.DataFrame(
        {
            "age_years": [3],
            "ram_gb": [0],
            "storage_gb": [512],
            "brand": ["Lenovo"],
            "condition": ["Good"],
        }
    )

    csv_path = tmp_path / "laptops.csv"
    laptops.to_csv(csv_path, index=False)

    result = subprocess.run(
        [
            sys.executable,
            str(project_dir / "predict.py"),
            "--input",
            str(csv_path),
            "--output",
            str(output_path),
            "--model",
            str(project_dir / "laptop_model.joblib"),
        ],
        cwd=tmp_path,
        capture_output=True,
        check=False,
        text=True,
    )

    assert result.returncode == 1
    assert "RAM musi być większy od zera." in result.stderr
    assert not output_path.exists()


def test_cli_rejects_text_ram(tmp_path, project_dir):
    output_path = tmp_path / "output.csv"
    laptops = pd.DataFrame(
        {
            "age_years": [3],
            "ram_gb": ["16GB"],
            "storage_gb": [512],
            "brand": ["Lenovo"],
            "condition": ["Good"],
        }
    )

    csv_path = tmp_path / "laptops.csv"
    laptops.to_csv(csv_path, index=False)

    result = subprocess.run(
        [
            sys.executable,
            str(project_dir / "predict.py"),
            "--input",
            str(csv_path),
            "--output",
            str(output_path),
            "--model",
            str(project_dir / "laptop_model.joblib"),
        ],
        cwd=tmp_path,
        capture_output=True,
        check=False,
        text=True,
    )

    assert result.returncode == 1
    assert "Błędne dane laptopów" in result.stderr
    assert not output_path.exists()


def test_cli_shows_version(tmp_path, project_dir):
    result = subprocess.run(
        [sys.executable, str(project_dir / "predict.py"), "--version"],
        cwd=tmp_path,
        capture_output=True,
        check=False,
        text=True,
    )

    assert result.returncode == 0
    assert "0.1" in result.stdout


def test_cli_verbose_shows_debug_logs(tmp_path, project_dir):
    output_path = tmp_path / "priced.csv"

    result = subprocess.run(
        [
            sys.executable,
            str(project_dir / "predict.py"),
            "--input",
            str(project_dir / "laptops_to_price.csv"),
            "--output",
            str(output_path),
            "--model",
            str(project_dir / "laptop_model.joblib"),
            "--verbose",
        ],
        cwd=tmp_path,
        capture_output=True,
        check=False,
        text=True,
    )

    assert result.returncode == 0
    assert "Loaded 3 laptops" in result.stderr


def test_cli_hides_debug_logs_by_default(tmp_path, project_dir):
    output_path = tmp_path / "priced.csv"

    result = subprocess.run(
        [
            sys.executable,
            str(project_dir / "predict.py"),
            "--input",
            str(project_dir / "laptops_to_price.csv"),
            "--output",
            str(output_path),
            "--model",
            str(project_dir / "laptop_model.joblib"),
        ],
        cwd=tmp_path,
        capture_output=True,
        check=False,
        text=True,
    )

    assert result.returncode == 0
    assert "Loaded 3 laptops" not in result.stderr
