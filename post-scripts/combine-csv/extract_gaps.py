#!/usr/bin/env python3
"""
extract_gaps.py  (Python 3.7+ compatible)

Convert a tab- (or comma-) delimited scores text file into a wide CSV with one
row per ID and demographic mean-gap columns like 'male_mean_gap', 'female_mean_gap', etc.

Usage:
  python extract_gaps.py --in HIV_calibration_metrics_detailed_2000.txt --out demographic_mean_gaps_by_ids.csv
  # Optional:
  #   --keep-plurals
  #   --prefix mean_gap_
  #   --value Abs_Mean_Gap
"""

import argparse
from pathlib import Path
from typing import Optional

import pandas as pd

DEMOGRAPHIC_SINGULAR = {
    "males": "male",
    "females": "female",
    "blacks": "black",
    "hispanics": "hispanic",
    "whites": "white",
}

def sniff_sep(path: Path) -> str:
    """Auto-detect '\t' vs ',' from the header line."""
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        head = f.read(4096)
    first_line = head.splitlines()[0] if head else ""
    if "\t" in first_line and "," not in first_line:
        return "\t"
    if first_line.count("\t") > first_line.count(","):
        return "\t"
    return ","

def load_table(path: Path, sep: Optional[str] = None) -> pd.DataFrame:
    if sep is None:
        sep = sniff_sep(path)
    return pd.read_csv(path, sep=sep)

def main(args):
    in_path = Path(args.input)
    out_path = Path(args.output)
    df = load_table(in_path, sep=args.sep)

    # Required columns
    value_col = args.value
    required = {"run_id", "demographic", value_col}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Input file missing required columns: {sorted(missing)}")

    # Clean demographic names
    demo_series = df["demographic"].astype(str).str.strip().str.lower()
    if not args.keep_plurals:
        demo_series = demo_series.map(DEMOGRAPHIC_SINGULAR).fillna(
            df["demographic"].astype(str).str.strip().str.lower()
        )

    df = df.assign(demo_clean=demo_series)

    # Pivot: one row per run_id, columns per demographic
    sub = df[["run_id", "demo_clean", value_col]].copy()
    wide = sub.pivot(index="run_id", columns="demo_clean", values=value_col)

    # Column naming
    if args.prefix:
        wide.columns = [f"{args.prefix}{c}" for c in wide.columns]
    else:
        wide.columns = [f"{c}_mean_gap" for c in wide.columns]

    wide = wide.reset_index().rename(columns={"run_id": "ID"})

    # Save
    out_path.parent.mkdir(parents=True, exist_ok=True)
    wide.to_csv(out_path, index=False)
    print(f"Wrote {out_path} (rows={len(wide)}, cols={len(wide.columns)})")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="input", required=True, help="Path to tab/comma-delimited text file")
    ap.add_argument("--out", dest="output", required=True, help="Output CSV path")
    ap.add_argument("--sep", default=None, help="Force delimiter (default: auto-detect; use '\\t' for TSV)")
    ap.add_argument("--keep-plurals", action="store_true", help="Keep plural demographic names (males/females/...)")
    ap.add_argument("--prefix", default=None, help="Optional prefix for columns (e.g., 'mean_gap_')")
    ap.add_argument("--value", default="Mean_Gap", help="Which column to pivot (default: Mean_Gap)")
    args = ap.parse_args()
    main(args)
