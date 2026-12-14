"""Load and validate the project's exported CSV datasets."""

from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"

DATA_FILES = {
    "cleaned": DATA_DIR / "cleaned_dataset.csv",
    "kpi": DATA_DIR / "kpi_dataset.csv",
    "monthly": DATA_DIR / "monthly_summary.csv",
    "quarterly": DATA_DIR / "quarterly_summary.csv",
    "anomalies": DATA_DIR / "anomaly_summary.csv",
}
OUTPUT_FILES = {
    "pearson": OUTPUTS_DIR / "pearson_correlation.csv",
    "spearman": OUTPUTS_DIR / "spearman_correlation.csv",
    "pearson_before_2025": OUTPUTS_DIR / "pearson_before_2025.csv",
    "pearson_during_2025": OUTPUTS_DIR / "pearson_during_2025.csv",
    "spearman_before_2025": OUTPUTS_DIR / "spearman_before_2025.csv",
    "spearman_during_2025": OUTPUTS_DIR / "spearman_during_2025.csv",
}


class DataFileError(FileNotFoundError):
    """Raised when an expected project CSV is missing or unreadable."""


def load_csv(path: Path, *, parse_date: bool = False) -> pd.DataFrame:
    """Read a CSV; parse its Date field when requested without changing the file."""
    if not path.is_file():
        raise DataFileError(f"Required CSV not found: {path}")
    try:
        frame = pd.read_csv(path)
    except Exception as exc:
        raise DataFileError(f"Could not read {path.name}: {exc}") from exc
    if parse_date and "Date" in frame.columns:
        frame["Date"] = pd.to_datetime(frame["Date"], errors="coerce")
        if frame["Date"].isna().any():
            raise ValueError(f"{path.name} contains an invalid or missing Date value")
    return frame


def load_all_data() -> dict[str, pd.DataFrame]:
    """Load all 11 expected CSVs and parse dates in observation datasets."""
    result = {
        name: load_csv(path, parse_date=name in {"cleaned", "kpi"})
        for name, path in DATA_FILES.items()
    }
    result.update({name: load_csv(path) for name, path in OUTPUT_FILES.items()})
    return result


def correlation_matrix(frame: pd.DataFrame) -> pd.DataFrame:
    """Use the exported first column as row labels, never as an analytic variable."""
    if "Unnamed: 0" in frame.columns:
        frame = frame.set_index("Unnamed: 0")
    return frame.apply(pd.to_numeric, errors="coerce")
