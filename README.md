# Laptop price estimator (CLI)

Program wczytuje laptopy z pliku CSV, przewiduje ich ceny za pomocą zapisanego modelu i zapisuje wyniki do nowego pliku. Pozwala też wyświetlić laptopy z podanego zakresu cen.

## Dane wejściowe

Plik CSV musi zawierać kolumny:

- `age_years` — wiek laptopa,
- `ram_gb` — ilość RAM,
- `storage_gb` — pojemność dysku,
- `brand` — marka,
- `condition` — stan laptopa.

Pojedyncze wartości mogą być puste — uzupełni je zapisany pipeline. Podane wartości wieku, RAM i pojemności dysku muszą być liczbami skończonymi (tekst, np. `16GB`, oraz `inf` są odrzucane). Wiek nie może być ujemny, a RAM i pojemność dysku muszą być większe od zera. Puste mogą być także marka (`brand`) i stan (`condition`).

## Uruchomienie

### Przygotowanie środowiska

Wymagany Python 3.14. Polecenia wykonuj w folderze projektu (PowerShell).

1. Utwórz środowisko wirtualne:

```powershell
python -m venv .venv
```

2. Aktywuj je (na początku linii pojawi się `(.venv)`):

```powershell
.venv\Scripts\Activate.ps1
```

Jeśli Windows zgłosi „running scripts is disabled”, zezwól na skrypty tylko w tym oknie terminala i spróbuj ponownie:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Bez aktywacji można też wywoływać Pythona środowiska pełną ścieżką: `.venv\Scripts\python.exe`.

3. Zainstaluj biblioteki z przypiętymi wersjami:

```powershell
python -m pip install -r requirements.txt
```

### Wycena

Przykładowa wycena:

```powershell
python predict.py --input laptops_to_price.csv --output priced_cli.csv --model laptop_model.joblib --min-price 1000 --max-price 2500
```

Wymagane są plik wejściowy oraz zapisany model `laptop_model.joblib`.

Plik wynikowy zawiera wszystkie wycenione laptopy. W terminalu dodatkowo pojawiają się laptopy droższe niż 1000 zł i kosztujące najwyżej 2500 zł. Pominięcie `--max-price` oznacza brak górnego limitu.

Opis dostępnych argumentów:

```powershell
python predict.py --help
```

## Sprawdzenie programu

Uruchomienie wszystkich testów:

```powershell
python -m pytest -q
```

Testy sprawdzają między innymi filtrowanie cen, odrzucanie błędnych danych oraz dopuszczanie brakujących wartości.

Eksperymen na gałęzi.