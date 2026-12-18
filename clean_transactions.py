"""
Task 01: Clean transaction records.
Run from the project root:
    python src/clean_transactions.py
"""
from pathlib import Path
import argparse
import json
import pandas as pd

REQUIRED_COLUMNS = [
    "order_id", "date", "region", "category",
    "quantity", "unit_price", "unit_cost", "returned"
]

def clean_transactions(input_path, output_dir):
    input_path = Path(input_path)
    output_dir = Path(output_dir)
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    raw = pd.read_csv(input_path)
    if raw.empty:
        raise ValueError("Input CSV is empty; expected transaction records.")
    missing_columns = [c for c in REQUIRED_COLUMNS if c not in raw.columns]
    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    output_dir.mkdir(parents=True, exist_ok=True)
    original_rows = len(raw)

    # Exact duplicate removal only; retain the first occurrence.
    duplicate_mask = raw.duplicated(keep="first")
    duplicate_rows = raw.loc[duplicate_mask].copy()
    duplicate_rows.to_csv(output_dir / "removed_exact_duplicates.csv", index=False)
    deduped = raw.loc[~duplicate_mask].copy()

    # Inspect duplicate order IDs separately. Repeated IDs are not automatically
    # removed unless the complete rows are exact duplicates.
    id_counts = deduped["order_id"].value_counts(dropna=False)
    repeated_ids = id_counts[id_counts > 1]
    duplicate_id_audit = pd.DataFrame({
        "order_id": repeated_ids.index.astype(str),
        "remaining_row_count": repeated_ids.values,
        "review_note": "Repeated order_id after exact-duplicate removal; retained for review"
    })
    duplicate_id_audit.to_csv(output_dir / "duplicate_order_id_audit.csv", index=False)

    # Strict ISO date parsing. Values such as 'invalid-date' are quarantined.
    parsed_dates = pd.to_datetime(
        deduped["date"].astype("string"),
        format="%Y-%m-%d",
        errors="coerce"
    )
    invalid_date = parsed_dates.isna()
    missing_price = deduped["unit_price"].isna()
    quarantine_mask = invalid_date | missing_price

    quarantine = deduped.loc[quarantine_mask].copy()
    reasons = []
    for idx in quarantine.index:
        row_reasons = []
        if invalid_date.loc[idx]:
            row_reasons.append("invalid_date")
        if missing_price.loc[idx]:
            row_reasons.append("missing_unit_price")
        reasons.append(";".join(row_reasons))
    quarantine["quarantine_reason"] = reasons
    quarantine.to_csv(output_dir / "quarantined_records.csv", index=False)

    accepted = deduped.loc[~quarantine_mask].copy()
    accepted["date"] = parsed_dates.loc[~quarantine_mask].dt.strftime("%Y-%m-%d")
    # Normalize category whitespace and casing for consistent labels.
    accepted["category"] = accepted["category"].astype("string").str.strip().str.title()
    # Sales are zero for returned records; calculate quantity x unit_price otherwise.
    accepted["sales_amount"] = (
        accepted["quantity"] * accepted["unit_price"]
    ).where(accepted["returned"] != 1, 0).round(2)
    accepted.to_csv(output_dir / "clean_transactions.csv", index=False)

    quality = {
        "input_file": input_path.name,
        "original_rows": int(original_rows),
        "exact_duplicate_rows_removed": int(duplicate_mask.sum()),
        "rows_after_exact_duplicate_removal": int(len(deduped)),
        "duplicate_order_ids_after_exact_duplicate_removal": int(len(repeated_ids)),
        "invalid_date_rows": int(invalid_date.sum()),
        "missing_unit_price_rows": int(missing_price.sum()),
        "rows_with_both_date_and_price_issues": int((invalid_date & missing_price).sum()),
        "quarantined_unique_rows": int(quarantine_mask.sum()),
        "accepted_clean_rows": int(len(accepted)),
        "returned_rows_in_clean_output": int((accepted["returned"] == 1).sum()),
        "non_returned_rows_with_sales_calculated": int((accepted["returned"] != 1).sum()),
        "sales_amount_total_non_returned": round(float(accepted["sales_amount"].sum()), 2),
        "reconciliation_check": bool(
            original_rows == duplicate_mask.sum() + quarantine_mask.sum() + len(accepted)
        ),
        "notes": [
            "Raw input was not modified.",
            "Only complete exact duplicate rows were removed; first occurrence retained.",
            "Repeated order IDs were audited separately and not removed solely because IDs matched.",
            "Rows with invalid dates or missing unit_price were quarantined.",
            "Category labels were stripped and converted to title case.",
            "Returned records remain in clean output with sales_amount set to 0.",
            "No missing unit_price or invalid date values remain in clean output."
        ]
    }
    (output_dir / "quality_log.json").write_text(
        json.dumps(quality, indent=2), encoding="utf-8"
    )
    pd.DataFrame([
        {"metric": k, "value": json.dumps(v) if isinstance(v, (list, dict)) else v}
        for k, v in quality.items()
    ]).to_csv(output_dir / "quality_log.csv", index=False)

    return quality

def main():
    parser = argparse.ArgumentParser(description="Clean the supplied retail transaction CSV.")
    parser.add_argument("--input", default="data/original/retail-sales-raw.csv")
    parser.add_argument("--output", default="data/output")
    args = parser.parse_args()
    result = clean_transactions(args.input, args.output)
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
