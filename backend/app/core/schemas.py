# app/core/schemas.py
# Single source of truth for all dataset schemas.
# Each key is a dataset_type the user can declare.
# Each value is the list of columns that MUST be present.
# To add a new dataset type (e.g. "ad_spend"), just add a new entry here.

DATASET_SCHEMAS = {
    "sales": {
        "required_columns": ["date", "customer_id", "city", "revenue"],
        "description": "Sales transactions dataset"
    },
    "customers": {
        "required_columns": ["customer_id", "age", "gender", "city"],
        "description": "Customer profile dataset"
    },
}