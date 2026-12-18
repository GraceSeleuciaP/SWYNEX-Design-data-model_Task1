# Task 01 — Clean Transaction Records

**Internship:** Data Analyst Internship  
**Project:** Simulated retail profitability practice case  
**Task:** Clean transaction records

## Deliverables

- `data/output/clean_transactions.csv` — accepted, cleaned transaction records with `sales_amount`.
- `data/output/quarantined_records.csv` — rows excluded because of invalid dates and/or missing `unit_price`, with reasons.
- `data/output/quality_log.csv` and `.json` — counts, reconciliation and documented transformations.
- `data/output/removed_exact_duplicates.csv` — exact duplicate copies removed (first copy retained).
- `data/output/duplicate_order_id_audit.csv` — duplicate order IDs remaining after exact duplicate removal.
- `evidence/validation-results.csv` — three validation cases with expected/observed results and evidence.
- `evidence/validation-template-completed.csv` — supplied validation template populated.
- `src/clean_transactions.py` — reproducible cleaning implementation.
- `tests/test_cleaning.py` — rerunnable tests.
- `data/original/` — unchanged supplied input and data dictionary.
- `docs/` — supplied task documents and original validation template.

## Results from the supplied dataset

| Measure | Observed |
|---|---:|
| Original rows | 525 |
| Exact duplicate rows removed | 25 |
| Rows after exact duplicate removal | 500 |
| Invalid date rows after deduplication | 10 |
| Missing `unit_price` rows after deduplication | 8 |
| Rows with both date and price issues | 1 |
| Unique rows quarantined | 17 |
| Accepted clean rows | 483 |
| Reconciliation | True |

Reconciliation: **525 = 25 exact duplicate rows removed + 17 quarantined unique rows + 483 accepted clean rows.**

## Cleaning rules and assumptions

1. The raw input is preserved and never overwritten.
2. Exact duplicates are identified across all source columns. The first copy is kept; later exact copies are removed.
3. Duplicate `order_id` values are inspected separately. An ID alone is not used as a deletion key. Any repeated IDs remaining after exact-duplicate removal are listed for review.
4. Dates must match the strict `YYYY-MM-DD` format. Invalid or unparseable dates are quarantined.
5. Rows with missing `unit_price` are quarantined. If a row has both issues, it is quarantined once and both reasons are recorded.
6. Category labels are stripped of surrounding whitespace and converted to title case for consistent labels.
7. `sales_amount = quantity × unit_price` for accepted non-returned rows. Returned rows remain in the accepted dataset but receive `sales_amount = 0`.
8. No imputation is performed for missing prices and no invalid dates are guessed or repaired.

## Setup

Python 3.10+ is recommended.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
```

## Run the cleaning workflow

From the project root:

```bash
python src/clean_transactions.py
```

Optional custom paths:

```bash
python src/clean_transactions.py --input path/to/input.csv --output path/to/output
```

## Run validation tests

```bash
python -m unittest discover -s tests -v
```

The validation suite covers:
- Normal supplied input and row reconciliation.
- Missing input file handling.
- A synthetic constraint-violation row with an invalid date and missing unit price.

## Limitations

- The dataset is a fictional practice input, not a real client engagement.
- `order_id` is inspected but not assumed to be globally unique after exact duplicate removal.
- The task materials do not define currency; `sales_amount` uses the numeric units supplied.
- Validation evidence is based on the supplied local files and a clearly labeled synthetic test row.
