#!/usr/bin/env python3
"""
Download Hebesatz data with proper background job handling.

This script properly handles GENESIS background jobs for large tables.
"""

import json
import time
import zipfile
from pathlib import Path
from io import BytesIO

import pandas as pd
from pystatis import http_helper, db


def download_hebesatz_with_jobs():
    """
    Download Hebesatz data using background job support.
    """
    table_code = "71231-03-01-5"
    db_name = "regio"

    print(f"Downloading table {table_code} - Hebesätze der Realsteuern...")
    print(f"Database: {db_name}\n")

    # Get credentials
    username = db.get_user(db_name)
    password = db.get_pw(db_name)

    if not username:
        print("✗ No credentials found!")
        print("Run: uv run python setup_pystatis_from_env.py")
        return None

    print(f"Using credentials for: {username}")

    # Prepare parameters for table download
    params = {
        "username": username,
        "password": password,
        "name": table_code,
        "area": "all",
        "compress": "false",
        "transpose": "false",
        "startyear": "",
        "endyear": "",
        "timeslices": "",
        "regionalvariable": "",
        "regionalkey": "",
        "classifyingvariable1": "",
        "classifyingkey1": "",
        "classifyingvariable2": "",
        "classifyingkey2": "",
        "classifyingvariable3": "",
        "classifyingkey3": "",
        "stand": "",
        "language": "de"
    }

    try:
        # Step 1: Start the background job
        print("Starting background job...")
        response = http_helper.start_job(
            endpoint="data",
            method="tablefile",
            params=params
        )

        # Step 2: Extract job ID
        job_id = http_helper.get_job_id_from_response(response)

        if not job_id:
            print("✗ Could not get job ID from response")
            print(f"Response: {response.text[:500]}")
            return None

        print(f"✓ Background job started: {job_id}")
        print(f"Waiting for job to complete (timeout: {http_helper.JOB_TIMEOUT}s)...")
        print("This may take a few minutes for large tables...\n")

        # Step 3: Wait and get result
        start_time = time.time()
        result_params = {
            "username": username,
            "password": password,
            "name": job_id,
            "language": "de"
        }

        result_response = http_helper.get_data_from_resultfile(
            job_id=job_id,
            params=result_params,
            db_name=db_name
        )

        elapsed = time.time() - start_time
        print(f"\n✓ Job completed in {elapsed:.1f}s")

        # Step 4: Decompress the data (it's a ZIP file)
        print("Decompressing data...")
        output_dir = Path("data")
        output_dir.mkdir(exist_ok=True)

        compressed_data = result_response.content

        try:
            # Extract the ZIP file
            with zipfile.ZipFile(BytesIO(compressed_data)) as zf:
                # List files in the archive
                file_list = zf.namelist()
                print(f"✓ Found {len(file_list)} file(s) in archive:")
                for fname in file_list:
                    print(f"  - {fname}")

                # Extract the first CSV file
                csv_filename = file_list[0]
                print(f"\nExtracting: {csv_filename}")

                csv_data = zf.read(csv_filename)

        except Exception as decompress_error:
            print(f"✗ Decompression failed: {decompress_error}")
            print("\nSaving raw data for inspection...")
            raw_file = output_dir / "hebesatz_raw.zip"
            with open(raw_file, "wb") as f:
                f.write(compressed_data)
            print(f"Saved: {raw_file}")
            return None

        # Save raw CSV for inspection
        raw_csv_file = output_dir / "hebesatz_raw.csv"
        with open(raw_csv_file, "wb") as f:
            f.write(csv_data)
        print(f"✓ Saved raw CSV: {raw_csv_file}")

        # Step 5: Parse the CSV data
        print("\nAnalyzing CSV format...")

        # Show first lines to understand structure
        lines = csv_data.decode('latin1', errors='ignore').split('\n')
        print(f"Total lines: {len(lines)}")
        print(f"\nFirst 15 lines:")
        for i, line in enumerate(lines[:15], 1):
            print(f"{i:3d}: {line[:200]}")

        # Data structure: Lines 1-4 are metadata, 5-7 are multi-row headers, 8+ is data
        # Line 5: empty;empty;empty;Hebesatz...;Hebesatz...;Hebesatz...;Hebesatz...
        # Line 6: empty;empty;empty;Grundsteuer A;Grundsteuer B;Grundsteuer C;Gewerbesteuer
        # Line 7: empty;empty;empty;Prozent;Prozent;Prozent;Prozent
        # Line 8+: Date;ID;Municipality Name;value;value;value;value

        print(f"\nParsing with proper column names...")

        try:
            # Skip first 7 rows (metadata + headers), provide our own column names
            df = pd.read_csv(
                BytesIO(csv_data),
                sep=";",
                encoding="latin1",
                decimal=",",
                thousands=".",
                na_values=["-", "...", ".", "..."],
                skiprows=7,  # Skip metadata and header rows
                names=["Stichtag", "AGS", "Gemeinde", "Grundsteuer_A", "Grundsteuer_B", "Grundsteuer_C", "Gewerbesteuer"],
                low_memory=False
            )
        except Exception as parse_error:
            print(f"\n✗ CSV parsing failed: {parse_error}")
            print(f"\nRaw CSV saved to: {raw_csv_file}")
            print("Please inspect it manually.")
            return None

        print(f"✓ Parsed {len(df)} rows, {len(df.columns)} columns")

        # Step 5: Save the data
        output_dir = Path("data")
        output_dir.mkdir(exist_ok=True)

        # Save as JSON
        json_file = output_dir / "hebesatz_data.json"
        print(f"\nSaving to {json_file}...")
        data_json = df.to_json(orient="records", force_ascii=False, indent=2)
        with open(json_file, "w", encoding="utf-8") as f:
            f.write(data_json)
        print(f"✓ Saved JSON: {json_file}")

        # Save as CSV (UTF-8)
        csv_file = output_dir / "hebesatz_data.csv"
        print(f"Saving to {csv_file}...")
        df.to_csv(csv_file, index=False, encoding="utf-8", sep=";")
        print(f"✓ Saved CSV: {csv_file}")

        # Print summary
        print("\n=== Summary ===")
        print(f"Rows: {len(df)}")
        print(f"Columns: {len(df.columns)}")
        print(f"\nFirst 10 columns:")
        for col in df.columns[:10]:
            print(f"  - {col}")
        if len(df.columns) > 10:
            print(f"  ... and {len(df.columns) - 10} more columns")

        print(f"\nFirst few rows:")
        print(df.head(3))

        return df

    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return None


def main():
    """Main function."""
    print("=== Hebesatz Data Downloader (with Background Job Support) ===\n")

    df = download_hebesatz_with_jobs()

    if df is not None:
        print("\n✓ Download complete!")
        return 0
    else:
        print("\n✗ Download failed")
        return 1


if __name__ == "__main__":
    exit(main())
