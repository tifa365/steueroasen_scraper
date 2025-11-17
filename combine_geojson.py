#!/usr/bin/env python3
"""
Combine all municipality geojson files into a single file.
Optionally enriches each feature with municipality metadata.
"""

import json
import logging
from pathlib import Path
from typing import Dict, List

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

DATA_DIR = Path("data")
OUTPUT_FILE = DATA_DIR / "combined_all_companies.geojson"
SUMMARY_FILE = DATA_DIR / "municipalities_summary.json"


def load_municipality_metadata() -> Dict[str, Dict]:
    """Load municipality metadata from summary file."""
    logger.info(f"Loading municipality metadata from {SUMMARY_FILE}")
    with open(SUMMARY_FILE, 'r', encoding='utf-8') as f:
        municipalities = json.load(f)

    # Create a lookup dictionary by ID
    return {m['id']: m for m in municipalities}


def combine_geojson_files(enrich: bool = True) -> Dict:
    """
    Combine all municipality geojson files into one.

    Args:
        enrich: If True, add municipality metadata to each feature

    Returns:
        Combined GeoJSON FeatureCollection
    """
    # Load metadata
    metadata = load_municipality_metadata() if enrich else {}

    # Initialize combined structure
    combined = {
        "type": "FeatureCollection",
        "features": []
    }

    # Get all geojson files (excluding index and combined files)
    geojson_files = sorted([
        f for f in DATA_DIR.glob("*.geojson")
        if f.name not in ['gemeinden_index.geojson', 'combined_all_companies.geojson']
    ])

    logger.info(f"Found {len(geojson_files)} municipality files to combine")

    total_features = 0

    for geojson_file in geojson_files:
        municipality_id = geojson_file.stem
        muni_info = metadata.get(municipality_id, {})
        muni_name = muni_info.get('name', municipality_id)

        logger.info(f"Processing {muni_name} ({municipality_id})...")

        # Load the file
        with open(geojson_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Add features to combined file
        features = data.get('features', [])

        if enrich:
            # Enrich each feature with municipality metadata
            for feature in features:
                feature['properties']['municipality_id'] = municipality_id
                feature['properties']['municipality_name'] = muni_info.get('name', '')
                feature['properties']['municipality_state'] = muni_info.get('state', '')
                feature['properties']['municipality_population'] = muni_info.get('population_2023', 0)

        combined['features'].extend(features)
        total_features += len(features)
        logger.info(f"  Added {len(features)} features (total: {total_features})")

    logger.info(f"Combined {total_features} features from {len(geojson_files)} municipalities")

    return combined


def main():
    """Main function."""
    logger.info("Starting to combine geojson files...")

    # Combine all files
    combined_data = combine_geojson_files(enrich=True)

    # Save combined file
    logger.info(f"Saving combined file to {OUTPUT_FILE}")
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(combined_data, f, ensure_ascii=False, indent=2)

    # Print statistics
    file_size = OUTPUT_FILE.stat().st_size / (1024 * 1024)  # MB

    logger.info("\n" + "="*60)
    logger.info("COMBINATION COMPLETE")
    logger.info("="*60)
    logger.info(f"Total features (addresses): {len(combined_data['features'])}")
    logger.info(f"Output file: {OUTPUT_FILE}")
    logger.info(f"File size: {file_size:.2f} MB")
    logger.info("="*60)

    # Show sample
    if combined_data['features']:
        logger.info("\nSample feature (first entry):")
        sample = combined_data['features'][0]
        logger.info(f"  Address: {sample['properties'].get('address')}")
        logger.info(f"  Municipality: {sample['properties'].get('municipality_name')}")
        logger.info(f"  Companies: {sample['properties'].get('company_count')}")
        logger.info(f"  Company names: {', '.join(sample['properties'].get('companies', [])[:3])}")


if __name__ == "__main__":
    main()
