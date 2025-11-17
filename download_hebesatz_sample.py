#!/usr/bin/env python3
"""
Download a sample of Hebesatz data (limited to recent years).

This downloads only recent data to test the connection and avoid large background jobs.
"""

import json
from pathlib import Path

import pystatis


def download_hebesatz_sample():
    """
    Download Hebesatz data for recent years only.
    """
    table_code = "71231-03-01-5"

    print(f"Downloading sample from table {table_code} - Hebesätze der Realsteuern...")
    print("Limiting to Hamburg (regionalkey=02) for 2023...\n")

    try:
        # Download the table with year and region filter
        table = pystatis.Table(name=table_code)

        print("Fetching data...")
        # Request only Hamburg (regionalkey 02) for 2023
        # Regionalkey 02 = Hamburg (small state, few municipalities)
        df = table.get_data(
            startyear="2023",
            endyear="2023",
            regionalkey="02"
        )

        if df is None:
            print("✗ No data returned")
            print("\nTry downloading manually from:")
            print("  https://www.regionalstatistik.de/genesis/online")
            return None

        print(f"✓ Downloaded {len(df)} rows")

        # Create output directory
        output_dir = Path("data")
        output_dir.mkdir(exist_ok=True)

        # Save as JSON
        json_file = output_dir / "hebesatz_sample.json"
        print(f"\nSaving to {json_file}...")

        data_json = df.to_json(orient="records", force_ascii=False, indent=2)
        with open(json_file, "w", encoding="utf-8") as f:
            f.write(data_json)

        print(f"✓ Saved JSON: {json_file}")

        # Save as CSV
        csv_file = output_dir / "hebesatz_sample.csv"
        print(f"Saving to {csv_file}...")
        df.to_csv(csv_file, index=False, encoding="utf-8", sep=";")
        print(f"✓ Saved CSV: {csv_file}")

        # Print summary
        print("\n=== Summary ===")
        print(f"Rows: {len(df)}")
        print(f"Columns: {len(df.columns)}")
        print(f"\nColumn names:")
        for col in df.columns[:10]:  # Show first 10 columns
            print(f"  - {col}")
        if len(df.columns) > 10:
            print(f"  ... and {len(df.columns) - 10} more columns")

        print(f"\nFirst few rows:")
        print(df.head())

        return df

    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    print("=== Hebesatz Sample Downloader ===\n")

    df = download_hebesatz_sample()

    if df is not None:
        print("\n✓ Download complete!")
    else:
        print("\n✗ Download failed")
        exit(1)
