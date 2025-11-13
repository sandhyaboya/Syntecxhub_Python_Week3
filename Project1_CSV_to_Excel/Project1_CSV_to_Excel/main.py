# CSV -> Excel Converter
import argparse, logging, pandas as pd
from pathlib import Path
import sys

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def parse_rename(s):
    pairs = {}
    if not s: return pairs
    for p in s.split(','):
        if ':' in p:
            a,b = p.split(':',1)
            pairs[a.strip()] = b.strip()
    return pairs

def main():
    parser = argparse.ArgumentParser(description='CSV -> Excel converter with cleaning options')
    parser.add_argument('--input','-i', required=True, help='Input CSV file path')
    parser.add_argument('--output','-o', default='output.xlsx', help='Output XLSX path')
    parser.add_argument('--date-cols', help='Comma separated columns to parse as dates')
    parser.add_argument('--rename', help='Comma separated old:new column rename pairs')
    parser.add_argument('--fillna', help='Value to fill NA with (single value will be applied to all columns)')
    args = parser.parse_args()

    inp = Path(args.input)
    if not inp.exists():
        logger.error(f'Input file not found: {inp}')
        sys.exit(2)
    try:
        df = pd.read_csv(inp)
    except Exception as e:
        logger.error('Failed to read CSV: %s', e)
        sys.exit(3)

    # parse date columns
    if args.date_cols:
        for col in [c.strip() for c in args.date_cols.split(',') if c.strip()]:
            if col in df.columns:
                try:
                    df[col] = pd.to_datetime(df[col], errors='coerce')
                except Exception as e:
                    logger.warning('Failed to parse dates in %s: %s', col, e)
            else:
                logger.warning('Date column not found: %s', col)

    # rename columns
    rename_map = parse_rename(args.rename)
    if rename_map:
        df = df.rename(columns=rename_map)

    # fill missing values
    if args.fillna is not None:
        df = df.fillna(args.fillna)

    # simple normalization: trim strings
    for col in df.select_dtypes(include=['object']).columns:
        df[col] = df[col].apply(lambda v: v.strip() if isinstance(v, str) else v)

    out = Path(args.output)
    try:
        df.to_excel(out, index=False, engine='openpyxl')
        logger.info('Wrote Excel file to %s', out)
    except Exception as e:
        logger.error('Failed to write Excel: %s', e)
        sys.exit(4)

if __name__ == '__main__':
    main()
