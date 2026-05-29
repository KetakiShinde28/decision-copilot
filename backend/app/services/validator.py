# app/services/validator.py
# Pure validation logic — no FastAPI, no file I/O, just business rules.
# Keeping this separate from the router means you can call it
# from Airflow, a CLI script, or a test — not just from an HTTP request.

import pandas as pd
from app.core.schemas import DATASET_SCHEMAS


def validate_dataset(df: pd.DataFrame, dataset_type: str) -> dict:
    """
    Validates a DataFrame against the expected schema for dataset_type.

    Returns a dict with:
      - valid (bool): whether the dataset passed validation
      - dataset_type: what was declared
      - missing_columns: list of required columns not found
      - extra_columns: columns present but not in schema (informational)
      - message: human-readable summary
    """

    # 1. Check if the declared dataset_type is supported at all
    if dataset_type not in DATASET_SCHEMAS:
        supported = list(DATASET_SCHEMAS.keys())
        return {
            "valid": False,
            "dataset_type": dataset_type,
            "missing_columns": [],
            "extra_columns": [],
            "message": f"Unknown dataset type '{dataset_type}'. Supported types: {supported}"
        }

    schema = DATASET_SCHEMAS[dataset_type]
    required = schema["required_columns"]

    # Normalize: strip whitespace, lowercase all column names for comparison
    # This handles cases like "Revenue" or " date " which should still pass
    actual_columns = [col.strip().lower() for col in df.columns.tolist()]
    required_normalized = [col.lower() for col in required]

    # 2. Find what's missing
    missing = [col for col in required_normalized if col not in actual_columns]

    # 3. Find extra columns (not required, but present — informational only)
    extra = [col for col in actual_columns if col not in required_normalized]

    # 4. Build result
    if missing:
        return {
            "valid": False,
            "dataset_type": dataset_type,
            "missing_columns": missing,
            "extra_columns": extra,
            "message": (
                f"Uploaded file does not match '{dataset_type}' schema. "
                f"Missing required columns: {missing}. "
                f"Please check that you selected the correct dataset type."
            )
        }

    return {
        "valid": True,
        "dataset_type": dataset_type,
        "missing_columns": [],
        "extra_columns": extra,
        "message": f"Dataset validated successfully as '{dataset_type}'."
    }