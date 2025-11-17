#!/usr/bin/env python3
"""
Scraper for steueroasen.watch to download all company data.
Downloads the main gemeinden index and then fetches individual company data for each municipality.
"""

import json
import requests
import time
from pathlib import Path
from typing import Dict, List
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration
BASE_URL = "https://steueroasen.watch"
INDEX_URL = f"{BASE_URL}/data/gemeinden.geojson"
COMPANY_URL_TEMPLATE = f"{BASE_URL}/data/gemeinden/{{id}}.geojson"
OUTPUT_DIR = Path("data")
DELAY_BETWEEN_REQUESTS = 0.5  # seconds, to be polite to the server


def download_index() -> Dict:
    """Download the main gemeinden index file."""
    logger.info(f"Downloading index from {INDEX_URL}")
    response = requests.get(INDEX_URL)
    response.raise_for_status()
    return response.json()


def extract_municipality_ids(index_data: Dict) -> List[Dict]:
    """Extract municipality IDs and metadata from the index."""
    municipalities = []
    for feature in index_data.get("features", []):
        props = feature.get("properties", {})
        municipalities.append({
            "id": props.get("id"),
            "name": props.get("name"),
            "company_count": props.get("company_count", 0),
            "state": props.get("state"),
        })
    return municipalities


def download_company_data(municipality_id: str, output_dir: Path) -> bool:
    """Download company data for a specific municipality."""
    url = COMPANY_URL_TEMPLATE.format(id=municipality_id)
    output_file = output_dir / f"{municipality_id}.geojson"

    # Skip if already downloaded
    if output_file.exists():
        logger.debug(f"Skipping {municipality_id} - already downloaded")
        return True

    try:
        logger.info(f"Downloading {municipality_id}...")
        response = requests.get(url)
        response.raise_for_status()

        # Save to file
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(response.json(), f, ensure_ascii=False, indent=2)

        return True
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404:
            logger.warning(f"No data found for {municipality_id} (404)")
        else:
            logger.error(f"HTTP error for {municipality_id}: {e}")
        return False
    except Exception as e:
        logger.error(f"Error downloading {municipality_id}: {e}")
        return False


def main():
    """Main scraper function."""
    # Create output directory
    OUTPUT_DIR.mkdir(exist_ok=True)

    # Download and save the index
    logger.info("Step 1: Downloading main index...")
    index_data = download_index()
    index_file = OUTPUT_DIR / "gemeinden_index.geojson"
    with open(index_file, 'w', encoding='utf-8') as f:
        json.dump(index_data, f, ensure_ascii=False, indent=2)
    logger.info(f"Index saved to {index_file}")

    # Extract municipality IDs
    municipalities = extract_municipality_ids(index_data)
    logger.info(f"Found {len(municipalities)} municipalities")

    # Create a summary file
    summary_file = OUTPUT_DIR / "municipalities_summary.json"
    with open(summary_file, 'w', encoding='utf-8') as f:
        json.dump(municipalities, f, ensure_ascii=False, indent=2)
    logger.info(f"Municipality summary saved to {summary_file}")

    # Download company data for each municipality
    logger.info("Step 2: Downloading company data for all municipalities...")
    total = len(municipalities)
    successful = 0
    failed = 0

    for i, muni in enumerate(municipalities, 1):
        muni_id = muni["id"]
        muni_name = muni["name"]
        company_count = muni["company_count"]

        logger.info(f"[{i}/{total}] {muni_name} ({muni_id}) - {company_count} companies")

        if download_company_data(muni_id, OUTPUT_DIR):
            successful += 1
        else:
            failed += 1

        # Be polite to the server
        if i < total:
            time.sleep(DELAY_BETWEEN_REQUESTS)

    # Print summary
    logger.info("\n" + "="*60)
    logger.info("SCRAPING COMPLETE")
    logger.info("="*60)
    logger.info(f"Total municipalities: {total}")
    logger.info(f"Successfully downloaded: {successful}")
    logger.info(f"Failed: {failed}")
    logger.info(f"Data saved to: {OUTPUT_DIR.absolute()}")
    logger.info("="*60)


if __name__ == "__main__":
    main()
