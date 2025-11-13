# CSV → Excel Converter

**Description**
Read CSV files, clean/normalize data, and export to .xlsx using pandas/openpyxl.
Handles missing values, date parsing, and simple column renames.

**Files**
- `main.py` : CLI tool to convert CSV to Excel.
- `requirements.txt` : Python dependencies.

**Usage**
```bash
python main.py --input data/input.csv --output out.xlsx --date-cols Date,Created --rename "old:new,foo:bar" --fillna "N/A"
```

**Notes**
- `--date-cols` will attempt to parse listed columns as dates.
- `--rename` uses comma-separated `old:new` pairs.
- `--fillna` fills missing values with provided string.
