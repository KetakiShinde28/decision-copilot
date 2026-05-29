# app/api/upload.py
# Now accepts a 'dataset_type' query parameter alongside the file.
# After saving and parsing, it runs validation before returning metadata.
# If validation fails, a 400 error is returned with exact missing columns.

import os
import pandas as pd
from fastapi import APIRouter, UploadFile, File, HTTPException, Query
from app.services.validator import validate_dataset
from app.core.schemas import DATASET_SCHEMAS

router = APIRouter()

UPLOAD_DIR = "uploads"


@router.post("/upload")
async def upload_csv(
    file: UploadFile = File(...),
    dataset_type: str = Query(
        ...,
        description="Type of dataset being uploaded",
        enum=list(DATASET_SCHEMAS.keys())   # FastAPI uses this to show a dropdown in /docs
    )
):
    """
    Accepts a CSV file + dataset type declaration.
    Validates that the file actually matches the declared schema.
    Returns metadata on success, or detailed error on failure.
    """

    # 1. File format check
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are accepted.")

    # 2. Save to disk
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    contents = await file.read()
    with open(file_path, "wb") as f:
        f.write(contents)

    # 3. Parse CSV
    try:
        df = pd.read_csv(file_path)
    except Exception as e:
        raise HTTPException(
            status_code=422,
            detail=f"File saved but could not be parsed as CSV: {str(e)}"
        )

    # 4. Validate schema — this is the new layer
    validation = validate_dataset(df, dataset_type)

    if not validation["valid"]:
        # Delete the saved file — don't keep invalid uploads on disk
        os.remove(file_path)
        raise HTTPException(status_code=400, detail=validation)

    # 5. Return metadata + validation result
    return {
        "filename": file.filename,
        "dataset_type": dataset_type,
        "validation": validation,
        "row_count": len(df),
        "column_count": len(df.columns),
        "columns": df.columns.tolist(),
        "preview": df.head(5).to_dict(orient="records"),
    }