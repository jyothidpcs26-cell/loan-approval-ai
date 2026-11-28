from pathlib import Path

# Root directory (loan-approval-ai/)
BASE_DIR = Path(__file__).resolve().parent.parent

# Data paths
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
MODELS_DIR = BASE_DIR / "models"

# Automatically grab the first CSV inside data/raw/
raw_csv_files = list(RAW_DIR.glob("*.csv"))
RAW_DATA = raw_csv_files if raw_csv_files else RAW_DIR / "dataset.csv"
CLEANED_DATA = PROCESSED_DIR / "cleaned_loans.csv"

# Shared random seed for reproducibility across all notebooks
RANDOM_STATE = 42
